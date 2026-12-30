# 09 — Distributed Training ("DDP, FSDP & ZeRO-1/2/3 Memory Scaling")

**Start here:** [lesson.md](lesson.md)

## Quick files
- [lesson.md](lesson.md) — 10-section Quest lesson
- [src/scratch.py](src/scratch.py) — DDP gradient all-reduce simulation + ZeRO-1/2/3 & 3D parallelism memory calculator
- [src/real_tool.py](src/real_tool.py) — PyTorch multi-rank DDP gradient equivalence + ZeRO memory chart (`assets/zero_memory.png`)
- [tests/test_quest.py](tests/test_quest.py) — Ring all-reduce mean, ZeRO memory scaling, and PyTorch DDP gradient equivalence tests
- [boss-fight/README.md](boss-fight/README.md) — Multi-Rank DDP Simulator & Memory Planner challenge
- [cards.csv](cards.csv) — 10 Anki recall cards
