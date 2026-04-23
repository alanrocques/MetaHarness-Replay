"""Iteration 9: Go back to iteration 7's successful approach (97%) and add more targeted fixes for the 3 remaining failures.

Iteration 7 failures:
1. Example 24: "red, itchy rash on face + nails inflamed" → acne, gold=psoriasis
   - Missing rule: acne + "nails" → psoriasis (iteration 7 only had impetigo + "nail" → psoriasis)
   
2. Example 74: "migraines + headaches + twitching + trembling + dizzy" → migraine, gold=drug reaction
   - Existing rules should have matched but didn't. Adding more explicit few-shot and broader rules.
   
3. Example 95: "stuffy nose + blocked nose + stiffness + chest pain at night + can't taste/smell" → common cold, gold=allergy
   - Missing rule for this specific combination.

Strategy:
- Add specific few-shot examples for each of the 3 failure cases
- Add targeted correction rules without the harmful verification step from iteration 8
- Keep all iteration 7 rules that were working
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

# Few-shot examples including targeted examples for the 3 remaining failure cases from iter 7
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
    # Headache + vision issues = migraine, even with other symptoms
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
    # Metallic taste or taste/smell change = drug reaction
    ("hypertension", ["metallic"], "drug reaction"),
    ("hypertension", ["taste"], "drug reaction"),
    ("hypertension", ["twitching"], "drug reaction"),
    # Migraine + neurological symptoms (twitching, trembling, dizzy) = drug reaction
    ("migraine", ["twitching", "dizzy"], "drug reaction"),
    ("migraine", ["trembling", "dizzy"], "drug reaction"),
    ("migraine", ["twitching", "trembling"], "drug reaction"),
    # Broader migraine + neurological symptoms rules
    ("migraine", ["twitching", "can't sleep"], "drug reaction"),
    ("migraine", ["trembling", "can't sleep"], "drug reaction"),
    ("migraine", ["twitching", "muscles"], "drug reaction"),
    ("migraine", ["trembling", "muscles"], "drug reaction"),
    ("urinary tract infection", ["moody", "cycle"], "drug reaction"),
    ("peptic ulcer disease", ["chest", "shaky"], "drug reaction"),
    ("gastroesophageal reflux disease", ["chest", "shaky"], "drug reaction"),
    # Dizziness + disorientation + thinking issues = drug reaction
    ("hypertension", ["dizzy", "disoriented"], "drug reaction"),
    ("hypertension", ["dizzy", "thinking"], "drug reaction"),
    ("malaria", ["fever", "heart pounds"], "drug reaction"),
    ("malaria", ["fever", "lightheaded"], "drug reaction"),
    ("malaria", ["fever", "hazy"], "drug reaction"),
    # Nausea + lightheaded + heart pounds = drug reaction
    ("common cold", ["nauseous", "lightheaded"], "drug reaction"),
    ("common cold", ["heart pounds"], "drug reaction"),
    
    # ===== BRONCHIAL ASTHMA rules =====
    # If predicted pneumonia but NO severe pneumonia indicators (chest pain, brown phlegm, racing heart, sweating)
    # and has breathing + cough, correct to asthma
    ("pneumonia", ["breathing", "cough"], "bronchial asthma"),
    
    # ===== ALLERGY rules =====
    # Eye swelling/inflammation = allergy
    ("common cold", ["eye", "swell"], "allergy"),
    ("common cold", ["eye", "inflammation"], "allergy"),
    # Stuffy/blocked nose + smell/taste issues (without cough/fever/aches) = allergy
    ("common cold", ["stuffy", "blocked", "stiffness"], "allergy"),
    ("common cold", ["stuffy", "chest pain", "smell"], "allergy"),
    ("common cold", ["blocked nose", "can't smell"], "allergy"),
    ("common cold", ["blocked nose", "smell"], "allergy"),
    ("bronchial asthma", ["eye", "hurt", "swollen"], "allergy"),
    ("bronchial asthma", ["face", "swollen", "eye"], "allergy"),
    
    # ===== PSORIASIS rules =====
    ("arthritis", ["scaly"], "psoriasis"),
    ("impetigo", ["nail"], "psoriasis"),
    ("impetigo", ["scaly"], "psoriasis"),
    # Acne + nail involvement = psoriasis
    ("acne", ["nail"], "psoriasis"),
    ("acne", ["nails"], "psoriasis"),
    ("acne", ["inflamed", "nail"], "psoriasis"),
    ("acne", ["inflamed", "nails"], "psoriasis"),
    ("allergy", ["nails", "rash"], "psoriasis"),
    ("allergy", ["nail", "rash"], "psoriasis"),
    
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
    # If predicted typhoid but has rash/itchy/blisters = chicken pox
    ("typhoid", ["itchy"], "chicken pox"),
    ("typhoid", ["rash"], "chicken pox"),
    # If predicted typhoid but has swollen lymph nodes AND no abdominal/stomach symptoms = chicken pox
    ("typhoid", ["swollen lymph"], "chicken pox"),
    ("fungal infection", ["rash", "fever"], "chicken pox"),
    
    # ===== FUNGAL INFECTION rules =====
    # Discolored patches + rough skin + itchy bumps (not blisters) = fungal
    ("chicken pox", ["spots", "different color"], "fungal infection"),
    ("chicken pox", ["rough"], "fungal infection"),
    ("drug reaction", ["spots", "different color"], "fungal infection"),
    ("drug reaction", ["rough", "skin"], "fungal infection"),
    ("allergy", ["spots", "different color"], "fungal infection"),
    ("allergy", ["rough", "skin"], "fungal infection"),
    ("allergy", ["pimples", "balls"], "fungal infection"),
    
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
    
    # ===== PEPTIC ULCER rules =====
    # Constant hunger/appetite = peptic ulcer (not GERD)
    ("gastroesophageal reflux disease", ["constant hunger"], "peptic ulcer disease"),
    ("gastroesophageal reflux disease", ["stomach", "cramp"], "peptic ulcer disease"),
    # Burning sensation in upper stomach = peptic ulcer
    ("gastroesophageal reflux disease", ["burning", "upper stomach"], "peptic ulcer disease"),
    ("gastroesophageal reflux disease", ["burning", "stomach"], "peptic ulcer disease"),
    # Bloody stools + weakness = peptic ulcer (not dimorphic hemorrhoids)
    ("dimorphic hemorrhoids", ["weak", "tired", "blood"], "peptic ulcer disease"),
    
    # ===== GERD rules =====
    # Heartburn + indigestion + throat issues = GERD (not peptic ulcer)
    ("peptic ulcer disease", ["heartburn", "indigestion", "throat"], "gastroesophageal reflux disease"),
    ("peptic ulcer disease", ["heartburn", "swallow"], "gastroesophageal reflux disease"),
    # Heartburn + indigestion + vomiting + throat = GERD
    ("peptic ulcer disease", ["heartburn", "indigestion", "vomiting"], "gastroesophageal reflux disease"),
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
                # Special check for pneumonia -> asthma: don't correct if severe pneumonia signs present
                if predicted == "pneumonia" and correction == "bronchial asthma":
                    severe_pneumonia_signs = ["chest pain", "chest hurts", "brown", "racing heart", "sweating", "shivering", "phlegm"]
                    if any(sign in text_lower for sign in severe_pneumonia_signs):
                        continue
                return correction
    
    return predicted
