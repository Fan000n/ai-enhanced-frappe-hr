import pandas as pd
import numpy as np
import joblib
import os
import shap
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW_DATA_PATH = os.path.join(BASE_DIR, "ml", "data", "raw", "WA_Fn-UseC_-HR-Employee-Attrition.csv")
PIPELINE_PATH = os.path.join(BASE_DIR, "ml", "models", "preprocessing_pipeline.joblib")
MODEL_PATH = os.path.join(BASE_DIR, "ml", "models", "final_calibrated_model.joblib")

# 1. Load Data
df = pd.read_csv(RAW_DATA_PATH)
df = df.dropna(subset=['Attrition'])
df['Attrition'] = pd.to_numeric(df['Attrition'], errors='coerce').dropna().astype(int)
df = df.drop(columns=['EmployeeCount', 'Over18', 'StandardHours', 'EmployeeNumber'])

X = df.drop(columns=['Attrition'])
y = df['Attrition']

X_train_full, X_test, y_train_full, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

preprocessor = joblib.load(PIPELINE_PATH)
model = joblib.load(MODEL_PATH)

# Transform the test set for SHAP analysis
X_test_proc = preprocessor.transform(X_test)

# Get the feature names from the ColumnTransformer (it includes the one-hot encoded names)
feature_names = preprocessor.get_feature_names_out()

# SHAP requires a tree explainer or a linear explainer. 
# Since our final model is a CalibratedClassifierCV wrapping a LogisticRegression,
# we can use the LinearExplainer on the underlying base estimator.
base_lr = model.calibrated_classifiers_[0].estimator

print("Calculating SHAP values (this may take a moment)...")
explainer = shap.LinearExplainer(base_lr, X_test_proc, feature_names=feature_names)
shap_values = explainer(X_test_proc)

# 2. Global Summary Plot (Save to file)
print("Generating Global Summary Plot...")
plt.figure()
shap.summary_plot(shap_values, X_test_proc, feature_names=feature_names, show=False)
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "docs", "shap_summary.png"))
print("Saved global explanation to docs/shap_summary.png")

# 3. Local Explanation (for one employee)
print("\nGenerating Local Explanation for Employee Index 0...")
# Get the original row for context
employee_row = X_test.iloc[0]
print("Employee Data (Top Factors):")
print(employee_row[['OverTime', 'MonthlyIncome', 'JobRole', 'Age', 'YearsAtCompany']])

# Get SHAP values for this specific employee
shap.plots.waterfall(shap_values[0], max_display=10, show=False)
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "docs", "shap_local.png"))
print("Saved local explanation to docs/shap_local.png")