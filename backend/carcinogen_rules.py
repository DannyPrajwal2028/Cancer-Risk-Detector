import json

# Rule engine database for dietary carcinogens, food additives, and skincare chemicals.
# Based on IARC classifications and scientific literature.

CARCINOGEN_DB = {
    "dietary_carcinogens": [
        {
            "name": "Processed Meats",
            "keywords": ["bacon", "sausage", "hot dog", "salami", "ham", "deli meat", "cured meat"],
            "iarc_group": "1",
            "primary_toxin": "Sodium Nitrite / N-Nitrosamines",
            "lung_risk": "Moderate - systemic nitrosamine alkylation",
            "flag_reason": "High nitrite and N-nitroso content linked to cellular DNA damage."
        },
        {
            "name": "Arsenic-Exposed Grains & Water",
            "keywords": ["unfiltered well water", "non-washed brown rice", "arsenic contaminated water", "arsenic"],
            "iarc_group": "1",
            "primary_toxin": "Inorganic Arsenic",
            "lung_risk": "High - direct established cause of lung, skin, and bladder cancer",
            "flag_reason": "Inorganic arsenic is a direct Cause of lung carcinoma via ingested/systemic toxicity."
        },
        {
            "name": "Charred / Overcooked Meats",
            "keywords": ["charred meat", "barbecue", "blackened meat", "burnt grilled meat", "charred"],
            "iarc_group": "1/2A",
            "primary_toxin": "Polycyclic Aromatic Hydrocarbons (PAHs) & HCAs",
            "lung_risk": "Moderate - PAH DNA adduct formation",
            "flag_reason": "PAHs formed during charcoal grilling convert into mutagens that form lung DNA adducts."
        },
        {
            "name": "Alcohol",
            "keywords": ["beer", "wine", "liquor", "spirits", "alcohol", "vodka", "whiskey"],
            "iarc_group": "1",
            "primary_toxin": "Acetaldehyde",
            "lung_risk": "Moderate - synergistic with smoking",
            "flag_reason": "Ethanol is converted to acetaldehyde, a mutagen that disrupts DNA repair."
        }
    ],
    "food_additives": [
        {
            "name": "Sodium Nitrite / Nitrate (E250/E251)",
            "keywords": ["sodium nitrite", "sodium nitrate", "e250", "e251", "nitrite", "nitrate"],
            "category": "Preservative",
            "iarc_group": "1 (via Nitrosamines)",
            "flag_reason": "Forms N-nitrosamines in the stomach, circulating systemically to damage tissue."
        },
        {
            "name": "Potassium Bromate (E924)",
            "keywords": ["potassium bromate", "e924", "bromate"],
            "category": "Flour Conditioner",
            "iarc_group": "2B",
            "flag_reason": "Induces oxidative DNA damage (8-OHdG); banned in EU/UK/India."
        },
        {
            "name": "Titanium Dioxide (E171)",
            "keywords": ["titanium dioxide", "e171"],
            "category": "Colorant / Whitener",
            "iarc_group": "2B (Inhalation)",
            "flag_reason": "Nanoparticle genotoxicity concern; banned in food by EFSA."
        },
        {
            "name": "High Inorganic Phosphate Additives",
            "keywords": ["sodium phosphate", "dicalcium phosphate", "e339", "e341", "phosphate additive"],
            "category": "Emulsifier / Preservative",
            "iarc_group": "Non-IARC (Preclinical Hazard)",
            "flag_reason": "Hyperphosphatemia stimulates Akt/mTOR signaling, accelerating tumor progression."
        }
    ],
    "skincare_cosmetics": [
        {
            "name": "Cosmetic Talc (Asbestos Hazard)",
            "keywords": ["talc", "talcum powder", "baby powder", "body powder"],
            "category": "Powder / Cosmetics",
            "iarc_group": "1 (with asbestos) / 2A (body powder)",
            "exposure_route": "Inhalation",
            "flag_reason": "Inhaled talc particles contaminated with asbestos cause irreversible pulmonary malignancy."
        },
        {
            "name": "Formaldehyde & Formaldehyde Releasers",
            "keywords": ["formaldehyde", "dmdm hydantoin", "imidazolidinyl urea", "diazolidinyl urea", "quaternium-15", "bronopol", "keratin treatment"],
            "category": "Hair Treatment / Preservative",
            "iarc_group": "1",
            "exposure_route": "Inhalation of vapors / Dermal",
            "flag_reason": "Releases gaseous formaldehyde, a volatile respiratory carcinogen."
        },
        {
            "name": "Respirable Crystalline Silica",
            "keywords": ["crystalline silica", "silica dust", "quartz"],
            "category": "Powder / Mineral Cosmetics",
            "iarc_group": "1",
            "exposure_route": "Inhalation",
            "flag_reason": "Fine mineral dusts inhaled from loose powders cause chronic alveolar inflammation and silicosis."
        },
        {
            "name": "Coal Tar Derivatives & Dyes",
            "keywords": ["coal tar", "ci 77266", "aminophenol", "diaminobenzene"],
            "category": "Hair Dyes / Medicated Shampoos",
            "iarc_group": "1",
            "exposure_route": "Dermal",
            "flag_reason": "Contains multi-ring PAHs (Polycyclic Aromatic Hydrocarbons) absorbed systemically."
        },
        {
            "name": "Parabens",
            "keywords": ["paraben", "methylparaben", "ethylparaben", "propylparaben", "butylparaben"],
            "category": "Preservative",
            "iarc_group": "Endocrine Disruptor",
            "exposure_route": "Dermal",
            "flag_reason": "Acts as an endocrine disruptor (xenoestrogen) linking to hormone-sensitive cancers."
        },
        {
            "name": "Phthalates",
            "keywords": ["phthalate", "dep", "dbp", "dehp", "fragrance"],
            "category": "Plasticizer / Fragrance Carrier",
            "iarc_group": "2B (DEHP)",
            "exposure_route": "Inhalation & Dermal",
            "flag_reason": "Disrupts hormonal homeostasis; inhaled via aerosol hairsprays/perfumes."
        }
    ]
}

