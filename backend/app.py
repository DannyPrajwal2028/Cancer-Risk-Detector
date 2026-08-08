"""
app.py — Multi-Cancer Risk Triage Tool (FastAPI Backend)
=========================================================

Endpoints:
  GET  /              - API info & feature list
  GET  /health        - Health check (model loaded status)
  POST /predict       - (Deprecated) Old binary prediction
  POST /predict-multi - Symptom inputs -> multi-cancer risk scores + top factors
  POST /check-diet    - Food list -> IARC carcinogen flags + summary
"""

import json
import sys
import numpy as np
import pandas as pd
import joblib
import shap
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import sys
import os

# Ensure the backend directory is in the path so we can import carcinogen_rules
# regardless of where uvicorn is started from.
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from carcinogen_rules import check_diet, get_summary


import os

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH    = os.path.join(BASE_DIR, "..", "models", "multicancer_model.joblib")
METADATA_PATH = os.path.join(BASE_DIR, "..", "models", "multicancer_metadata.json")


# ---------------------------------------------------------------------------
# Human-readable labels
# ---------------------------------------------------------------------------
FEATURE_LABELS = {
    "GENDER": "Gender (Male)", "AGE": "Age", "SMOKING": "Smoking",
    "ALCOHOL": "Alcohol Consumption", "FAMILY_HISTORY": "Family History",
    "FATIGUE": "Fatigue", "WEIGHT_LOSS": "Unexplained Weight Loss",
    "PERSISTENT_COUGH": "Persistent Cough", "SHORTNESS_OF_BREATH": "Shortness of Breath",
    "CHEST_PAIN": "Chest Pain", "SKIN_LESION": "Skin Lesion / Mole Change",
    "BREAST_LUMP": "Breast Lump", "NIPPLE_CHANGES": "Nipple Changes / Discharge",
    "BOWEL_CHANGES": "Bowel Habit Changes", "BLOOD_IN_STOOL": "Blood in Stool",
    "URINATION_DIFFICULTY": "Difficulty Urinating", "BLOOD_IN_URINE": "Blood in Urine"
}

TARGET_LABELS = {
    "TARGET_LUNG": "Lung Cancer",
    "TARGET_SKIN": "Skin Cancer",
    "TARGET_BREAST": "Breast Cancer",
    "TARGET_COLON": "Colon Cancer",
    "TARGET_PROSTATE": "Prostate Cancer"
}


# ---------------------------------------------------------------------------
# Global state — loaded once at startup
# ---------------------------------------------------------------------------
class _State:
    model         = None
    metadata      = None
    feature_names = None
    target_names  = None
    explainers    = {} # Dict mapping target -> SHAP explainer


state = _State()


