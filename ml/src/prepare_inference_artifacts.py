import os
import json
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW_DATA_PATH = os.path.join(BASE_DIR, "ml", "data", "raw", "WA_Fn-UseC_-HR-Employee-Attrition.csv")
PIPELINE_PATH = os.path.join(BASE_DIR, "ml", "models", "preprocessing_pipeline.joblib")
MODEL_DIR = os.path.join(BASE_DIR, "ml", "models")

BACKGROUND_PATH = os.path.join(MODEL_DIR, "shap_background.joblib")
METADATA_PATH = os.path.join(MODEL_DIR, "model_metadata.json")

if __name__ == "__main__":
    df = pd.read_csv(RAW_DATA_PATH)
    df = df.dropna(subset=["Attrition"])
    df["Attrition"] = pd.to_numeric(df["Attrition"], errors="coerce").dropna().astype(int)
    df = df.drop(columns=["EmployeeCount", "Over18", "StandardHours", "EmployeeNumber"])

    X = df.drop(columns=["Attrition"])
    y = df["Attrition"]

    X_train, _, _, _ = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    preprocessor = joblib.load(PIPELINE_PATH)
    X_train_proc = preprocessor.transform(X_train)

    # Save a small 20-row background sample for SHAP LinearExplainer
    background = X_train_proc[:20]
    joblib.dump(background, BACKGROUND_PATH)

    # Save feature names and version metadata
    feature_names = list(preprocessor.get_feature_names_out())
    metadata = {
        "model_version": "lr_calibrated_v1.0.0",
        "model_type": "LogisticRegression + Platt Scaling",
        "threshold": 0.10,
        "feature_count": len(feature_names),
        "feature_names": feature_names,
    }

    with open(METADATA_PATH, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"Saved SHAP background sample to {BACKGROUND_PATH} (shape: {background.shape})")
    print(f"Saved metadata to {METADATA_PATH} ({len(feature_names)} features)")