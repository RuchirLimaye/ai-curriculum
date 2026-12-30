# 03 - Fine-Tuning: Cheatsheet

## Decision order (cheapest first)
`Prompt + few-shot -> RAG (fresh/private facts) -> SFT with LoRA/QLoRA (format/style/skill) -> DPO/GRPO (preferences/verifiable rewards) -> Distill + quantise (cost/latency)`

## LoRA & QLoRA defaults
- Rank `r`: `8` or `16` (start small); `lora_alpha`: `16` or `32` (`2 * r`).
- Target modules: attention + MLP linear layers (`q,k,v,o,gate,up,down`).
- QLoRA: 4-bit NF4 base weights + `bf16` compute + gradient checkpointing (`7B` fits in `~12–16 GB` VRAM).

## Data & SFT hygiene
- `500–2,000` clean examples > `50,000` noisy ones.
- Use exact `apply_chat_template` matching inference.
- Mask `system` + `user` tokens (`-100`) so loss only trains on `assistant` tokens.
- Deduplicate and assert **zero overlap** between train and val/eval IDs or texts.

## Deployment & rollback gate
- Must beat **untouched baseline** on held-out task eval **and** pass general/safety regression checks.
- Serve as versioned LoRA adapter (or tagged merged weights) for instant rollback.
