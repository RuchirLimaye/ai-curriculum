# Boss Fight: The BIO Entity Extractor

**Goal:** Implement `extract_entities(tokens, tags)` in [starter.py](starter.py) to return `{entity_type: [surface_strings]}` from BIO tags, cleanly closing spans on `O`, `B-*`, or type changes.

## PACE Plan
1. **Plan:** Track active `(entity_type, start)` while scanning `tokens, tags`.
2. **Analyze:** Handle consecutive `B-ORG B-ORG` without an intervening `O`.
3. **Construct:** Complete `extract_entities` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Correctly extracts multi-word `B-`/`I-` entities (20 XP)
- Splits adjacent entities of the same type (`B-PER B-PER`) (10 XP)
- Handles trailing entity at end of sentence (10 XP)
