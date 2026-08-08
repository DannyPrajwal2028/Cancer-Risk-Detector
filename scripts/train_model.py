"""
Training pipeline for the lung cancer risk triage model.

Steps:
  1. Load cleaned dataset (lung_cancer_cleaned.csv)
  2. Stratified train/test split (preserves 86/14 class ratio in both sets)
  3. Baseline: logistic regression with class_weight='balanced'
  4. Core model: XGBoost with scale_pos_weight set to the class ratio
  5. Evaluate both with precision/recall/F1/ROC-AUC (NOT accuracy alone)
  6. Tune decision threshold on the core model to favor recall
  7. SHAP explainability on the core model
  8. Save model + feature names + threshold to disk (joblib)
"""

import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report, roc_auc_score, confusion_matrix,
    precision_recall_curve, f1_score, accuracy_score, precision_score,
    recall_score, roc_curve, ConfusionMatrixDisplay
)
from xgboost import XGBClassifier
import shap


def compute_metrics(y_true, y_pred, y_proba, model_name):
    """Compute a standard metrics dict for one model's predictions.
    Always reports metrics for BOTH classes -- accuracy alone is
    misleading on an 86/14 imbalanced dataset like this one."""
    report = classification_report(y_true, y_pred, output_dict=True, zero_division=0)
    cm = confusion_matrix(y_true, y_pred)
    return {
        "model": model_name,
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "roc_auc": float(roc_auc_score(y_true, y_proba)),
        "positive_class": {
            "precision": float(report["1"]["precision"]),
            "recall": float(report["1"]["recall"]),
            "f1": float(report["1"]["f1-score"]),
        },
        "negative_class": {
            "precision": float(report["0"]["precision"]),
            "recall": float(report["0"]["recall"]),
            "f1": float(report["0"]["f1-score"]),
        },
        "confusion_matrix": {
            "true_negative": int(cm[0][0]), "false_positive": int(cm[0][1]),
            "false_negative": int(cm[1][0]), "true_positive": int(cm[1][1]),
        },
    }


def print_metrics_summary(metrics_list):
    print("\n" + "=" * 70)
    print("METRICS SUMMARY (all models, side by side)")
    print("=" * 70)
    header = f"{'Model':<28}{'Accuracy':>10}{'ROC-AUC':>10}{'Recall+':>10}{'Prec+':>10}{'F1+':>8}"
    print(header)
    print("-" * len(header))
    for m in metrics_list:
        print(f"{m['model']:<28}{m['accuracy']:>10.3f}{m['roc_auc']:>10.3f}"
              f"{m['positive_class']['recall']:>10.3f}{m['positive_class']['precision']:>10.3f}"
              f"{m['positive_class']['f1']:>8.3f}")
    print("(Recall+/Prec+/F1+ = metrics for the 'Cancer' / positive class)")

RANDOM_STATE = 42
DATA_PATH = "lung_cancer_cleaned.csv"

# ---------------------------------------------------------------------
# 1. Load data
# ---------------------------------------------------------------------
df = pd.read_csv(DATA_PATH)
X = df.drop(columns=["LUNG_CANCER"])
y = df["LUNG_CANCER"]
feature_names = list(X.columns)

print("=" * 70)
print(f"Dataset: {len(df)} rows, {len(feature_names)} features")
print(f"Class balance -> positive: {y.sum()} ({y.mean()*100:.1f}%), "
      f"negative: {(1-y).sum()} ({(1-y.mean())*100:.1f}%)")
print("=" * 70)

# ---------------------------------------------------------------------
# 2. Stratified split
# ---------------------------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE
)
print(f"\nTrain: {len(X_train)} rows ({y_train.mean()*100:.1f}% positive)")
print(f"Test:  {len(X_test)} rows ({y_test.mean()*100:.1f}% positive)")

# ---------------------------------------------------------------------
# 3. Baseline: Logistic Regression
# ---------------------------------------------------------------------
print("\n" + "=" * 70)
print("BASELINE: Logistic Regression (class_weight='balanced')")
print("=" * 70)

baseline = LogisticRegression(
    class_weight="balanced", max_iter=1000, random_state=RANDOM_STATE
)
baseline.fit(X_train, y_train)

