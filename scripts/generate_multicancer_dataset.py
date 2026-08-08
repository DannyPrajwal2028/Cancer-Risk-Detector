import pandas as pd
import numpy as np

# Set random seed for reproducibility
np.random.seed(42)

NUM_SAMPLES = 10000

# 1. Base Demographics & General Lifestyle
# Gender: roughly 50/50
gender = np.random.choice([0, 1], size=NUM_SAMPLES)
# Age: skewed towards older for cancer risk (mean ~55, std ~15)
age = np.clip(np.random.normal(loc=55, scale=15, size=NUM_SAMPLES), 18, 95).astype(int)
smoking = np.random.choice([0, 1], size=NUM_SAMPLES, p=[0.75, 0.25])
alcohol = np.random.choice([0, 1], size=NUM_SAMPLES, p=[0.60, 0.40])
family_history = np.random.choice([0, 1], size=NUM_SAMPLES, p=[0.8, 0.2])

df = pd.DataFrame({
    'GENDER': gender,
    'AGE': age,
    'SMOKING': smoking,
    'ALCOHOL': alcohol,
    'FAMILY_HISTORY': family_history
})

# Helper function to generate symptoms based on a base probability and risk modifiers
def generate_symptom(base_p, modifiers=None):
    p = np.full(NUM_SAMPLES, base_p)
    if modifiers:
        for condition, multiplier in modifiers:
            p = np.where(condition, p * multiplier, p)
    # Cap at 0.95
    p = np.clip(p, 0.0, 0.95)
    return np.random.binomial(1, p)

# 2. General Symptoms
df['FATIGUE'] = generate_symptom(0.1, [(df['AGE'] > 60, 1.5), (df['FAMILY_HISTORY'] == 1, 1.2)])
df['WEIGHT_LOSS'] = generate_symptom(0.05, [(df['AGE'] > 50, 2.0)])

# 3. Lung Cancer Symptoms
df['PERSISTENT_COUGH'] = generate_symptom(0.05, [(df['SMOKING'] == 1, 5.0), (df['AGE'] > 60, 1.5)])
df['SHORTNESS_OF_BREATH'] = generate_symptom(0.05, [(df['SMOKING'] == 1, 4.0), (df['AGE'] > 65, 2.0)])
df['CHEST_PAIN'] = generate_symptom(0.03, [(df['SMOKING'] == 1, 3.0)])

# 4. Skin Cancer Symptoms
df['SKIN_LESION'] = generate_symptom(0.05, [(df['AGE'] > 50, 2.0), (df['FAMILY_HISTORY'] == 1, 1.5)])

# 5. Breast Cancer Symptoms (mostly females, but extremely rare in males)
df['BREAST_LUMP'] = generate_symptom(0.01)
df['BREAST_LUMP'] = np.where(df['GENDER'] == 0, generate_symptom(0.08, [(df['FAMILY_HISTORY'] == 1, 3.0), (df['AGE'] > 40, 2.0)]), generate_symptom(0.001))
df['NIPPLE_CHANGES'] = np.where(df['GENDER'] == 0, generate_symptom(0.04, [(df['BREAST_LUMP'] == 1, 5.0)]), 0)

# 6. Colon Cancer Symptoms
df['BOWEL_CHANGES'] = generate_symptom(0.04, [(df['AGE'] > 50, 3.0), (df['ALCOHOL'] == 1, 1.5)])
df['BLOOD_IN_STOOL'] = generate_symptom(0.02, [(df['BOWEL_CHANGES'] == 1, 6.0), (df['AGE'] > 60, 2.0)])

# 7. Prostate Cancer Symptoms (Males only)
df['URINATION_DIFFICULTY'] = np.where(df['GENDER'] == 1, generate_symptom(0.05, [(df['AGE'] > 55, 4.0)]), 0)
df['BLOOD_IN_URINE'] = np.where(df['GENDER'] == 1, generate_symptom(0.01, [(df['URINATION_DIFFICULTY'] == 1, 5.0), (df['AGE'] > 60, 2.0)]), 0)

# -----------------------------------------------------------------------------------------
# TARGET GENERATION (Risk Scores / Labels)
# We calculate a hidden continuous risk score based on clinical logic, then threshold it.
# -----------------------------------------------------------------------------------------

# Lung Cancer Risk
lung_score = (df['SMOKING'] * 3.0) + (df['AGE'] > 60) * 1.0 + (df['PERSISTENT_COUGH'] * 2.5) + (df['SHORTNESS_OF_BREATH'] * 2.0) + (df['CHEST_PAIN'] * 1.5) + (df['WEIGHT_LOSS'] * 1.0)
df['TARGET_LUNG'] = (lung_score + np.random.normal(0, 0.5, NUM_SAMPLES) > 4.5).astype(int)

# Skin Cancer Risk
skin_score = (df['AGE'] > 50) * 1.0 + (df['SKIN_LESION'] * 4.0) + (df['FAMILY_HISTORY'] * 1.5)
df['TARGET_SKIN'] = (skin_score + np.random.normal(0, 0.5, NUM_SAMPLES) > 3.5).astype(int)

# Breast Cancer Risk
breast_score = (df['GENDER'] == 0) * 1.0 + (df['AGE'] > 45) * 1.0 + (df['FAMILY_HISTORY'] * 2.0) + (df['BREAST_LUMP'] * 4.0) + (df['NIPPLE_CHANGES'] * 2.5)
df['TARGET_BREAST'] = (breast_score + np.random.normal(0, 0.5, NUM_SAMPLES) > 4.5).astype(int)

# Colon Cancer Risk
colon_score = (df['AGE'] > 50) * 1.5 + (df['FAMILY_HISTORY'] * 1.5) + (df['ALCOHOL'] * 1.0) + (df['BOWEL_CHANGES'] * 2.5) + (df['BLOOD_IN_STOOL'] * 3.0) + (df['WEIGHT_LOSS'] * 1.0)
df['TARGET_COLON'] = (colon_score + np.random.normal(0, 0.5, NUM_SAMPLES) > 4.5).astype(int)

# Prostate Cancer Risk
prostate_score = (df['GENDER'] == 1) * 2.0 + (df['AGE'] > 55) * 2.0 + (df['FAMILY_HISTORY'] * 1.5) + (df['URINATION_DIFFICULTY'] * 3.0) + (df['BLOOD_IN_URINE'] * 2.5)
df['TARGET_PROSTATE'] = (prostate_score + np.random.normal(0, 0.5, NUM_SAMPLES) > 5.5).astype(int)


print("Dataset generated successfully!")
print(f"Total rows: {len(df)}")
print("\nPositive class counts:")
print("Lung:    ", df['TARGET_LUNG'].sum())
print("Skin:    ", df['TARGET_SKIN'].sum())
print("Breast:  ", df['TARGET_BREAST'].sum())
print("Colon:   ", df['TARGET_COLON'].sum())
print("Prostate:", df['TARGET_PROSTATE'].sum())

# Save to CSV
output_file = "multicancer_dataset.csv"
df.to_csv(output_file, index=False)
print(f"\nSaved to {output_file}")
