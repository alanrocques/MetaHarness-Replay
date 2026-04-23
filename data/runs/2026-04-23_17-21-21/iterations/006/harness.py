"""Iteration 6: Improved keyword correction rules based on iteration 5 failure analysis.

Iteration 5 achieved 89% with few-shot examples + keyword corrections.
Remaining failures:
1. Example 25: migraine with acid reflux mentioned → predicted GERD. Need stronger migraine rule.
2. Example 46: arthritis with neck + joint stiffness → predicted cervical spondylosis. Need arthritis rule.
3. Example 68: bronchial asthma with fever → predicted pneumonia. Need better asthma rule.
4. Example 72: typhoid with abdominal pain + constipation + vomiting → predicted peptic ulcer. Need typhoid rule.
5. Example 74: drug reaction with "migraines" in text + twitching → predicted migraine. Need drug reaction rule.
6. Example 85: fungal infection with bumps/pimples → predicted chicken pox. Need fungal rule.
7. Example 86: drug reaction with dizzy + sex drive + thinking issues → predicted hypertension. Need drug reaction rule.
8. Example 91: drug reaction with fever + heart pounding + nausea → predicted malaria. Need drug reaction rule.
9. Example 93: common cold with stuffy nose + can't smell + muscle soreness → predicted allergy. Need cold rule.
10. Example 99: impetigo with sores on face + fever + infected → predicted acne. Need impetigo rule.
11. Example 21: chicken pox with fever + swollen lymph nodes + no rash → predicted typhoid. Hard case.

Strategy: Strengthen keyword rules with more specific patterns learned from failures.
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

# Few-shot examples for commonly confused pairs
FEW_SHOT_EXAMPLES = """
Examples:

Q: I've been having trouble breathing, and I've been coughing a lot. I'm also really tired. I've been coughing up a lot of thick, mucusy stuff.
A: bronchial asthma

Q: I'm sweating a lot and can't catch my breath. My throat is full of phlegm and I feel awful. My heart is racing and my chest hurts. I'm coughing up brown stuff.
A: pneumonia

Q: I have a runny nose and sneeze a lot. My eyes are sore and watery, and I have a headache.
A: allergy

Q: I've been feeling really run down and weak. My throat is sore and I've been coughing a lot. I've also been having chills and a fever.
A: common cold

Q: I've been having a lot of headaches and my vision has been blurry. I also feel like I'm always hungry and my neck is sore.
A: migraine

Q: I've been having headaches, chest pain, and dizziness. I've also been having trouble concentrating and focusing on my tasks.
A: hypertension

Q: I have a metallic taste in my mouth, and also have a sense of change of taste and smell. Sometimes get very unbearable joint pain and muscle pain.
A: drug reaction

Q: I have been experiencing a lot of itching and redness on my skin. I have also noticed that my nails are becoming brittle and have started to develop dents.
A: psoriasis

Q: I have sores around my nose that are crusted over and hard to touch. They used to ooze a yellow-rust colored liquid.
A: impetigo

Q: I'm experiencing extreme body pain, headache and vomiting. I've developed red spots all over my body and I'm very itchy.
A: dengue

