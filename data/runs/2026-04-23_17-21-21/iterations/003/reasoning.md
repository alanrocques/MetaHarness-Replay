Iteration 2 achieved 72% (up from 69% baseline) by adding a quick guide and fixing some dengue cases, but still has systematic errors on confused pairs. Looking at the failure trace:

1. **Bronchial asthma vs pneumonia** (examples 4, 6, 31, 48, 68): The model can't distinguish wheezing/dry cough (asthma) from thick mucus + fever (pneumonia). Added few-shot examples showing this exact distinction.

2. **Allergy vs common cold** (examples 9, 40, 95): The model misses that itchy/watery eyes = allergy, fever = cold. Added few-shot examples.

3. **Migraine vs hypertension** (examples 22, 25, 35, 62, 75, 88): Both have headaches and vision issues. Added few-shot showing migraine has light sensitivity/stiff neck while hypertension has dizziness/chest pain.

4. **Psoriasis vs impetigo** (examples 24, 67): Added few-shot showing scaly patches = psoriasis, honey crusts = impetigo.

5. **Drug reaction** (examples 29, 37, 74, 86, 91): Added few-shot with metallic taste + after medication.

6. **Dengue** (example 50): Added few-shot with high fever + body pain + red spots.

The few-shot examples are carefully chosen to directly address the most common confusion patterns seen in the failure trace. This should help the model learn the decision boundaries without being overwhelmed by a long differentiation guide.
