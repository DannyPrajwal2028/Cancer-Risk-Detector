import pandas as pd
import numpy as np
import joblib
import json
from sklearn.model_selection import train_test_split
from sklearn.multioutput import MultiOutputClassifier
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, roc_auc_score, recall_score, precision_score

# 1. Load Data
df = pd.read_csv("multicancer_dataset.csv")

# 2. Define Features and Targets
FEATURES = [
    'GENDER', 'AGE', 'SMOKING', 'ALCOHOL', 'FAMILY_HISTORY',
    'FATIGUE', 'WEIGHT_LOSS', 'PERSISTENT_COUGH', 'SHORTNESS_OF_BREATH',
    'CHEST_PAIN', 'SKIN_LESION', 'BREAST_LUMP', 'NIPPLE_CHANGES',
    'BOWEL_CHANGES', 'BLOOD_IN_STOOL', 'URINATION_DIFFICULTY', 'BLOOD_IN_URINE'
]

TARGETS = [
    'TARGET_LUNG', 'TARGET_SKIN', 'TARGET_BREAST', 'TARGET_COLON', 'TARGET_PROSTATE'
]

X = df[FEATURES]
y = df[TARGETS]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 3. Initialize and Train Model
# Since a patient could potentially be at risk for multiple (multi-label),
# we use MultiOutputClassifier to train a separate binary classifier for each target.
base_estimator = XGBClassifier(
    scale_pos_weight=5, # To handle the class imbalance (~10% positive rate)
    max_depth=4,
    learning_rate=0.1,
    n_estimators=100,
    random_state=42
)

model = MultiOutputClassifier(base_estimator)
model.fit(X_train, y_train)

# 4. Evaluate Model
y_pred_proba = model.predict_proba(X_test)
# predict_proba returns a list of arrays (one for each target). 
# Each array is shape (n_samples, 2). We want the [:, 1] for the positive class prob.

results = {}
for i, target in enumerate(TARGETS):
    probs = y_pred_proba[i][:, 1]
    
    # Use a custom threshold for each, let's say 0.5 for now
    preds = (probs >= 0.5).astype(int)
    
    acc = accuracy_score(y_test[target], preds)
    auc = roc_auc_score(y_test[target], probs)
    recall = recall_score(y_test[target], preds, zero_division=0)
    precision = precision_score(y_test[target], preds, zero_division=0)
    
    results[target] = {
        "accuracy": round(acc, 4),
        "roc_auc": round(auc, 4),
        "recall": round(recall, 4),
        "precision": round(precision, 4)
    }

print("Evaluation Results:")
print(json.dumps(results, indent=2))

# 5. Save Artifacts
joblib.dump(model, "multicancer_model.joblib")

metadata = {
    "feature_names": FEATURES,
    "target_names": TARGETS,
    "test_metrics": results
}
with open("multicancer_metadata.json", "w") as f:
    json.dump(metadata, f, indent=4)

print("\nModel saved to 'multicancer_model.joblib'")
print("Metadata saved to 'multicancer_metadata.json'")
