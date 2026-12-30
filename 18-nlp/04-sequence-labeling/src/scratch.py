"""Track A: BIO span decoding, span-level F1, and Viterbi HMM tagger from scratch."""
from collections import Counter, defaultdict
import numpy as np


def decode_bio_spans(tokens: list[str], tags: list[str]) -> list[tuple[str, int, int, str]]:
    """Extract (entity_type, start_idx, end_idx_exclusive, surface_text) from BIO tags."""
    spans: list[tuple[str, int, int, str]] = []
    cur_type: str | None = None
    start = 0
    for i, tag in enumerate(tags):
        if tag.startswith("B-"):
            if cur_type is not None:
                spans.append((cur_type, start, i, " ".join(tokens[start:i])))
            cur_type = tag[2:]
            start = i
        elif tag.startswith("I-"):
            ent = tag[2:]
            if cur_type is None:
                cur_type = ent
                start = i
            elif cur_type != ent:
                spans.append((cur_type, start, i, " ".join(tokens[start:i])))
                cur_type = ent
                start = i
        else:
            if cur_type is not None:
                spans.append((cur_type, start, i, " ".join(tokens[start:i])))
                cur_type = None
    if cur_type is not None:
        spans.append((cur_type, start, len(tokens), " ".join(tokens[start:])))
    return spans


def span_f1(pred_spans: list[tuple[str, int, int, str]], gold_spans: list[tuple[str, int, int, str]]) -> float:
    """Compute exact-match entity-level F1 score."""
    p_set = set(pred_spans)
    g_set = set(gold_spans)
    if not p_set and not g_set:
        return 1.0
    if not p_set or not g_set:
        return 0.0
    tp = len(p_set & g_set)
    prec = tp / len(p_set)
    rec = tp / len(g_set)
    return 0.0 if (prec + rec) == 0.0 else 2.0 * prec * rec / (prec + rec)


def train_hmm_tagger(sentences: list[list[str]], tag_seqs: list[list[str]], alpha: float = 0.5):
    """Fit smoothed HMM initial, transition, and emission log-probabilities."""
    tags = sorted({t for seq in tag_seqs for t in seq})
    vocab = sorted({w for sent in sentences for w in sent})
    t2i = {t: i for i, t in enumerate(tags)}
    w2i = {w: i for i, w in enumerate(vocab)}
    n_t, n_w = len(tags), len(vocab)

    init_c = np.full(n_t, alpha)
    trans_c = np.full((n_t, n_t), alpha)
    emit_c = np.full((n_t, n_w + 1), alpha)  # +1 for <UNK>

    for sent, seq in zip(sentences, tag_seqs):
        init_c[t2i[seq[0]]] += 1.0
        for i, (w, t) in enumerate(zip(sent, seq)):
            ti = t2i[t]
            emit_c[ti, w2i.get(w, n_w)] += 1.0
            if i > 0:
                trans_c[t2i[seq[i - 1]], ti] += 1.0

    log_init = np.log(init_c / init_c.sum())
    log_trans = np.log(trans_c / trans_c.sum(axis=1, keepdims=True))
    log_emit = np.log(emit_c / emit_c.sum(axis=1, keepdims=True))
    return tags, t2i, w2i, log_init, log_trans, log_emit


def viterbi_decode(tokens: list[str], model) -> list[str]:
    """Find highest-probability tag sequence using Viterbi dynamic programming."""
    tags, _, w2i, log_init, log_trans, log_emit = model
    n_t = len(tags)
    unk_idx = log_emit.shape[1] - 1
    T = len(tokens)
    dp = np.zeros((T, n_t))
    back = np.zeros((T, n_t), dtype=int)

    w0 = w2i.get(tokens[0], unk_idx)
    dp[0] = log_init + log_emit[:, w0]
    for t in range(1, T):
        wt = w2i.get(tokens[t], unk_idx)
        scores = dp[t - 1][:, None] + log_trans
        back[t] = np.argmax(scores, axis=0)
        dp[t] = np.max(scores, axis=0) + log_emit[:, wt]

    best = int(np.argmax(dp[T - 1]))
    path = [best]
    for t in range(T - 1, 0, -1):
        best = int(back[t, best])
        path.append(best)
    path.reverse()
    return [tags[i] for i in path]