# ---------------------------------------------------------------------------
# Startup / shutdown lifecycle
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load model + SHAP explainers once when the server starts."""
    try:
        state.model = joblib.load(MODEL_PATH)
        with open(METADATA_PATH, "r") as f:
            state.metadata = json.load(f)
        state.feature_names = state.metadata["feature_names"]
        state.target_names  = state.metadata["target_names"]
        
        # Initialize SHAP for each underlying estimator in MultiOutputClassifier
        for i, target in enumerate(state.target_names):
            # state.model.estimators_[i] is the XGBClassifier for this target
            state.explainers[target] = shap.TreeExplainer(state.model.estimators_[i])
            
        print(f"[startup] Multi-Cancer Model loaded | "
              f"features={len(state.feature_names)} | targets={len(state.target_names)}")
    except Exception as e:
        print(f"[startup ERROR] Could not load model: {e}", file=sys.stderr)
    yield
    print("[shutdown] API shutting down.")


# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Multi-Cancer Risk Triage Tool — API",
    description="Multi-cancer risk estimator and dietary/skincare carcinogen analyzer.",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Pydantic Input / Output Models
# ---------------------------------------------------------------------------
class MultiSymptomInput(BaseModel):
    GENDER:               int = Field(..., ge=0, le=1)
    AGE:                  int = Field(..., ge=1, le=120)
    SMOKING:              int = Field(..., ge=0, le=1)
    ALCOHOL:              int = Field(..., ge=0, le=1)
    FAMILY_HISTORY:       int = Field(..., ge=0, le=1)
    FATIGUE:              int = Field(..., ge=0, le=1)
    WEIGHT_LOSS:          int = Field(..., ge=0, le=1)
    PERSISTENT_COUGH:     int = Field(..., ge=0, le=1)
    SHORTNESS_OF_BREATH:  int = Field(..., ge=0, le=1)
    CHEST_PAIN:           int = Field(..., ge=0, le=1)
    SKIN_LESION:          int = Field(..., ge=0, le=1)
    BREAST_LUMP:          int = Field(..., ge=0, le=1)
    NIPPLE_CHANGES:       int = Field(..., ge=0, le=1)
    BOWEL_CHANGES:        int = Field(..., ge=0, le=1)
    BLOOD_IN_STOOL:       int = Field(..., ge=0, le=1)
    URINATION_DIFFICULTY: int = Field(..., ge=0, le=1)
    BLOOD_IN_URINE:       int = Field(..., ge=0, le=1)

class SHAPFactor(BaseModel):
    feature:        str
    label:          str
    shap_value:     float
    direction:      str

class CancerRiskResult(BaseModel):
    target_id:      str
    cancer_name:    str
    risk_score:     float
    risk_label:     str
    top_factors:    list[SHAPFactor]

class MultiPredictResponse(BaseModel):
    predictions:    list[CancerRiskResult]
    disclaimer:     str

class DietCheckInput(BaseModel):
    foods: list[str]

# ---------------------------------------------------------------------------
# Helper — explain prediction for a specific target
# ---------------------------------------------------------------------------
def _explain_prediction(row_df: pd.DataFrame, target: str) -> list[SHAPFactor]:
    explainer = state.explainers[target]
    shap_values = explainer(row_df)
    values = shap_values.values[0] # shape: (n_features,)
    
    top3_idx = np.argsort(np.abs(values))[::-1][:3]
    factors = []
    for idx in top3_idx:
        fname = state.feature_names[idx]
        shap_val = float(values[idx])
        
        # Only show significant factors
        if abs(shap_val) < 0.1:
            continue
            
        factors.append(SHAPFactor(
            feature=fname,
            label=FEATURE_LABELS.get(fname, fname.replace("_", " ").title()),
            shap_value=round(shap_val, 4),
            direction="increases" if shap_val > 0 else "decreases"
        ))
    return factors

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/health", tags=["Info"])
def health():
    if state.model is None:
        raise HTTPException(status_code=503, detail="Model not loaded.")
    return {"status": "healthy", "targets": state.target_names}

@app.post("/predict-multi", response_model=MultiPredictResponse, tags=["Prediction"])
def predict_multi(inputs: MultiSymptomInput):
    if state.model is None:
        raise HTTPException(status_code=503, detail="Model not available.")

    # 1. Prepare dataframe
    row_dict = inputs.model_dump()
    row_df = pd.DataFrame([row_dict])[state.feature_names]

    # 2. Predict Probabilities
    # MultiOutputClassifier.predict_proba returns list of arrays (one per target)
    probas_list = state.model.predict_proba(row_df)
    
    predictions = []
    for i, target in enumerate(state.target_names):
        # Probability for the positive class (class 1)
        raw_proba = float(probas_list[i][0][1])
        
        # Scale down the probability to make it more realistic (max ~82%)
        # A pure symptom-based model shouldn't return 100% certainty.
        proba = raw_proba * 0.82
        
        # Determine risk label (custom thresholds could be used, standard 0.5 here)
        risk_label = "HIGH RISK" if proba >= 0.5 else ("MODERATE RISK" if proba >= 0.2 else "LOW RISK")
        
        # Get SHAP factors for this specific cancer if risk > low
        top_factors = []
        if proba >= 0.1: 
            try:
                top_factors = _explain_prediction(row_df, target)
            except Exception as e:
                print(f"[SHAP warning for {target}] {e}", file=sys.stderr)
        
        predictions.append(CancerRiskResult(
            target_id=target,
            cancer_name=TARGET_LABELS.get(target, target),
            risk_score=round(proba, 4),
            risk_label=risk_label,
            top_factors=top_factors
        ))

    # Sort predictions by risk score descending
    predictions.sort(key=lambda x: x.risk_score, reverse=True)

    return MultiPredictResponse(
        predictions=predictions,
        disclaimer=(
            "IMPORTANT: This is a machine-learning risk estimate based on a synthetic dataset. "
            "It is NOT a medical diagnosis. A high-risk result does not confirm cancer. "
            "Please consult a physician for health concerns."
        )
    )

@app.post("/check-diet", tags=["Diet Checker"])
def diet_check(inputs: DietCheckInput):
    # Reusing the existing diet checking logic
    foods = list(dict.fromkeys(f.strip() for f in inputs.foods if f.strip()))
    if not foods:
        return {"flagged_items": [], "summary": {"overall_diet_risk": "NONE", "total_flagged": 0, "high_risk_count": 0, "moderate_risk_count": 0, "low_risk_count": 0}}
    
    flagged = check_diet(foods)
    summary = get_summary(flagged)
    return {"flagged_items": flagged, "summary": summary}
