# 01 - LLM Fundamentals — Solutions

1. Dividing logits by $T \to 0^+$ magnifies the gap between the top logit and all others, sending softmax mass to 1.0 on argmax.
2. The model sees multi-character subword IDs, not individual characters.
