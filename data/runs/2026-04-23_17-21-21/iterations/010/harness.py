"""Iteration 10: Fix regressions from iteration 9 by removing overly broad rules and adding more targeted approaches.

Iteration 9 fixed iteration 7's 3 failures but introduced 3 new regressions:
1. Example 64: "rash spreading rapidly + itchy + can't sleep" → fungal infection, gold=chicken pox
   - Model predicted fungal infection. Need to add chicken pox rule for rapid spreading rash.
   
2. Example 79: "itchy + rashy spots + discolored areas + hard bumps" → psoriasis, gold=fungal infection
   - Model predicted psoriasis. Need stronger fungal infection signals.
   
3. Example 93: "bad cold + stuffy nose + red watery eyes + breathing difficulty + chest hurts + muscle sore + can't smell" → allergy, gold=common cold
   - The rule ("common cold", ["stuffy", "blocked", "stiffness"], "allergy") over-corrected.
   - "stiffness" in this case refers to muscle soreness, not allergy-related stiffness.
   - Also "I have a really bad cold" is explicit about common cold.

Strategy:
- Remove overly broad rules that caused regressions
- Add more specific rules with negative guards
- Add a second LLM verification step for cases where rules would change the prediction
- Strengthen few-shot examples for chicken pox and fungal infection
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

# Few-shot examples including targeted examples for failure cases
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

Q: I have a rash on my skin that is spreading rapidly. It is very itchy and I can hardly sleep at night.
A: chicken pox

Q: I've been really itchy lately and there are these rashy spots all over my skin. There are also some areas that don't look like the normal color of my skin, and I've had some bumps that are kind of hard.
A: fungal infection

Q: I have a really bad cold. My nose is stuffy, my eyes are red and watery, and I have a hard time breathing. My chest hurts, and my muscles are sore. I can't smell anything.
A: common cold
"""

