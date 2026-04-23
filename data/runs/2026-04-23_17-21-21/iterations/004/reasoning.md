Iteration 2 achieved 72% (best so far) by adding a quick guide to the baseline, but it introduced some false positives where the guide biased the model. Iteration 3 dropped to 64% because few-shot examples confused the model more.

My analysis of iteration 2's failures shows:
1. Bronchial asthma vs pneumonia: The model sees "thick mucus" and jumps to pneumonia, even when gold is asthma
2. Migraine vs hypertension: Visual symptoms exist but model picks hypertension
3. Drug reaction: Very diverse symptoms make it hard to identify
4. Allergy vs common cold: Model picks cold when itchy eyes aren't mentioned prominently
5. Psoriasis vs impetigo: Model gets confused by rash location

The key insight is that the quick guide in iteration 2 helped some cases but hurt others by introducing bias. A two-stage approach should be better:
- Stage 1: Simple baseline prompt (which got 69% on its own) for initial classification
- Stage 2: For commonly confused pairs, do a targeted verification call that ONLY compares the two most likely candidates with specific differentiators

This avoids overwhelming the model with a long guide upfront, while still providing targeted help for the most error-prone pairs. The verification call is focused and can't be biased by other unrelated conditions in a long list.
