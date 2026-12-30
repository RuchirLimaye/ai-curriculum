# Quest 04: Who's Who in a Sentence (Sequence Labeling: POS & NER)

> **Chapter:** Natural Language Processing · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `18-nlp/02-word-embeddings`  
> **Sources:** Own notes (`Learnings/03_NLP` §8.1–8.2).

---

## 1. 🎯 The Hook: How Does a Model Know "Apple" Is a Company Here and a Fruit There?

Consider:
- `"Steve Jobs founded Apple in Cupertino."` → `Apple` = **ORG**, `Cupertino` = **LOC**
- `"I ate an apple in the kitchen."` → `apple` = **O** (not an entity!)

Sequence labeling assigns **one tag to every token** in a sentence. For Named Entity Recognition (NER), entities can span multiple words (`New York City`), so we use **BIO tagging** (`B-` Beginning, `I-` Inside, `O` Outside) to mark exact entity boundaries.

---

## 2. 🧸 Toy World: BIO Tags + Context Windows

```mermaid
flowchart LR
    W["Tokens: Steve | Jobs | founded | Apple | in | New | York"] --> M["BiLSTM / Context Encoder"]
    M --> T["BIO Tags: B-PER | I-PER | O | B-ORG | O | B-LOC | I-LOC"]
```

- **POS Tagging:** Grammatical roles (`NOUN`, `VERB`, `DET`, `ADJ`).
- **NER (BIO):** Multi-token entity spans (`B-PER`, `I-PER`, `B-ORG`, `I-ORG`, `B-LOC`, `I-LOC`, `O`).
- **Why Bidirectional Context?** Reading left-to-right AND right-to-left lets the tagger see `"founded"` before `"Apple"` and `"in Cupertino"` after it.

---

## 3. ✋ Unplugged: Decode a BIO Sequence by Hand

Tokens: `["Ada", "Lovelace", "worked", "in", "London"]`
Tags:   `["B-PER", "I-PER", "O", "O", "B-LOC"]`

1. Index 0: `B-PER` starts a `PER` span (`"Ada"`).
2. Index 1: `I-PER` continues the `PER` span (`"Ada Lovelace"`).
3. Index 2–3: `O` closes the span → emit `("PER", 0, 2, "Ada Lovelace")`.
4. Index 4: `B-LOC` starts and ends → emit `("LOC", 4, 5, "London")`.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `decode_bio_spans(tokens, tags)` extracts exact `(entity_type, start, end, text)` spans from BIO tags (handling invalid `I-` transitions cleanly).
- `train_hmm_tagger` + `viterbi_decode` implement a classic probabilistic sequence tagger in pure NumPy.
- `span_f1(pred_spans, gold_spans)` computes entity-level precision, recall, and F1.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Trains a PyTorch `nn.Embedding + nn.LSTM(bidirectional=True) + nn.Linear` BIO tagger on synthetic NER sentences.
- Saves training loss & token accuracy curves to [assets/ner_training.png](assets/ner_training.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Token Accuracy Trap:** On a dataset where 90% of tokens are `O`, predict `O` for everything. *Predict:* Token accuracy = 90%, but what is entity **Span F1**? (`0.0`!)
2. **Unidirectional Left-Only LSTM:** Set `bidirectional=False` in `real_tool.py`. *Predict:* Why does tagging `"Apple"` before seeing `"Inc."` become harder?
3. **Invalid BIO Transition (`O -> I-PER`):** Feed `["O", "I-PER"]` into `decode_bio_spans`. *Predict:* Why do CRF/Viterbi transition constraints prevent illegal `O -> I-X` jumps?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Viterbi / HMM Decoding:** Find $\hat{y}_{1:T} = \arg\max_{y_{1:T}} \sum_{t=1}^T \left[\log P(x_t \mid y_t) + \log P(y_t \mid y_{t-1})\right]$ in $O(T |\mathcal{Y}|^2)$ time via dynamic programming.
- **Entity-Level Span F1:** A predicted span $(type, start, end)$ is correct **only** if both its boundaries AND type match gold:
  $$F_1 = \frac{2 \cdot P \cdot R}{P + R}$$
- **BiLSTM-CRF:** Adds a learned transition matrix $A_{y_{t-1}, y_t}$ on top of BiLSTM emissions to enforce valid BIO structure globally.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain what `B-`, `I-`, and `O` tags mean when highlighting people and places in a sentence.
2. **Interview version:** *"Why is token-level accuracy misleading for NER, and how do BIO tagging + Viterbi/CRF transition constraints solve boundary errors?"*

---

## 9. 🏆 Boss Fight: The BIO Entity Extractor

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
