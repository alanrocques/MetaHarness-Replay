Iteration 1 dropped from 69% to 28% accuracy. Analyzing the failure trace reveals why:

1. **Token limit truncation**: Many responses hit the 256 token limit mid-reasoning (e.g., example 66: "The symptom profile of burning stomach pain + heartburn + nausea + indigestion, with pain that comes and goes, aligns most" - truncated). The extraction logic then failed.

2. **Overwhelming prompt**: The differentiation guide was too long, making the prompt 600+ tokens. This confused the model rather than helping it.

3. **Broken extraction**: When the model output verbose reasoning, simple string matching often matched wrong labels mentioned in the reasoning text rather than the final answer.

4. **Regression on previously correct examples**: Many examples iteration 0 got right (like varicose veins, UTI, common cold) became wrong because the model over-thought with the long guide.

This iteration:
- Keeps the critical 'dengue' fix that was missing in iteration 0
- Returns to a concise prompt style similar to the successful baseline
- Uses a much shorter, more focused quick-reference guide instead of verbose differentiators
- Reduces max_tokens back to 64 to force a short answer
- Keeps simple label extraction but adds a fallback for multi-word labels

The goal is to get back near the 69% baseline while fixing the dengue cases, then iterate further.
