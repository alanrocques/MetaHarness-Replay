Iteration 2 achieved 72% with a quick guide but had systematic failures. Iteration 4's two-stage verification regressed to 70% because it confused the model more. 

Key failure patterns from iteration 2:
1. Bronchial asthma misclassified as pneumonia (6 cases): The model sees "thick mucus" and jumps to pneumonia, even when breathing trouble + cough are primary
2. Migraine misclassified as hypertension (6 cases): Headache + vision issues should be migraine, but model picks hypertension
3. Drug reaction very hard to identify (5 cases): Diverse symptoms like metallic taste, twitching, mood changes get misclassified
4. Allergy vs cold (3 cases): Eye symptoms should indicate allergy
5. Psoriasis confused with impetigo/arthritis (3 cases): Scaly patches + nail changes should indicate psoriasis
6. Dengue vs malaria (1 case): Body pain + red spots should indicate dengue

This iteration:
1. Returns to the successful iteration 2 prompt style but replaces the quick guide with targeted few-shot examples for confused pairs
2. Adds a post-processing keyword correction layer that catches obvious misclassifications based on the text symptoms

The few-shot examples show the model the correct pattern for each confused pair. The keyword rules act as a safety net: if the model predicts pneumonia but the text mentions breathing + cough + mucus (asthma pattern), it corrects to asthma. If it predicts hypertension but the text mentions vision + headache, it corrects to migraine. This avoids the verification confusion of iteration 4 while still fixing systematic errors.
