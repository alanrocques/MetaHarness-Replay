"""Iteration 1: Fixed missing 'dengue' label, added chain-of-thought reasoning
with symptom differentiation guidance.

Key fixes based on iteration 0 failures:
1. Added missing 'dengue' to CLASS_LABELS (caused 2 failures)
2. Added CoT prompting to help distinguish commonly confused pairs:
   - bronchial asthma vs pneumonia (breathing issues)
   - migraine vs hypertension/diabetes (headache + vision)
   - allergy vs common cold (nasal symptoms)
   - drug reaction vs others (varied systemic symptoms)
   - skin conditions (psoriasis, impetigo, fungal infection, chicken pox)
"""

from __future__ import annotations

CLASS_LABELS = [
    "drug reaction",
    "allergy",
    "diabetes",
    "urinary tract infection",
    "malaria",
    "dengue",  # FIXED: was missing in baseline
    "jaundice",
    "cervical spondylosis",
    "migraine",
    "hypertension",
    "bronchial asthma",
    "acne",
    "arthritis",
    "gastroesophageal reflux disease",
    "peptic ulcer disease",
    "typhoid",
    "common cold",
    "fungal infection",
    "pneumonia",
    "dimorphic hemorrhoids",
    "varicose veins",
    "chicken pox",
    "psoriasis",
    "impetigo",
]

# Key differentiators for commonly confused conditions
DIFFERENTIATION_GUIDE = """
Key differentiators for commonly confused conditions:
- BRONCHIAL ASTHMA: breathing difficulty + cough + wheezing, often triggered by allergens/exercise, mucus may be present but fever is less common
- PNEUMONIA: breathing difficulty + cough + thick mucus + FEVER + fatigue/weakness (infectious)
- MIGRAINE: severe headache + visual disturbances (aura, blurred vision) + neck stiffness + light/sound sensitivity, often one-sided
- HYPERTENSION: headache + blurred vision + dizziness, but WITHOUT the severe throbbing pain or neck stiffness of migraine
- DIABETES: increased hunger/thirst + frequent urination + blurred vision + slow healing, NOT primarily headaches
- ALLERGY: sneezing + runny nose + itchy/watery eyes + nasal congestion, often seasonal or triggered, NO fever
- COMMON COLD: runny nose + sore throat + cough + mild fever + fatigue, usually resolves in 7-10 days
- DRUG REACTION: metallic taste + changes in taste/smell + skin rash + joint/muscle pain + dizziness + nausea, often after starting new medication
- PSORIASIS: red, SCALY patches + silvery scales + nail changes + joint pain, chronic condition
- IMPETIGO: honey-colored crusts + contagious bacterial infection + facial sores, especially around nose/mouth
- FUNGAL INFECTION: itchy rash + discolored patches + rough/scaly skin, often in moist areas
- CHICKEN POX: itchy red spots/blisters ALL OVER body + fever + fatigue, highly contagious
- DENGUE: high fever + severe body pain (breakbone fever) + headache + rash + vomiting, mosquito-borne
- TYPHOID: prolonged fever + abdominal pain + constipation/diarrhea + weakness + loss of appetite
- PEPTIC ULCER: burning stomach pain + bloating + heartburn + nausea, pain often related to meals
- GERD: acid reflux + heartburn + regurgitation + chest discomfort, worse after meals/lying down
"""


def classify(text: str, target_client, target_model: str) -> str:
    prompt = (
        "You are a medical diagnosis assistant. Classify the following patient symptom "
        f"description into exactly one of these diagnoses: {', '.join(CLASS_LABELS)}.\n\n"
        f"{DIFFERENTIATION_GUIDE}\n\n"
        f"Patient symptoms: {text}\n\n"
        "Think step-by-step about which symptoms are present and match them to the most likely diagnosis. "
        "Consider the key differentiators above. Then respond with ONLY the diagnosis name from the list, nothing else."
    )
    response = target_client.messages.create(
        model=target_model,
        max_tokens=256,
        messages=[{"role": "user", "content": prompt}],
    )
    result = response.content[0].text.strip()
    
    # Extract just the diagnosis if there's extra text
    result_lower = result.lower()
    for label in CLASS_LABELS:
        if label in result_lower:
            return label
    
    # Fallback: return the raw result if no label match found
    return result
