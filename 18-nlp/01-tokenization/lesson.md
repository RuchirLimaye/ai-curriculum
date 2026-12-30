# Quest 01: Chopping Words (Tokenization & BPE)

> **Chapter:** Natural Language Processing · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `01-foundations`  
> **Sources:** Own notes (`Learnings/03_NLP` §1.1–1.2, §13).

---

## 1. 🎯 The Hook: Why Can't Models Just Read Characters or Words?

Imagine training a dictionary on English text:
- **Word-level:** `"I love cats"` → `["I", "love", "cats"]`. Then at test time you see `"unbelievably"` or `"dogs"`—if it wasn't in your training dictionary, you're stuck with `<UNK>` (Out-of-Vocabulary)!
- **Character-level:** `["u","n","b","e","l","i","e","v","a","b","l","y"]`. Zero `<UNK>`! But every sentence becomes 5× longer, and attention/RNNs choke on long sequences.

**Byte Pair Encoding (BPE)** is the Goldilocks trick used by GPT, LLaMA, and Claude: keep common words whole, and chop rare words into meaningful subword Lego pieces like `["un", "believ", "ably"]`.

---

## 2. 🧸 Toy World: The Frequent-Pair Merger

```mermaid
flowchart LR
    C["Characters: l o w _ , l o w e r _"] --> P["Count pairs: (l,o)=2, (o,w)=2"]
    P --> M["Merge top pair: lo, then low"]
    M --> V["Compact Subword Vocabulary"]
```

- Start with individual characters (plus an end-of-word marker `</w>`).
- Repeatedly find the **most frequent adjacent pair** and merge it into a single new token.
- Frequent words (`"low"`) become 1 token; rare words (`"lowest"`) split into `["low", "est</w>"]`.

---

## 3. ✋ Unplugged: 2 BPE Merges by Hand

Corpus with counts: `{"low</w>": 5, "lowest</w>": 2, "newer</w>": 6}`
Split into characters:
- `l o w </w>` (×5)
- `l o w e s t </w>` (×2)
- `n e w e r </w>` (×6)

1. Count pairs: `(e, r)` = 6, `(r, </w>)` = 6, `(l, o)` = 7, `(o, w)` = 7.
2. **Merge 1:** `(l, o) -> lo`. Now `lo w </w>` (×5), `lo w e s t </w>` (×2).
3. **Merge 2:** `(lo, w) -> low`. Now `low </w>` (×5), `low e s t </w>` (×2).
Notice `"low"` is now a single token and `"lowest"` reuses `"low"`!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `get_pair_counts(vocab)` counts adjacent symbol pairs weighted by word frequency.
- `train_bpe(corpus, num_merges)` learns the ordered merge rules.
- `encode_word(word, merges)` and `encode_text(text, merges)` apply learned merges greedily to tokenize unseen text.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Compares word-level, character-level, and BPE tokenization on a multi-paragraph technical corpus.
- Plots vocabulary size vs. average tokens per word across 0 to 120 BPE merges and saves to [assets/bpe_compression.png](assets/bpe_compression.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Zero Merges (`num_merges=0`):** Run `train_bpe(corpus, 0)`. *Predict:* What does BPE degenerate into? (Pure character tokenization!)
2. **No End-of-Word Marker:** Drop `</w>` from `train_bpe`. *Predict:* Why would `"the"` and `"there"` collide ambiguously when detokenizing?
3. **Domain Shift:** Train BPE on English prose and encode Python code (`def __init__(self):`). *Predict:* Why does fertility (tokens per word) spike on code?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Compression Objective:** BPE greedily minimizes total corpus length $L(\mathcal{V}) = \sum_{w \in \mathcal{D}} f(w) \cdot |\text{tok}_{\mathcal{V}}(w)|$ subject to $|\mathcal{V}| \le V_{\max}$.
- **Fertility:** $\text{Fertility} = \frac{\text{Total Tokens}}{\text{Total Words}}$. Lower fertility means shorter context windows and cheaper $O(T^2)$ self-attention.
- **Byte-level BPE (BBPE):** GPT-2/4 start from the 256 raw UTF-8 bytes instead of Unicode characters, guaranteeing **zero OOV** on any language or emoji.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why GPT chops rare words into pieces instead of memorizing every word in the dictionary.
2. **Interview version:** *"How does BPE balance vocabulary size and sequence length, and why does byte-level BPE eliminate `<UNK>` tokens completely?"*

---

## 9. 🏆 Boss Fight: The Subword Tokenizer

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