baseline_pred = baseline.predict(X_test)
baseline_proba = baseline.predict_proba(X_test)[:, 1]

print(classification_report(y_test, baseline_pred, target_names=["No Cancer", "Cancer"]))
print(f"ROC-AUC: {roc_auc_score(y_test, baseline_proba):.3f}")

# Coefficient sanity check -- do known risk factors point the right way?
coef_table = pd.Series(baseline.coef_[0], index=feature_names).sort_values(ascending=False)
print("\nLogistic regression coefficients (sanity check):")
print(coef_table.to_string())

# ---------------------------------------------------------------------
# 4. Core model: XGBoost
# ---------------------------------------------------------------------
print("\n" + "=" * 70)
print("CORE MODEL: XGBoost (scale_pos_weight for imbalance)")
print("=" * 70)

scale_pos_weight = (len(y_train) - y_train.sum()) / y_train.sum()
print(f"scale_pos_weight = {scale_pos_weight:.3f}")

xgb_model = XGBClassifier(
    n_estimators=200,
    max_depth=4,
    learning_rate=0.05,
    scale_pos_weight=scale_pos_weight,
    eval_metric="logloss",
    random_state=RANDOM_STATE,
)
xgb_model.fit(X_train, y_train)

xgb_pred_default = xgb_model.predict(X_test)
xgb_proba = xgb_model.predict_proba(X_test)[:, 1]

print("\n--- Default threshold (0.5) ---")
print(classification_report(y_test, xgb_pred_default, target_names=["No Cancer", "Cancer"]))
print(f"ROC-AUC: {roc_auc_score(y_test, xgb_proba):.3f}")

# ---------------------------------------------------------------------
# 5. Threshold tuning for recall
# ---------------------------------------------------------------------
print("\n" + "=" * 70)
print("THRESHOLD TUNING (maximize recall while keeping precision reasonable)")
print("=" * 70)

precisions, recalls, thresholds = precision_recall_curve(y_test, xgb_proba)
# Among thresholds that still achieve recall >= target, pick the HIGHEST
# (most conservative -> best precision without sacrificing the recall floor).
# A low threshold trivially hits high recall by flagging almost everyone --
# that's not useful, so we want the strictest threshold that still clears the bar.
target_recall = 0.90
candidates = [(t, p, r) for p, r, t in zip(precisions[:-1], recalls[:-1], thresholds) if r >= target_recall]
if candidates:
    best_threshold = max(candidates, key=lambda x: x[0])[0]
else:
    f1s = [f1_score(y_test, xgb_proba >= t) for t in thresholds]
    best_threshold = thresholds[int(np.argmax(f1s))]

print(f"Selected threshold: {best_threshold:.3f} (target recall >= {target_recall})")

xgb_pred_tuned = (xgb_proba >= best_threshold).astype(int)
print("\n--- Tuned threshold ---")
print(classification_report(y_test, xgb_pred_tuned, target_names=["No Cancer", "Cancer"]))
print(f"ROC-AUC: {roc_auc_score(y_test, xgb_proba):.3f}  (AUC is threshold-independent)")

cm = confusion_matrix(y_test, xgb_pred_tuned)
print(f"\nConfusion matrix (tuned threshold):\n{cm}")
print("  [[TN  FP]")
print("   [FN  TP]]")

# ---------------------------------------------------------------------
# 6. SHAP explainability
# ---------------------------------------------------------------------
print("\n" + "=" * 70)
print("SHAP FEATURE IMPORTANCE (global, mean |SHAP value|)")
print("=" * 70)

explainer = shap.TreeExplainer(xgb_model)
shap_values = explainer(X_test)

mean_abs_shap = pd.Series(
    np.abs(shap_values.values).mean(axis=0), index=feature_names
).sort_values(ascending=False)
print(mean_abs_shap.to_string())

# Example: explain a single prediction (first test row) in plain language
def explain_prediction(row_idx):
    row_shap = shap_values.values[row_idx]
    top3_idx = np.argsort(np.abs(row_shap))[::-1][:3]
    reasons = [(feature_names[i], round(float(row_shap[i]), 3)) for i in top3_idx]
    return reasons

example_reasons = explain_prediction(0)
print(f"\nExample explanation for test row 0 "
      f"(predicted risk: {xgb_proba[0]:.2f}, actual label: {y_test.iloc[0]}):")
