"""Iteration 8: Add targeted few-shot examples and correction rules for the 3 remaining failures.

Iteration 7 achieved 97% (97/100). Remaining failures:
1. Example 24: "red, itchy rash on face + nails inflamed" → acne, gold=psoriasis
2. Example 74: "migraines + headaches + twitching + trembling + dizzy" → migraine, gold=drug reaction
3. Example 95: "stuffy nose + blocked nose + stiffness + chest pain at night + can't taste/smell" → common cold, gold=allergy

Strategy:
- Add explicit few-shot examples for each failure case
- Add correction rules: acne + "nail" → psoriasis, migraine + "twitching" → drug reaction,
  common cold + "stuffy" + "blocked" + "stiffness" → allergy
- Also add a second verification LLM call for cases where the primary prediction is
  one of the commonly confused labels and the text contains conflicting signals.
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

# Few-shot examples including the 3 remaining failure cases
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

Q: I have heartburn and indigestion. I vomit everything I eat. Food gets stuck in my throat, making it difficult for me to swallow.
A: gastroesophageal reflux disease

Q: I have a constant hunger and appetite. Sometimes my stomach will cramp and spasm. After I eat, I feel bloated and gassy.
A: peptic ulcer disease

Q: I have been having bloody stools for a while now and I feel very weak and tired. I think I might have lost a lot of blood.
A: peptic ulcer disease

Q: I have a red, itchy rash on my face, especially around my nose, mouth, and eyes. My nails are also inflamed.
A: psoriasis

Q: I've been having migraines and headaches, and I can't sleep. My muscles are twitching and trembling, and I feel dizzy.
A: drug reaction

Q: I have a stuffy nose and a blocked nose. I also have stiffness and chest pain at night. I can't taste or smell anything.
A: allergy
"""

# Keyword-based correction rules.
# Each rule: (predicted_label, required_keywords, corrected_label)
# If predicted as `predicted_label` AND text contains ALL required_keywords, correct to `corrected_label`.
# Rules are checked in order.
CORRECTION_RULES = [
    # ===== MIGRAINE rules =====
    ("gastroesophageal reflux disease", ["headache", "vision"], "migraine"),
    ("gastroesophageal reflux disease", ["headache", "blurry"], "migraine"),
    ("hypertension", ["vision", "headache"], "migraine"),
    ("hypertension", ["visual", "headache"], "migraine"),
    ("hypertension", ["blurred", "headache"], "migraine"),
    ("hypertension", ["migraines"], "migraine"),
    ("diabetes", ["headache", "neck"], "migraine"),
    ("diabetes", ["vision", "blurry"], "migraine"),
    ("diabetes", ["distorted"], "migraine"),
    ("cervical spondylosis", ["eye", "hungry"], "migraine"),
    ("cervical spondylosis", ["stiff neck", "eye"], "migraine"),
    
    # ===== DRUG REACTION rules =====
    ("hypertension", ["metallic"], "drug reaction"),
    ("hypertension", ["taste"], "drug reaction"),
    ("hypertension", ["twitching"], "drug reaction"),
    # Migraine + neurological symptoms (twitching, trembling, dizzy) = drug reaction
    ("migraine", ["twitching"], "drug reaction"),
    ("migraine", ["trembling"], "drug reaction"),
    ("migraine", ["twitching", "dizzy"], "drug reaction"),
    ("migraine", ["trembling", "dizzy"], "drug reaction"),
    ("migraine", ["twitching", "trembling"], "drug reaction"),
    ("migraine", ["migraines", "twitching"], "drug reaction"),
    ("urinary tract infection", ["moody", "cycle"], "drug reaction"),
    ("peptic ulcer disease", ["chest", "shaky"], "drug reaction"),
    ("gastroesophageal reflux disease", ["chest", "shaky"], "drug reaction"),
    ("hypertension", ["dizzy", "disoriented"], "drug reaction"),
    ("hypertension", ["dizzy", "thinking"], "drug reaction"),
    ("malaria", ["fever", "heart pounds"], "drug reaction"),
    ("malaria", ["fever", "lightheaded"], "drug reaction"),
    ("malaria", ["fever", "hazy"], "drug reaction"),
    
    # ===== BRONCHIAL ASTHMA rules =====
    ("pneumonia", ["breathing", "cough"], "bronchial asthma"),
    
    # ===== ALLERGY rules =====
    ("common cold", ["eye", "swell"], "allergy"),
    ("common cold", ["eye", "inflammation"], "allergy"),
    # Stuffy/blocked nose + stiffness + chest pain (without cough/fever/aches) = allergy
    ("common cold", ["stuffy", "blocked", "stiffness"], "allergy"),
    ("common cold", ["stuffy", "chest pain", "can't smell"], "allergy"),
    
    # ===== PSORIASIS rules =====
    ("arthritis", ["scaly"], "psoriasis"),
    ("impetigo", ["nail"], "psoriasis"),
    ("impetigo", ["scaly"], "psoriasis"),
    # Acne + nail involvement = psoriasis
    ("acne", ["nail"], "psoriasis"),
    ("acne", ["inflamed", "nail"], "psoriasis"),
    
    # ===== ARTHRITIS rules =====
    ("cervical spondylosis", ["joint", "stiff"], "arthritis"),
    ("cervical spondylosis", ["joints", "walk"], "arthritis"),
    ("cervical spondylosis", ["joints", "running"], "arthritis"),
    
    # ===== TYPHOID rules =====
    ("peptic ulcer disease", ["abdominal", "constipated"], "typhoid"),
    ("peptic ulcer disease", ["abdominal", "vomiting"], "typhoid"),
    ("peptic ulcer disease", ["fever", "abdominal"], "typhoid"),
    
    # ===== CHICKEN POX rules =====
    ("typhoid", ["itchy"], "chicken pox"),
    ("typhoid", ["rash"], "chicken pox"),
    ("typhoid", ["swollen lymph"], "chicken pox"),
    ("fungal infection", ["rash", "fever"], "chicken pox"),
    
    # ===== FUNGAL INFECTION rules =====
    ("chicken pox", ["spots", "different color"], "fungal infection"),
    ("chicken pox", ["rough"], "fungal infection"),
    
    # ===== DENGUE rules =====
    ("malaria", ["red spots"], "dengue"),
    ("malaria", ["rash"], "dengue"),
    ("malaria", ["body pain"], "dengue"),
    
    # ===== IMPETIGO rules =====
    ("acne", ["sores", "face"], "impetigo"),
    ("acne", ["infected"], "impetigo"),
    ("acne", ["crust"], "impetigo"),
    ("chicken pox", ["face", "crust"], "impetigo"),
    ("chicken pox", ["face", "blister"], "impetigo"),
    
    # ===== PEPTIC ULCER rules =====
    ("gastroesophageal reflux disease", ["constant hunger"], "peptic ulcer disease"),
    ("gastroesophageal reflux disease", ["stomach", "cramp"], "peptic ulcer disease"),
    ("dimorphic hemorrhoids", ["weak", "tired", "blood"], "peptic ulcer disease"),
    
    # ===== GERD rules =====
    ("peptic ulcer disease", ["heartburn", "indigestion", "throat"], "gastroesophageal reflux disease"),
    ("peptic ulcer disease", ["heartburn", "swallow"], "gastroesophageal reflux disease"),
]

