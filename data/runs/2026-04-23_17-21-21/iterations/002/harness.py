"""Iteration 2: Simpler prompt, no verbose CoT, keep dengue fix.

Iteration 1 failed because:
1. The differentiation guide was too long, causing the model to get lost
2. The 256 token limit caused truncation during CoT reasoning
3. The label extraction logic failed on verbose responses
4. Many examples that iteration 0 got right became wrong

This iteration keeps the dengue fix but returns to a concise prompt style.
"""

from __future__ import annotations

CLASS_LABELS = [
    "drug reaction",
    "allergy",
    "diabetes",
    "urinary tract infection",
    "malaria",
    "dengue",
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

# Concise differentiators for commonly confused pairs
QUICK_GUIDE = """Key distinctions:
- ALLERGY: sneezing, itchy/watery eyes, nasal congestion, NO fever
- COMMON COLD: runny nose, sore throat, mild fever, fatigue
- BRONCHIAL ASTHMA: wheezing, breathing difficulty, dry cough, triggered by allergens
- PNEUMONIA: fever, fatigue, coughing up thick mucus/phlegm, chest pain
- MIGRAINE: severe headache, visual disturbances, neck stiffness, light sensitivity
- HYPERTENSION: headache, blurred vision, dizziness, chest pain
- DIABETES: increased thirst/hunger, frequent urination, slow wound healing
- DENGUE: high fever, severe body pain, headache, rash, vomiting
- MALARIA: fever with chills/sweats, headache, muscle pain
- TYPHOID: prolonged fever, abdominal pain, constipation/diarrhea, weakness
- PSORIASIS: red scaly patches, silvery scales, nail changes
- IMPETIGO: honey-colored crusts, contagious, facial sores
- FUNGAL INFECTION: itchy rash, discolored patches, rough skin
- CHICKEN POX: itchy blisters all over body, fever
- PEPTIC ULCER: burning stomach pain, heartburn, nausea
- GERD: acid reflux, heartburn, regurgitation
- JAUNDICE: yellow skin/eyes, dark urine, abdominal pain
- DRUG REACTION: metallic taste, rash, joint/muscle pain, dizziness, after new medication
- VARICOSE VEINS: swollen visible veins, leg swelling, cramps
- ARTHRITIS: joint pain, stiffness, swelling
- CERVICAL SPONDYLOSIS: neck pain, numbness in arms/legs, balance issues"""


def classify(text: str, target_client, target_model: str) -> str:
    prompt = (
        "Classify the patient symptoms into exactly one diagnosis from this list:\n"
        f"{', '.join(CLASS_LABELS)}\n\n"
        f"{QUICK_GUIDE}\n\n"
        f"Symptoms: {text}\n\n"
        "Respond with ONLY the diagnosis name, nothing else."
    )
    response = target_client.messages.create(
        model=target_model,
        max_tokens=64,
        messages=[{"role": "user", "content": prompt}],
    )
    result = response.content[0].text.strip().lower()
    
    # Extract exact label match
    for label in CLASS_LABELS:
        if label in result:
            return label
    
    # Fallback: try partial matches
    for label in CLASS_LABELS:
        words = label.split()
        if all(word in result for word in words):
            return label
    
    return result
