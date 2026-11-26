import pandas as pd
import joblib
import os
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score, average_precision_score, confusion_matrix

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW_DATA_PATH = os.path.join(BASE_DIR, "ml", "data", "raw", "WA_Fn-UseC_-HR-Employee-Attrition.csv")
PIPELINE_PATH = os.path.join(BASE_DIR, "ml", "models", "preprocessing_pipeline.joblib")
MODEL_PATH = os.path.join(BASE_DIR, "ml", "models", "final_calibrated_model.joblib")
THRESHOLD_PATH = os.path.join(BASE_DIR, "ml", "models", "locked_threshold.txt")

df = pd.read_csv(RAW_DATA_PATH)
df = df.dropna(subset=['Attrition'])
df['Attrition'] = pd.to_numeric(df['Attrition'], errors='coerce').dropna().astype(int)
df = df.drop(columns=['EmployeeCount', 'Over18', 'StandardHours', 'EmployeeNumber'])

X = df.drop(columns=['Attrition'])
y = df['Attrition']

# Recreate the exact same test split (20% of the data)
X_train_full, X_test, y_train_full, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Load locked artifacts
preprocessor = joblib.load(PIPELINE_PATH)
model = joblib.load(MODEL_PATH)
with open(THRESHOLD_PATH, 'r') as f:
    threshold = float(f.read().strip())

# Process test data and predict
X_test_proc = preprocessor.transform(X_test)
y_proba = model.predict_proba(X_test_proc)[:, 1]
y_pred = (y_proba >= threshold).astype(int)

print(f"=== FINAL TEST EVALUATION (Threshold: {threshold}) ===")
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['Stayed (0)', 'Left (1)']))

print(f"ROC-AUC: {roc_auc_score(y_test, y_proba):.4f}")
print(f"Average Precision (AP): {average_precision_score(y_test, y_proba):.4f}")