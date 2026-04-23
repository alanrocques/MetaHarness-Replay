"""Iteration 4: Two-stage classification with targeted verification.

Iteration 2 achieved 72% with a quick guide but introduced some false positives.
Iteration 3 dropped to 64% with few-shot examples that confused the model more.

Strategy: Use a simple first-pass prompt (like the successful baseline), then 
for commonly confused conditions, do a second verification call that asks the model
to compare only the most likely candidates based on key differentiating symptoms.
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

# Map conditions that are commonly confused and their key differentiators
CONFUSION_PAIRS = {
    ("bronchial asthma", "pneumonia"): "Asthma = wheezing, dry cough, triggered by allergens. Pneumonia = fever, thick colored mucus, chest pain, fatigue.",
    ("migraine", "hypertension"): "Migraine = severe headache, visual disturbances, light sensitivity, neck stiffness, nausea. Hypertension = headache, dizziness, blurred vision, chest pain.",
    ("migraine", "diabetes"): "Migraine = severe headache, visual issues, light sensitivity. Diabetes = thirst, frequent urination, hunger, slow healing.",
    ("allergy", "common cold"): "Allergy = itchy/watery eyes, sneezing, NO fever. Cold = sore throat, mild fever, fatigue, body aches.",
    ("psoriasis", "impetigo"): "Psoriasis = red scaly patches, silvery scales, nail changes. Impetigo = honey-colored crusts, contagious, facial sores.",
    ("psoriasis", "arthritis"): "Psoriasis = red scaly skin patches, nail changes. Arthritis = joint pain, stiffness, swelling.",
    ("drug reaction", "hypertension"): "Drug reaction = metallic taste, rash, after new medication, dizziness. Hypertension = persistent headache, blurred vision, chest pain.",
    ("drug reaction", "malaria"): "Drug reaction = after medication, metallic taste, rash. Malaria = fever with chills, cyclic pattern, muscle pain.",
    ("peptic ulcer disease", "gastroesophageal reflux disease"): "Peptic ulcer = burning stomach pain, pain comes and goes, nausea. GERD = acid reflux, heartburn, regurgitation.",
    ("chicken pox", "typhoid"): "Chicken pox = itchy blisters all over body, fever. Typhoid = prolonged fever, abdominal pain, constipation/diarrhea.",
    ("dengue", "malaria"): "Dengue = high fever, severe body pain, headache, rash, vomiting. Malaria = fever with chills/sweats, cyclic pattern.",
    ("dengue", "chicken pox"): "Dengue = high fever, severe body pain, headache, red spots. Chicken pox = itchy blisters all over body.",
    ("arthritis", "cervical spondylosis"): "Arthritis = joint pain/stiffness in multiple joints. Cervical spondylosis = neck pain, numbness in arms/legs.",
}


def _first_pass(text: str, target_client, target_model: str) -> str:
    prompt = (
        "Classify the following patient symptom description into exactly one "
        f"of these diagnoses: {', '.join(CLASS_LABELS)}.\n\n"
        f"Symptoms: {text}\n\n"
        "Respond with just the diagnosis name, nothing else."
    )
    response = target_client.messages.create(
        model=target_model,
        max_tokens=64,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text.strip().lower()


def _extract_label(result: str) -> str | None:
    for label in CLASS_LABELS:
        if label in result:
            return label
    for label in CLASS_LABELS:
        words = label.split()
        if all(word in result for word in words):
            return label
    return None


def _verify(text: str, candidate1: str, candidate2: str, target_client, target_model: str) -> str:
    pair = (candidate1, candidate2)
    if pair not in CONFUSION_PAIRS:
        pair = (candidate2, candidate1)
    
    guide = CONFUSION_PAIRS.get(pair, "")
    
    prompt = (
        f"Compare these two possible diagnoses for the patient:\n"
        f"Option A: {candidate1}\n"
        f"Option B: {candidate2}\n\n"
        f"Key differences: {guide}\n\n"
        f"Patient symptoms: {text}\n\n"
        f"Which diagnosis (A or B) fits better? Respond with ONLY '{candidate1}' or '{candidate2}', nothing else."
    )
    response = target_client.messages.create(
        model=target_model,
        max_tokens=64,
        messages=[{"role": "user", "content": prompt}],
    )
    result = response.content[0].text.strip().lower()
    
    if candidate1 in result:
        return candidate1
    elif candidate2 in result:
        return candidate2
    
    # Fallback: check for A/B
    if result.strip() == "a":
        return candidate1
    elif result.strip() == "b":
        return candidate2
    
    return candidate1  # default to first pass


def classify(text: str, target_client, target_model: str) -> str:
    # First pass
    first_result = _first_pass(text, target_client, target_model)
    first_label = _extract_label(first_result)
    
    if first_label is None:
        return first_result  # can't extract, return raw
    
    # Check if this label is commonly confused with another
    needs_verification = False
    verify_pair = None
    for pair in CONFUSION_PAIRS:
        if first_label in pair:
            needs_verification = True
            verify_pair = pair
            break
    
    if not needs_verification:
        return first_label
    
    # Do verification
    other = verify_pair[0] if verify_pair[1] == first_label else verify_pair[1]
    verified = _verify(text, first_label, other, target_client, target_model)
    
    return verified
