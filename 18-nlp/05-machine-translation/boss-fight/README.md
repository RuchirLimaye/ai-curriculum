# Boss Fight: The Beam Search Decoder

**Goal:** Implement `decode_beam(step_log_probs_fn, start_id, eos_id, beam_width, max_len)` in [starter.py](starter.py) so it finds the highest log-probability sequence even when greedy decoding makes a suboptimal first choice.

## PACE Plan
1. **Plan:** Maintain top-`beam_width` hypotheses `(seq, log_prob, finished)`.
2. **Analyze:** Stop expanding finished hypotheses (`eos_id`), and rank all candidates by log-prob.
3. **Construct:** Complete `decode_beam` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Finds globally optimal path missed by greedy (20 XP)
- Stops expanding `<EOS>` sequences cleanly (10 XP)
- Respects `max_len` bound (10 XP)