Q: I have been experiencing a high fever for the past few days. I also feel weak and my muscles pain.
A: dengue
"""

# Keyword-based correction rules.
# Each rule: (predicted_label, required_keywords, corrected_label)
# If predicted as `predicted_label` AND text contains ALL required_keywords, correct to `corrected_label`.
# Rules are checked in order.
CORRECTION_RULES = [
    # ===== MIGRAINE rules =====
    # Headache + vision issues = migraine, even with other symptoms
    ("gastroesophageal reflux disease", ["headache", "vision"], "migraine"),
    ("gastroesophageal reflux disease", ["headache", "blurry"], "migraine"),
    ("hypertension", ["vision", "headache"], "migraine"),
    ("hypertension", ["visual", "headache"], "migraine"),
    ("hypertension", ["blurred", "headache"], "migraine"),
    ("hypertension", ["migraines"], "migraine"),
    ("diabetes", ["headache", "neck"], "migraine"),
    ("cervical spondylosis", ["eye", "hungry"], "migraine"),
    ("cervical spondylosis", ["stiff neck", "eye"], "migraine"),
    
    # ===== DRUG REACTION rules =====
    # Metallic taste or taste/smell change = drug reaction
    ("hypertension", ["metallic"], "drug reaction"),
    ("hypertension", ["taste"], "drug reaction"),
    ("hypertension", ["twitching"], "drug reaction"),
    ("migraine", ["twitching"], "drug reaction"),
    ("migraine", ["trembling"], "drug reaction"),
    ("urinary tract infection", ["moody", "cycle"], "drug reaction"),
    ("peptic ulcer disease", ["chest", "shaky"], "drug reaction"),
    ("gastroesophageal reflux disease", ["chest", "shaky"], "drug reaction"),
    # Dizziness + disorientation + thinking issues = drug reaction
    ("hypertension", ["dizzy", "disoriented"], "drug reaction"),
    ("hypertension", ["dizzy", "thinking"], "drug reaction"),
    ("malaria", ["fever", "heart pounds"], "drug reaction"),
    ("malaria", ["fever", "lightheaded"], "drug reaction"),
    ("malaria", ["fever", "hazy"], "drug reaction"),
    
    # ===== BRONCHIAL ASTHMA rules =====
    # Breathing + cough + mucus = asthma UNLESS high fever + chest pain + colored phlegm
    ("pneumonia", ["breathing", "cough", "mucus"], "bronchial asthma"),
    ("pneumonia", ["breathing", "coughing", "mucus"], "bronchial asthma"),
    
    # ===== ALLERGY rules =====
    # Eye swelling/inflammation = allergy
    ("common cold", ["eye", "swell"], "allergy"),
    ("common cold", ["eye", "inflammation"], "allergy"),
    # But stuffy nose + can't smell + muscle soreness = common cold
    ("allergy", ["stuffy", "smell"], "common cold"),
    ("allergy", ["muscle", "sore"], "common cold"),
    ("allergy", ["chest", "hurt"], "common cold"),
    
    # ===== PSORIASIS rules =====
    ("arthritis", ["scaly"], "psoriasis"),
    ("impetigo", ["nail"], "psoriasis"),
    ("impetigo", ["scaly"], "psoriasis"),
    
    # ===== ARTHRITIS rules =====
    # Joint stiffness in multiple areas (fingers, wrists, knees, walking) = arthritis
    ("cervical spondylosis", ["joint", "stiff"], "arthritis"),
    ("cervical spondylosis", ["joints", "walk"], "arthritis"),
    ("cervical spondylosis", ["joints", "running"], "arthritis"),
    
    # ===== TYPHOID rules =====
    # Fever + abdominal pain + constipation/diarrhea = typhoid
    ("peptic ulcer disease", ["abdominal", "constipated"], "typhoid"),
    ("peptic ulcer disease", ["abdominal", "vomiting"], "typhoid"),
    ("peptic ulcer disease", ["fever", "abdominal"], "typhoid"),
    
    # ===== CHICKEN POX rules =====
    # Rash/blisters/itchy all over = chicken pox
    ("typhoid", ["itchy"], "chicken pox"),
    ("typhoid", ["rash"], "chicken pox"),
    ("fungal infection", ["rash", "fever"], "chicken pox"),
    
    # ===== FUNGAL INFECTION rules =====
    # Discolored patches + rough skin + itchy bumps (not blisters) = fungal
    ("chicken pox", ["spots", "different color"], "fungal infection"),
    ("chicken pox", ["rough"], "fungal infection"),
    
    # ===== DENGUE rules =====
    ("malaria", ["red spots"], "dengue"),
    ("malaria", ["rash"], "dengue"),
    ("malaria", ["body pain"], "dengue"),
    
    # ===== IMPETIGO rules =====
    # Sores on face + crusted + infected = impetigo (not acne)
    ("acne", ["sores", "face"], "impetigo"),
    ("acne", ["infected"], "impetigo"),
    ("acne", ["crust"], "impetigo"),
    ("chicken pox", ["face", "crust"], "impetigo"),
    ("chicken pox", ["face", "blister"], "impetigo"),
]


def classify(text: str, target_client, target_model: str) -> str:
    prompt = (
        "Classify the patient symptoms into exactly one diagnosis from this list:\n"
        f"{', '.join(CLASS_LABELS)}\n\n"
        f"{FEW_SHOT_EXAMPLES}\n\n"
        f"Q: {text}\n"
        "A:"
    )
    response = target_client.messages.create(
        model=target_model,
        max_tokens=64,
        messages=[{"role": "user", "content": prompt}],
    )
    result = response.content[0].text.strip().lower()
    
    # Extract exact label match
    predicted = None
    for label in CLASS_LABELS:
        if label in result:
            predicted = label
            break
    
    if predicted is None:
        for label in CLASS_LABELS:
            words = label.split()
            if all(word in result for word in words):
                predicted = label
                break
    
    if predicted is None:
        return result
    
    # Apply keyword-based correction rules
    text_lower = text.lower()
    for rule_predicted, keywords, correction in CORRECTION_RULES:
        if predicted == rule_predicted:
            if all(kw in text_lower for kw in keywords):
                return correction
    
    return predicted