def check_diet_and_skincare(items_list: list[str]) -> list[dict]:
    """
    Checks a list of strings (food items, ingredients, skincare routines)
    against the Carcinogen database.
    """
    flagged = []
    
    # Iterate through user provided items
    for item in items_list:
        item_lower = item.lower()
        matched = False
        
        # Check against all databases
        for category, rules in CARCINOGEN_DB.items():
            for rule in rules:
                if any(kw in item_lower for kw in rule["keywords"]):
                    flag_entry = {
                        "user_input": item,
                        "matched_hazard": rule["name"],
                        "category": category.replace('_', ' ').title(),
                        "iarc_group": rule["iarc_group"],
                        "flag_reason": rule["flag_reason"]
                    }
                    flagged.append(flag_entry)
                    matched = True
                    break # Break rule loop if matched for this item, but continue checking other DB categories? No, let's just break entirely for this item
            
            if matched:
                break
                
    return flagged

def get_summary(flagged_items: list[dict]) -> dict:
    group1 = sum(1 for item in flagged_items if "1" in item["iarc_group"] and "2A" not in item["iarc_group"] and "2B" not in item["iarc_group"])
    group2a = sum(1 for item in flagged_items if "2A" in item["iarc_group"])
    group2b = sum(1 for item in flagged_items if "2B" in item["iarc_group"])
    other = len(flagged_items) - (group1 + group2a + group2b)
    
    if group1 > 0:
        overall_risk = "HIGH RISK DETECTED"
    elif group2a > 0:
        overall_risk = "MODERATE RISK DETECTED"
    elif group2b > 0 or other > 0:
        overall_risk = "POSSIBLE RISK / ENDOCRINE DISRUPTOR"
    else:
        overall_risk = "NO KNOWN HAZARDS DETECTED"
        
    return {
        "overall_risk_level": overall_risk,
        "total_flagged": len(flagged_items),
        "group1_count": group1,
        "group2a_count": group2a,
        "group2b_count": group2b,
        "other_hazards_count": other
    }

# Ensure backwards compatibility for app.py
check_diet = check_diet_and_skincare