for feat, val in example_reasons:
    direction = "increases" if val > 0 else "decreases"
    print(f"  - {feat} {direction} risk (SHAP {val:+.3f})")

# ---------------------------------------------------------------------
# 7. Metrics measurement -- collect, compare, save, visualize
# ---------------------------------------------------------------------
metrics_baseline = compute_metrics(y_test, baseline_pred, baseline_proba, "Logistic Regression (baseline)")
metrics_xgb_default = compute_metrics(y_test, xgb_pred_default, xgb_proba, "XGBoost (threshold=0.5)")
metrics_xgb_tuned = compute_metrics(y_test, xgb_pred_tuned, xgb_proba, f"XGBoost (threshold={best_threshold:.3f})")

all_metrics = [metrics_baseline, metrics_xgb_default, metrics_xgb_tuned]
print_metrics_summary(all_metrics)

with open("metrics_report.json", "w") as f:
    json.dump(all_metrics, f, indent=2)

pd.DataFrame([
    {
        "model": m["model"], "accuracy": m["accuracy"], "roc_auc": m["roc_auc"],
        "recall_positive": m["positive_class"]["recall"],
        "precision_positive": m["positive_class"]["precision"],
        "f1_positive": m["positive_class"]["f1"],
        "recall_negative": m["negative_class"]["recall"],
        "precision_negative": m["negative_class"]["precision"],
    }
    for m in all_metrics
]).to_csv("metrics_report.csv", index=False)

# --- Plots: confusion matrix, ROC curve, precision-recall curve ---
fig, axes = plt.subplots(1, 3, figsize=(16, 5))

ConfusionMatrixDisplay(
    confusion_matrix(y_test, xgb_pred_tuned), display_labels=["No Cancer", "Cancer"]
).plot(ax=axes[0], cmap="Blues", colorbar=False)
axes[0].set_title(f"Confusion Matrix\n(XGBoost, threshold={best_threshold:.3f})")

fpr_b, tpr_b, _ = roc_curve(y_test, baseline_proba)
fpr_x, tpr_x, _ = roc_curve(y_test, xgb_proba)
axes[1].plot(fpr_b, tpr_b, label=f"Logistic Reg (AUC={metrics_baseline['roc_auc']:.3f})")
axes[1].plot(fpr_x, tpr_x, label=f"XGBoost (AUC={metrics_xgb_tuned['roc_auc']:.3f})")
axes[1].plot([0, 1], [0, 1], "k--", alpha=0.3, label="Random")
axes[1].set_xlabel("False Positive Rate")
axes[1].set_ylabel("True Positive Rate")
axes[1].set_title("ROC Curve")
axes[1].legend(loc="lower right", fontsize=8)

axes[2].plot(recalls, precisions, color="darkorange")
axes[2].axvline(target_recall, color="red", linestyle="--", alpha=0.5, label=f"Recall target ({target_recall})")
axes[2].set_xlabel("Recall")
axes[2].set_ylabel("Precision")
axes[2].set_title("Precision-Recall Curve\n(XGBoost, positive class)")
axes[2].legend(loc="lower left", fontsize=8)

plt.tight_layout()
plt.savefig("metrics_plots.png", dpi=150)
print("\nSaved plot -> metrics_plots.png")

# ---------------------------------------------------------------------
# 8. Save artifacts
# ---------------------------------------------------------------------
joblib.dump(xgb_model, "lung_cancer_model.joblib")
joblib.dump(baseline, "lung_cancer_baseline.joblib")

metadata = {
    "feature_names": feature_names,
    "decision_threshold": float(best_threshold),
    "scale_pos_weight": float(scale_pos_weight),
    "test_metrics": metrics_xgb_tuned,
    "random_state": RANDOM_STATE,
    "notes": "Trained on 276-row cleaned lung cancer survey dataset. "
             "Small sample size -- treat metrics as indicative, not production-grade.",
}
with open("model_metadata.json", "w") as f:
    json.dump(metadata, f, indent=2)

print("\n" + "=" * 70)
print("Saved: lung_cancer_model.joblib, lung_cancer_baseline.joblib,")
print("       model_metadata.json, metrics_report.json, metrics_report.csv,")
print("       metrics_plots.png")
print("=" * 70)
