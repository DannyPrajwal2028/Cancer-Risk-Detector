# 🛠️ Technology Stack & Architecture

This document details the technologies, libraries, and frameworks used to build the **Cancer Risk Triage Tool**, including exactly where and how they were implemented across the project.

---

## 🎨 Frontend (Client-Side)

**Location:** `frontend/` folder

*   **React (v18)**
    *   **Where:** The entire UI is built using React components (`App.jsx`, `Home.jsx`, etc.).
    *   **How:** Used for state management (`useState`, `useEffect`) to handle dynamic user inputs (like toggling symptoms or switching between modals) without reloading the page.
*   **Vite**
    *   **Where:** Used as the build tool and development server (`npm run dev`).
    *   **How:** Replaced traditional tools like Create-React-App to provide lightning-fast Hot Module Replacement (HMR) during UI development.
*   **React Router DOM**
    *   **Where:** `frontend/src/App.jsx`
    *   **How:** Used to create seamless, Single Page Application (SPA) navigation between the Home page (`/`), Symptom Checker (`/symptoms`), and Chemical Analyzer (`/chemicals`).
*   **Vanilla CSS**
    *   **Where:** `frontend/src/index.css`
    *   **How:** Used for all styling, including the live animated background (using `@keyframes` for floating medical particles), high-contrast gradients, and the custom modal overlay animations. No external CSS frameworks (like Tailwind or Bootstrap) were used to maintain maximum control over the design.
*   **Lucide React**
    *   **Where:** Imported across all components.
    *   **How:** Provided the modern, clean SVG icons used in the navigation bar, feature cards, and deep-dive modals (e.g., `<Stethoscope />`, `<Activity />`, `<Leaf />`).

---

## ⚙️ Backend (Server-Side)

**Location:** `backend/` folder

*   **FastAPI**
    *   **Where:** `backend/app.py`
    *   **How:** Served as the core web framework for the backend. Chosen for its extreme speed and automatic interactive documentation generation (Swagger UI). It exposes the endpoints `/predict-multi` and `/check-diet`.
*   **Uvicorn**
    *   **Where:** Terminal launch command.
    *   **How:** The ASGI web server used to run the FastAPI application asynchronously on port 8000.
*   **Pydantic**
    *   **Where:** `backend/app.py`
    *   **How:** Used to define the exact shape of incoming JSON requests (`MultiSymptomInput`, `DietCheckInput`). It automatically validates that the frontend sends the correct data types (e.g., ensuring `AGE` is an integer).

---

## 🧠 Machine Learning & Data Science

**Location:** `models/`, `scripts/`, and `notebooks/`

*   **XGBoost (Extreme Gradient Boosting)**
    *   **Where:** Model training script (`scripts/train_multicancer.py`) and prediction inference (`backend/app.py`).
    *   **How:** Used as the core predictive algorithm for its high accuracy on tabular medical data. We trained 5 separate XGBoost binary classifiers.
*   **Scikit-Learn (sklearn)**
    *   **Where:** `scripts/train_multicancer.py`
    *   **How:** 
        *   Used `MultiOutputClassifier` to bundle the 5 XGBoost models together so they can predict Lung, Skin, Breast, Colon, and Prostate cancer risks simultaneously from a single patient input.
        *   Used `train_test_split` for dataset splitting, and `metrics` (accuracy, ROC-AUC, recall, precision) to evaluate the model.
*   **SHAP (SHapley Additive exPlanations)**
    *   **Where:** `backend/app.py` (`_explain_prediction` function).
    *   **How:** Used to crack open the "black box" of the AI model. For every high-risk prediction, SHAP calculates exactly *which* symptoms or habits (e.g., Smoking, Chest Pain) contributed most heavily to that specific score, passing this data back to the frontend UI.
*   **Pandas & NumPy**
    *   **Where:** Across all data scripts and the backend API.
    *   **How:** Used to generate the synthetic 10,000-row dataset, clean CSV files, and format JSON payloads into DataFrames that the ML model can process during real-time inference.
*   **Joblib**
    *   **Where:** Model saving/loading.
    *   **How:** Used to serialize (save) the trained `MultiOutputClassifier` to disk as a `.joblib` file so the FastAPI server can load it instantly into memory on startup.

---

## 🧪 Knowledge Engine

**Location:** `backend/carcinogen_rules.py`

*   **Python Standard Library & Dictionary Matching**
    *   **Where:** The Chemical Analyzer logic.
    *   **How:** Rather than machine learning, this feature uses strict, deterministic dictionary mapping based on real-world **IARC (International Agency for Research on Cancer)** classifications. It parses user string inputs (like "bacon" or "parabens"), matches them against known hazard sets (Group 1, 2A, 2B), and returns precise, hard-coded biological risk mechanisms.
