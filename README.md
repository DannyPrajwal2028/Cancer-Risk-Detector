<div align="center">

# 🩺 Cancer Risk Triage Tool

**An AI-powered, multi-cancer risk assessment platform with chemical carcinogen analysis.**

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://reactjs.org)
[![XGBoost](https://img.shields.io/badge/XGBoost-ML-orange)](https://xgboost.readthedocs.io)
[![IARC](https://img.shields.io/badge/IARC-Carcinogen%20DB-red)](https://www.iarc.who.int/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

> ⚠️ **Disclaimer:** This is an educational college project. Results are AI-driven estimates based on a synthetic dataset and **do not constitute a medical diagnosis.** Always consult a qualified physician for health concerns.

</div>

---

## 📖 Overview

The **Cancer Risk Triage Tool** is a full-stack web application that empowers users to understand how their lifestyle, symptoms, and daily product use may relate to their long-term cancer risk.

It combines:
- 🧠 **Machine Learning** (XGBoost) trained on a 10,000-patient synthetic dataset to predict risk scores for **5 major cancers simultaneously**.
- 🧪 **A rule-based IARC Carcinogen Engine** to flag dangerous chemicals found in food, food additives, and skincare products.
- 🌐 **A modern, calming React frontend** with an animated background, interactive modals, and clear, empowering health content.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| **Multi-Cancer Prediction** | Simultaneous risk scores for Lung, Skin, Breast, Colon & Prostate cancers |
| **SHAP Explainability** | Shows *why* a risk score is high (top contributing factors) |
| **Chemical Analyzer** | Flags food & skincare ingredients against the IARC Group 1/2A/2B database |
| **Interactive Home Page** | Myth vs. Fact carousel, clickable deep-dive lifestyle modals |
| **Animated Background** | Live floating medical particles across all pages |
| **Privacy First** | No data is ever stored, logged, or sent to a third party |

---

## 🗂️ Project Structure

```
Cancer_Risk_Detector/
│
├── 🐍 backend/               # FastAPI server
│   ├── app.py                # Main API: /predict-multi, /check-diet, /health
│   ├── carcinogen_rules.py   # IARC rule engine (foods, additives, skincare)
│   └── test_api.py           # API endpoint tests
│
├── 📦 requirements/          # Dependency files
│   └── requirements.txt      # Python dependencies
│
├── ⚛️  frontend/              # React + Vite application
│   └── src/
│       ├── App.jsx            # Root router & navbar
│       ├── index.css          # Global design system (light theme)
│       └── components/
│           ├── Home.jsx            # Landing page with all 5 sections
│           ├── SymptomChecker.jsx  # Multi-cancer prediction form
│           ├── ChemicalAnalyzer.jsx# Food & skincare IARC checker
│           └── AnimatedBackground.jsx # Live particle system
│
├── 📊 data/                  # Datasets
│   ├── multicancer_dataset.csv   # 10,000-row synthetic training dataset
│   └── lung_cancer_cleaned.csv   # Original single-cancer dataset
│
├── 🤖 models/                # Trained ML models & metadata
│   ├── multicancer_model.joblib   # Main XGBoost MultiOutputClassifier
│   ├── multicancer_metadata.json  # Feature names, target names, test metrics
│   └── lung_cancer_model.joblib   # Legacy binary model
│
├── 🔬 notebooks/             # Jupyter notebooks for EDA
│   └── lung-cancer-eda.ipynb
│
├── 📝 scripts/               # Data generation & training scripts
│   ├── generate_multicancer_dataset.py
│   ├── train_multicancer.py
│   └── clean_dataset.py
│
├── 📋 docs/                  # Project planning documents
│   ├── Implementation_Plan.docx
│   ├── Deliverable_Definition_and_Project_Plan.docx
│   └── Carcinogenic_Foods_Additives_and_Skincare_Chemicals.md
│
└── 📈 reports/               # Metrics, plots, evaluation results
    ├── metrics_plots.png
    ├── metrics_report.csv
    └── metrics_report.json
```

---

## 🧠 Machine Learning Model

### Architecture

The model uses **Scikit-Learn's `MultiOutputClassifier`** wrapping an **XGBoost** binary classifier for each cancer type — training 5 separate estimators in parallel on the same feature set.

```
Patient Symptoms (17 features)
          │
          ▼
  MultiOutputClassifier
  ┌────────────────────────────────────────┐
  │  XGB → P(Lung Cancer)    (0.0 – 1.0)  │
  │  XGB → P(Skin Cancer)    (0.0 – 1.0)  │
  │  XGB → P(Breast Cancer)  (0.0 – 1.0)  │
  │  XGB → P(Colon Cancer)   (0.0 – 1.0)  │
  │  XGB → P(Prostate Cancer)(0.0 – 1.0)  │
  └────────────────────────────────────────┘
          │
          ▼
  SHAP TreeExplainer (per model)
  → Top contributing factors for each cancer
```

### Input Features (17 total)

| Category | Features |
|---|---|
| **Demographics** | Gender, Age |
| **Lifestyle** | Smoking, Alcohol, Family History |
| **General Symptoms** | Fatigue, Unexplained Weight Loss |
| **Lung** | Persistent Cough, Shortness of Breath, Chest Pain |
| **Skin** | Skin Lesion / Mole Change |
| **Breast** | Breast Lump, Nipple Changes |
| **Colon** | Bowel Changes, Blood in Stool |
| **Prostate** | Difficulty Urinating, Blood in Urine |

### Model Performance (Test Set, 2000 samples)

| Cancer | Accuracy | ROC-AUC | Recall | Precision |
|---|---|---|---|---|
| Lung | 97.6% | 0.9977 | 96.5% | 86.5% |
| Skin | 99.7% | 0.9980 | 96.8% | 98.7% |
| Breast | 98.3% | 0.9989 | 97.2% | 87.7% |
| Colon | 96.4% | 0.9909 | 85.8% | 71.0% |
| Prostate | 97.4% | 0.9954 | 95.9% | 74.9% |

---

## 🧪 Carcinogen Rule Engine

The `carcinogen_rules.py` engine matches user inputs against a curated database drawn from IARC classifications. It covers three categories:

- **Dietary Carcinogens:** Processed meats, alcohol, charred/barbecued meat, arsenic-contaminated grains
- **Food Additives:** Sodium Nitrite (E250), Potassium Bromate (E924), Titanium Dioxide (E171), Phosphate additives
- **Skincare & Cosmetics:** Cosmetic talc, Formaldehyde releasers, Parabens, Phthalates, Coal tar dyes, Crystalline silica

Each flagged item returns its **IARC Group** (1 / 2A / 2B) and a science-backed explanation of the biological risk mechanism.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+ & npm

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/Cancer_Risk_Detector.git
cd Cancer_Risk_Detector
```

### 2. Set Up the Python Backend

```bash
# Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements/requirements.txt
```

### 3. Start the Backend Server

```bash
# Run from the project ROOT directory
uvicorn backend.app:app --reload --port 8000
```

✅ You should see: `Application startup complete | Multi-Cancer Model loaded`

### 4. Set Up & Start the Frontend

```bash
# Open a second terminal
cd frontend
npm install
npm run dev
```

✅ Open your browser to: **`http://localhost:5173`**

---

## 🌐 API Reference

The backend runs at `http://localhost:8000`. Interactive docs available at `http://localhost:8000/docs`.

### `POST /predict-multi`

Returns simultaneous risk scores for all 5 cancers with SHAP explanations.

**Request Body:**
```json
{
  "GENDER": 1, "AGE": 55, "SMOKING": 1, "ALCOHOL": 0,
  "FAMILY_HISTORY": 1, "FATIGUE": 1, "WEIGHT_LOSS": 0,
  "PERSISTENT_COUGH": 1, "SHORTNESS_OF_BREATH": 0, "CHEST_PAIN": 0,
  "SKIN_LESION": 0, "BREAST_LUMP": 0, "NIPPLE_CHANGES": 0,
  "BOWEL_CHANGES": 0, "BLOOD_IN_STOOL": 0,
  "URINATION_DIFFICULTY": 0, "BLOOD_IN_URINE": 0
}
```

**Response:**
```json
{
  "predictions": [
    {
      "cancer_name": "Lung Cancer",
      "risk_score": 0.9231,
      "risk_label": "HIGH RISK",
      "top_factors": [
        { "label": "Smoking", "shap_value": 1.42, "direction": "increases" }
      ]
    }
  ],
  "disclaimer": "..."
}
```

---

### `POST /check-diet`

Checks a list of foods, additives, or skincare products against the IARC database.

**Request Body:**
```json
{ "foods": ["Bacon", "Sodium Nitrite", "Talcum powder", "Paraben"] }
```

**Response:**
```json
{
  "flagged_items": [
    {
      "user_input": "Bacon",
      "matched_hazard": "Processed Meats",
      "iarc_group": "1",
      "flag_reason": "High nitrite and N-nitroso content linked to cellular DNA damage."
    }
  ],
  "summary": {
    "overall_risk_level": "HIGH RISK DETECTED",
    "total_flagged": 3,
    "group1_count": 2
  }
}
```

---

## 🛠️ Retrain the Model

If you'd like to regenerate the dataset and retrain from scratch:

```bash
# Activate venv first
python scripts/generate_multicancer_dataset.py
python scripts/train_multicancer.py
```

This creates a fresh `multicancer_dataset.csv` and saves the new model to `models/`.

---

## 🎨 UI Highlights

- **Animated Background:** 30 floating medical particles (`+` and circles) drifting upward continuously
- **Breathing Gradient:** Slow color-shifting background (slate → mint → blue)
- **Myth vs. Fact Carousel:** Auto-advances every 6 seconds with smooth fade animation
- **Expandable Modals:** Clicking Lifestyle / Diet / Skincare cards opens a rich, photo-backed deep-dive panel without navigating away
- **Font Stack:** `Outfit` for headings, `Inter` for body (Google Fonts)

---

## 🤝 Contributing

This is a college project, but feedback and suggestions are always welcome! Feel free to open an issue or fork the repo and submit a pull request.

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">
Made with ❤️ for a healthier, more informed world.
</div>
