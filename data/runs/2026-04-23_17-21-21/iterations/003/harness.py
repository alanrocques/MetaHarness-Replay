"""Iteration 3: Few-shot examples for commonly confused pairs.

Iteration 2 achieved 72% but still struggles with:
1. Bronchial asthma vs pneumonia (thick mucus = pneumonia, wheezing without mucus = asthma)
2. Migraine vs hypertension (migraine has visual disturbances, light sensitivity, neck stiffness)
3. Drug reaction (metallic taste, after medication, dizziness)
4. Allergy vs common cold (itchy eyes = allergy, fever = cold)
5. Psoriasis vs impetigo (scaly patches = psoriasis, honey crusts = impetigo)

Strategy: Keep concise prompt but add targeted few-shot examples for the most confused pairs.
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

FEW_SHOT_EXAMPLES = """
Example 1:
Symptoms: I've been having trouble breathing and wheezing. I get out of breath easily and have a dry cough.
Diagnosis: bronchial asthma

Example 2:
Symptoms: I've been coughing up thick mucus, have a high fever, and feel very tired and weak.
Diagnosis: pneumonia

Example 3:
Symptoms: I have a runny nose, itchy and watery eyes, and sneeze a lot. No fever.
Diagnosis: allergy

Example 4:
Symptoms: I have a sore throat, runny nose, mild fever, and feel tired and achy.
Diagnosis: common cold

Example 5:
Symptoms: I have severe headaches, blurred vision, sensitivity to light, and a stiff neck.
Diagnosis: migraine

Example 6:
Symptoms: I have headaches, dizziness, and chest pain. My blood pressure feels high.
Diagnosis: hypertension

Example 7:
Symptoms: I have red, scaly patches on my skin with silvery scales. My nails have changed.
Diagnosis: psoriasis

Example 8:
Symptoms: I have honey-colored crusts on my face and small blisters that ooze.
Diagnosis: impetigo

Example 9:
Symptoms: I have a metallic taste in my mouth, joint pain, and a rash after starting new medication.
Diagnosis: drug reaction

Example 10:
Symptoms: I have a high fever, severe body pain, headache, and red spots on my skin.
Diagnosis: dengue
"""


def classify(text: str, target_client, target_model: str) -> str:
    prompt = (
        "Classify the patient symptoms into exactly one diagnosis from this list:\n"
        f"{', '.join(CLASS_LABELS)}\n\n"
        "Here are some examples to guide you:\n"
        f"{FEW_SHOT_EXAMPLES}\n"
        f"Now classify this case:\nSymptoms: {text}\n\n"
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