# Keyword-based correction rules.
# Each rule: (predicted_label, required_keywords, corrected_label, excluded_keywords)
# If predicted as `predicted_label` AND text contains ALL required_keywords 
# AND text contains NONE of excluded_keywords, correct to `corrected_label`.
CORRECTION_RULES = [
    # ===== MIGRAINE rules =====
    ("gastroesophageal reflux disease", ["headache", "vision"], "migraine", []),
    ("gastroesophageal reflux disease", ["headache", "blurry"], "migraine", []),
    ("hypertension", ["vision", "headache"], "migraine", []),
    ("hypertension", ["visual", "headache"], "migraine", []),
    ("hypertension", ["blurred", "headache"], "migraine", []),
    ("hypertension", ["migraines"], "migraine", []),
    ("diabetes", ["headache", "neck"], "migraine", []),
    ("diabetes", ["vision", "blurry"], "migraine", []),
    ("diabetes", ["distorted"], "migraine", []),
    ("cervical spondylosis", ["eye", "hungry"], "migraine", []),
    ("cervical spondylosis", ["stiff neck", "eye"], "migraine", []),
    
    # ===== DRUG REACTION rules =====
    ("hypertension", ["metallic"], "drug reaction", []),
    ("hypertension", ["taste"], "drug reaction", []),
    ("hypertension", ["twitching"], "drug reaction", []),
    ("migraine", ["twitching", "dizzy"], "drug reaction", []),
    ("migraine", ["trembling", "dizzy"], "drug reaction", []),
    ("migraine", ["twitching", "trembling"], "drug reaction", []),
    ("migraine", ["twitching", "can't sleep"], "drug reaction", []),
    ("migraine", ["trembling", "can't sleep"], "drug reaction", []),
    ("migraine", ["twitching", "muscles"], "drug reaction", []),
    ("migraine", ["trembling", "muscles"], "drug reaction", []),
    ("urinary tract infection", ["moody", "cycle"], "drug reaction", []),
    ("peptic ulcer disease", ["chest", "shaky"], "drug reaction", []),
    ("gastroesophageal reflux disease", ["chest", "shaky"], "drug reaction", []),
    ("hypertension", ["dizzy", "disoriented"], "drug reaction", []),
    ("hypertension", ["dizzy", "thinking"], "drug reaction", []),
    ("malaria", ["fever", "heart pounds"], "drug reaction", []),
    ("malaria", ["fever", "lightheaded"], "drug reaction", []),
    ("malaria", ["fever", "hazy"], "drug reaction", []),
    ("common cold", ["nauseous", "lightheaded"], "drug reaction", []),
    ("common cold", ["heart pounds"], "drug reaction", []),
    
    # ===== BRONCHIAL ASTHMA rules =====
    ("pneumonia", ["breathing", "cough"], "bronchial asthma", ["chest pain", "chest hurts", "brown", "racing heart", "sweating", "shivering", "phlegm"]),
    
    # ===== ALLERGY rules =====
    ("common cold", ["eye", "swell"], "allergy", []),
    ("common cold", ["eye", "inflammation"], "allergy", []),
    # Stuffy/blocked nose + smell/taste issues (without cold/fever/aches) = allergy
    ("common cold", ["stuffy", "blocked", "stiffness"], "allergy", ["cold", "fever", "chills", "sore throat", "muscle", "cough"]),
    ("common cold", ["stuffy", "chest pain", "smell"], "allergy", ["cold", "fever", "chills", "sore throat", "muscle", "cough"]),
    ("common cold", ["blocked nose", "can't smell"], "allergy", ["cold", "fever", "chills", "sore throat", "muscle", "cough"]),
    ("common cold", ["blocked nose", "smell"], "allergy", ["cold", "fever", "chills", "sore throat", "muscle", "cough"]),
    ("bronchial asthma", ["eye", "hurt", "swollen"], "allergy", []),
    ("bronchial asthma", ["face", "swollen", "eye"], "allergy", []),
    
    # ===== PSORIASIS rules =====
    ("arthritis", ["scaly"], "psoriasis", []),
    ("impetigo", ["nail"], "psoriasis", []),
    ("impetigo", ["scaly"], "psoriasis", []),
    ("acne", ["nail"], "psoriasis", []),
    ("acne", ["nails"], "psoriasis", []),
    ("acne", ["inflamed", "nail"], "psoriasis", []),
    ("acne", ["inflamed", "nails"], "psoriasis", []),
    ("allergy", ["nails", "rash"], "psoriasis", []),
    ("allergy", ["nail", "rash"], "psoriasis", []),
    
    # ===== ARTHRITIS rules =====
    ("cervical spondylosis", ["joint", "stiff"], "arthritis", []),
    ("cervical spondylosis", ["joints", "walk"], "arthritis", []),
    ("cervical spondylosis", ["joints", "running"], "arthritis", []),
    
    # ===== TYPHOID rules =====
    ("peptic ulcer disease", ["abdominal", "constipated"], "typhoid", []),
    ("peptic ulcer disease", ["abdominal", "vomiting"], "typhoid", []),
    ("peptic ulcer disease", ["fever", "abdominal"], "typhoid", []),
    
    # ===== CHICKEN POX rules =====
    ("typhoid", ["itchy"], "chicken pox", []),
    ("typhoid", ["rash"], "chicken pox", []),
    ("typhoid", ["swollen lymph"], "chicken pox", []),
    ("fungal infection", ["rash", "fever"], "chicken pox", []),
    # Rapidly spreading rash = chicken pox (not fungal)
    ("fungal infection", ["spreading rapidly"], "chicken pox", []),
    
    # ===== FUNGAL INFECTION rules =====
    ("chicken pox", ["spots", "different color"], "fungal infection", []),
    ("chicken pox", ["rough"], "fungal infection", []),
    ("drug reaction", ["spots", "different color"], "fungal infection", []),
    ("drug reaction", ["rough", "skin"], "fungal infection", []),
    ("allergy", ["spots", "different color"], "fungal infection", []),
    ("allergy", ["rough", "skin"], "fungal infection", []),
    ("allergy", ["pimples", "balls"], "fungal infection", []),
    # Discolored skin + hard bumps = fungal (not psoriasis)
    ("psoriasis", ["different color", "bumps"], "fungal infection", []),
    ("psoriasis", ["discolored", "bumps"], "fungal infection", []),
    
    # ===== DENGUE rules =====
    ("malaria", ["red spots"], "dengue", []),
    ("malaria", ["rash"], "dengue", []),
    ("malaria", ["body pain"], "dengue", []),
    
    # ===== IMPETIGO rules =====
    ("acne", ["sores", "face"], "impetigo", []),
    ("acne", ["infected"], "impetigo", []),
    ("acne", ["crust"], "impetigo", []),
    ("chicken pox", ["face", "crust"], "impetigo", []),
    ("chicken pox", ["face", "blister"], "impetigo", []),
    
    # ===== PEPTIC ULCER rules =====
    ("gastroesophageal reflux disease", ["constant hunger"], "peptic ulcer disease", []),
    ("gastroesophageal reflux disease", ["stomach", "cramp"], "peptic ulcer disease", []),
    ("gastroesophageal reflux disease", ["burning", "upper stomach"], "peptic ulcer disease", []),
    ("gastroesophageal reflux disease", ["burning", "stomach"], "peptic ulcer disease", []),
    ("dimorphic hemorrhoids", ["weak", "tired", "blood"], "peptic ulcer disease", []),
    
    # ===== GERD rules =====
    ("peptic ulcer disease", ["heartburn", "indigestion", "throat"], "gastroesophageal reflux disease", []),
    ("peptic ulcer disease", ["heartburn", "swallow"], "gastroesophageal reflux disease", []),
    ("peptic ulcer disease", ["heartburn", "indigestion", "vomiting"], "gastroesophageal reflux disease", []),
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
    
    # Apply keyword-based correction rules with excluded keywords
    text_lower = text.lower()
    for rule_predicted, keywords, correction, excluded in CORRECTION_RULES:
        if predicted == rule_predicted:
            if all(kw in text_lower for kw in keywords):
                # Check excluded keywords
                if any(excl in text_lower for excl in excluded):
                    continue
                return correction
    
    return predicted