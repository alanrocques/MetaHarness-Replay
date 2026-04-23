The baseline harness had a critical bug: 'dengue' was missing from CLASS_LABELS, causing 2 definite failures (examples 5 and 50). Additionally, analysis of the 31 failures shows several confusion patterns:

1. Bronchial asthma vs pneumonia (5 cases): Both involve breathing difficulty and cough, but pneumonia has fever/fatigue while asthma is more about wheezing/triggers.
2. Migraine vs hypertension/diabetes/cervical spondylosis (6 cases): Headache + blurred vision appears in multiple conditions. Need to guide the model that migraine has severe throbbing pain, visual aura, and neck stiffness.
3. Allergy vs common cold (3 cases): Both have nasal symptoms. Allergy has itchy/watery eyes and no fever; cold has sore throat and mild fever.
4. Drug reaction (6 cases): Very varied symptoms (metallic taste, joint pain, dizziness, rash) that get misclassified as malaria, GERD, migraine, etc. Need to highlight the post-medication/taste-change pattern.
5. Skin conditions (4 cases): Psoriasis, impetigo, fungal infection, chicken pox all confused. Need to distinguish scaly patches vs honey crusts vs discolored patches vs all-over blisters.

This iteration adds: (1) the missing 'dengue' label, (2) a detailed differentiation guide in the prompt to help the model reason about key distinguishing features, (3) chain-of-thought prompting, and (4) a post-processing step to extract the exact label from the response.
