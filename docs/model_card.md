# Model Card: Attrition Risk Decision Support

## Model Details
- **Model Type:** Logistic Regression with Sigmoid (Platt) Calibration.
- **Version:** 1.0.0
- **Developers:** Fan000n
- **Framework:** Scikit-Learn (Python)
- **Date:** October 2026

## Intended Use
- **Primary Use:** To estimate the probability of an employee leaving the company within a future window. The output is intended to support HR Managers and Admins in proactively scheduling retention check-ins.
- **Out-of-Scope Use:** 
  - Do **not** use this model to automatically fire, promote, or punish employees.
  - Do **not** present the model's output to the employee as a factual prediction of their future. 

## Training Data
- **Source:** IBM HR Analytics Employee Attrition & Performance dataset.
- **Features:** 30 demographic, professional, and satisfaction features (e.g., Age, MonthlyIncome, OverTime, JobRole).
- **Leakage Prevention:** Terminate Date and Exit Interview data were explicitly excluded (see `docs/leakage_audit.md`).

## Evaluation Metrics (Test Set)
- **Operating Threshold:** 0.10 (Optimized for business costs, see `docs/model_selection.md`)
- **Recall (Left):** 83% 
- **Precision (Left):** 30%
- **ROC-AUC:** 0.8043
- **Average Precision (AP):** 0.5595
- **Brier Score:** 0.0931

## Calibration
The model uses Platt Scaling (Sigmoid) to ensure output probabilities are meaningful. A predicted 68% risk means approximately 68 out of 100 similar employees are expected to leave.

## Fairness Findings
- **Gender:** Fair performance, but a slight recall gap (Female 75%, Male 87%).
- **Age:** Severe disparity discovered. The model fails to identify leavers over the age of 50 (Recall 33% vs ~90% for younger groups) due to small sample size in training. *See `docs/fairness.md` for details.*

## Limitations & Risks
- **Historical Bias:** The model learns from historical data. If the company historically underpaid women or minorities, the model might learn to associate those demographics with leaving. 
- **Cost Assumptions:** The decision threshold (0.10) is highly dependent on the simulated business costs (FN=$10k, FP=$500). If these costs change, the threshold must be recalculated.
- **Small Data:** The IBM dataset has only 1,470 rows. A real HR system would need tens of thousands of rows for a highly robust model.

## Maintenance Plan
- Monitor data drift monthly (e.g., if the average salary of the company jumps, the model's probabilities may become miscalibrated).
- Retrain the model annually, or when the company experiences a major structural change (e.g., a merger).