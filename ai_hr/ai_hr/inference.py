import os
import json
import joblib
import numpy as np
import pandas as pd
import shap
import frappe
from frappe.utils import getdate, nowdate

# The exact 30 feature columns used during training
IBM_FEATURE_COLUMNS = [
    "Age", "BusinessTravel", "DailyRate", "Department", "DistanceFromHome",
    "Education", "EducationField", "EnvironmentSatisfaction", "Gender",
    "HourlyRate", "JobInvolvement", "JobLevel", "JobRole", "JobSatisfaction",
    "MaritalStatus", "MonthlyIncome", "MonthlyRate", "NumCompaniesWorked",
    "OverTime", "PercentSalaryHike", "PerformanceRating",
    "RelationshipSatisfaction", "StockOptionLevel", "TotalWorkingYears",
    "TrainingTimesLastYear", "WorkLifeBalance", "YearsAtCompany",
    "YearsInCurrentRole", "YearsSinceLastPromotion", "YearsWithCurrManager"
]


class AttritionInferenceEngine:
    """Loaded once per process. Holds pipeline, calibrated model, threshold, and SHAP explainer."""

    def __init__(self):
        app_package_dir = os.path.dirname(os.path.abspath(__file__))
        repo_root = os.path.dirname(app_package_dir)
        model_dir = os.path.join(repo_root, "ml", "models")

        self.pipeline = joblib.load(os.path.join(model_dir, "preprocessing_pipeline.joblib"))
        self.model = joblib.load(os.path.join(model_dir, "final_calibrated_model.joblib"))
        self.shap_background = joblib.load(os.path.join(model_dir, "shap_background.joblib"))

        with open(os.path.join(model_dir, "locked_threshold.txt"), "r") as f:
            self.threshold = float(f.read().strip())

        with open(os.path.join(model_dir, "model_metadata.json"), "r") as f:
            self.metadata = json.load(f)

        self.feature_names = self.metadata["feature_names"]
        self.model_version = self.metadata["model_version"]

        # Extract the underlying linear estimator for exact SHAP values
        self.base_estimator = self.model.calibrated_classifiers_[0].estimator
        self.explainer = shap.LinearExplainer(
            self.base_estimator,
            self.shap_background,
            feature_names=self.feature_names
        )

    def extract_employee_features(self, employee_doc):
        """Map Frappe Employee fields to the 30 IBM dataset features."""
        emp = employee_doc

        # Calculate Age from date_of_birth if present
        age = 30
        if emp.get("date_of_birth"):
            dob = getdate(emp.get("date_of_birth"))
            today = getdate(nowdate())
            age = max(18, today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day)))

        # Calculate tenure from date_of_joining if present
        years_at_company = 3
        if emp.get("date_of_joining"):
            doj = getdate(emp.get("date_of_joining"))
            today = getdate(nowdate())
            years_at_company = max(0, today.year - doj.year - ((today.month, today.day) < (doj.month, doj.day)))

        # Start with documented defaults for IBM-only fields
        features = {
            "Age": age,
            "BusinessTravel": "Travel_Rarely",
            "DailyRate": 800,
            "Department": emp.get("department") or "Research & Development",
            "DistanceFromHome": 5,
            "Education": 3,
            "EducationField": "Life Sciences",
            "EnvironmentSatisfaction": 3,
            "Gender": emp.get("gender") or "Male",
            "HourlyRate": 65,
            "JobInvolvement": 3,
            "JobLevel": 2,
            "JobRole": emp.get("designation") or "Research Scientist",
            "JobSatisfaction": 3,
            "MaritalStatus": emp.get("marital_status") or "Married",
            "MonthlyIncome": 5000,
            "MonthlyRate": 14000,
            "NumCompaniesWorked": 2,
            "OverTime": "No",
            "PercentSalaryHike": 13,
            "PerformanceRating": 3,
            "RelationshipSatisfaction": 3,
            "StockOptionLevel": 1,
            "TotalWorkingYears": years_at_company,
            "TrainingTimesLastYear": 2,
            "WorkLifeBalance": 3,
            "YearsAtCompany": years_at_company,
            "YearsInCurrentRole": max(0, years_at_company // 2),
            "YearsSinceLastPromotion": 1,
            "YearsWithCurrManager": 2,
        }

        # Override from optional custom fields if present on Employee
        for field, key in [
            ("overtime", "OverTime"),
            ("monthly_income", "MonthlyIncome"),
            ("job_satisfaction", "JobSatisfaction"),
            ("environment_satisfaction", "EnvironmentSatisfaction"),
            ("work_life_balance", "WorkLifeBalance"),
        ]:
            val = emp.get(field)
            if val not in (None, ""):
                features[key] = val

        return features

    def predict(self, employee_doc):
        raw_features = self.extract_employee_features(employee_doc)
        df_input = pd.DataFrame([raw_features], columns=IBM_FEATURE_COLUMNS)

        X_proc = self.pipeline.transform(df_input)
        proba = float(self.model.predict_proba(X_proc)[:, 1][0])

        # Risk category based on locked threshold (0.10) and high-risk band (0.50)
        if proba >= 0.50:
            risk_category = "High"
        elif proba >= self.threshold:
            risk_category = "Medium"
        else:
            risk_category = "Low"

        # Compute SHAP values and get top 3 factors
        shap_vals = self.explainer.shap_values(X_proc)[0]
        order = np.argsort(np.abs(shap_vals))[::-1][:3]

        top_factors = []
        for idx in order:
            raw_name = self.feature_names[idx]
            readable = raw_name.split("__", 1)[-1]
            impact = float(shap_vals[idx])
            top_factors.append({
                "factor": readable,
                "impact": round(impact, 4),
                "direction": "increases risk" if impact > 0 else "decreases risk",
            })

        return {
            "probability": round(proba, 4),
            "risk_category": risk_category,
            "top_factors": top_factors,
            "model_version": self.model_version,
            "threshold_used": self.threshold,
        }


# Module-level singleton: initialized ONCE when module loads
_ENGINE = None


def get_inference_engine():
    global _ENGINE
    if _ENGINE is None:
        _ENGINE = AttritionInferenceEngine()
    return _ENGINE