import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.metrics import recall_score, precision_score

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW_DATA_PATH = os.path.join(BASE_DIR, "ml", "data", "raw", "WA_Fn-UseC_-HR-Employee-Attrition.csv")
PIPELINE_PATH = os.path.join(BASE_DIR, "ml", "models", "preprocessing_pipeline.joblib")
MODEL_PATH = os.path.join(BASE_DIR, "ml", "models", "final_calibrated_model.joblib")
THRESHOLD_PATH = os.path.join(BASE_DIR, "ml", "models", "locked_threshold.txt")

# Load Data
df = pd.read_csv(RAW_DATA_PATH)
df = df.dropna(subset=['Attrition'])
df['Attrition'] = pd.to_numeric(df['Attrition'], errors='coerce').dropna().astype(int)
df = df.drop(columns=['EmployeeCount', 'Over18', 'StandardHours', 'EmployeeNumber'])

X = df.drop(columns=['Attrition'])
y = df['Attrition']

X_train_full, X_test, y_train_full, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Create Age Bands for the audit
X_test = X_test.copy()
X_test['AgeBand'] = pd.cut(X_test['Age'], bins=[0, 30, 50, 100], labels=['<30', '30-50', '>50'])

preprocessor = joblib.load(PIPELINE_PATH)
model = joblib.load(MODEL_PATH)
with open(THRESHOLD_PATH, 'r') as f:
    threshold = float(f.read().strip())

# We must process X_test WITHOUT the 'AgeBand' column for the model
X_test_features = X_test.drop(columns=['AgeBand'])
X_test_proc = preprocessor.transform(X_test_features)

# Get predictions
y_proba = model.predict_proba(X_test_proc)[:, 1]
y_pred = (y_proba >= threshold).astype(int)

# Add predictions back to the dataframe for grouping
X_test['y_true'] = y_test
X_test['y_pred'] = y_pred

def evaluate_group(df_group):
    # Only calculate metrics if the group actually has people who left (y_true == 1)
    if df_group['y_true'].sum() == 0:
        return pd.Series({'Count': len(df_group), 'Left (Actual)': 0, 'Precision': np.nan, 'Recall': np.nan})
    
    prec = precision_score(df_group['y_true'], df_group['y_pred'], zero_division=0)
    rec = recall_score(df_group['y_true'], df_group['y_pred'], zero_division=0)
    
    return pd.Series({
        'Count': len(df_group),
        'Left (Actual)': int(df_group['y_true'].sum()),
        'Precision': round(prec, 3),
        'Recall': round(rec, 3)
    })

print("=== FAIRNESS AUDIT ===")
print(f"Operating Threshold: {threshold}\n")

print("--- By Gender ---")
gender_audit = X_test.groupby('Gender', observed=True).apply(evaluate_group)
print(gender_audit.to_string())

print("\n--- By Age Band ---")
age_audit = X_test.groupby('AgeBand', observed=True).apply(evaluate_group)
print(age_audit.to_string())