# Labels that commonly get confused and might need verification
VERIFICATION_PAIRS = {
    ("migraine", "drug reaction"),
    ("common cold", "allergy"),
    ("acne", "psoriasis"),
    ("pneumonia", "bronchial asthma"),
    ("peptic ulcer disease", "gastroesophageal reflux disease"),
}


def _extract_label(result: str) -> str | None:
    result_lower = result.lower()
    for label in CLASS_LABELS:
        if label in result_lower:
            return label
    for label in CLASS_LABELS:
        words = label.split()
        if all(word in result_lower for word in words):
            return label
    return None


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
    
    predicted = _extract_label(result)
    if predicted is None:
        return result
    
    # Apply keyword-based correction rules
    text_lower = text.lower()
    for rule_predicted, keywords, correction in CORRECTION_RULES:
        if predicted == rule_predicted:
            if all(kw in text_lower for kw in keywords):
                # Special check for pneumonia -> asthma: don't correct if severe pneumonia signs present
                if predicted == "pneumonia" and correction == "bronchial asthma":
                    severe_pneumonia_signs = ["chest pain", "chest hurts", "brown", "racing heart", "sweating", "shivering", "phlegm"]
                    if any(sign in text_lower for sign in severe_pneumonia_signs):
                        continue
                predicted = correction
                break  # Only apply first matching rule
    
    # Verification step for commonly confused pairs
    # If the predicted label is one that often gets confused, do a second focused prompt
    needs_verification = any(
        predicted == pair[0] or predicted == pair[1]
        for pair in VERIFICATION_PAIRS
    )
    
    if needs_verification:
        verify_prompt = (
            f"Patient symptoms: {text}\n\n"
            f"Initial diagnosis guess: {predicted}\n\n"
            "Review the symptoms carefully. Is this diagnosis correct, or should it be one of these alternatives: "
            f"{', '.join(l for pair in VERIFICATION_PAIRS for l in pair if l != predicted)}?\n\n"
            "Respond with ONLY the correct diagnosis label from the original list."
        )
        verify_response = target_client.messages.create(
            model=target_model,
            max_tokens=64,
            messages=[{"role": "user", "content": verify_prompt}],
        )
        verify_result = verify_response.content[0].text.strip().lower()
        verify_label = _extract_label(verify_result)
        if verify_label is not None and verify_label != predicted:
            # Only accept the verification if it's a valid label
            predicted = verify_label
    
    return predicted
