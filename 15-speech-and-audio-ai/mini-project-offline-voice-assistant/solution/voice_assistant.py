"""Reference solution (attempt implementation/ first!)."""
import math

def process_turn(chunks: list[list[float]], asr_tokens: list[str], vad_thresh: float = 0.02) -> dict:
    active = [c for c in chunks if c and math.sqrt(sum(s*s for s in c)/len(c)) >= vad_thresh]
    collapsed, prev = [], None
    for tok in asr_tokens:
        if tok != prev:
            collapsed.append(tok)
        prev = tok
    text = "".join(t for t in collapsed if t != "<blk>")
    return {"active_chunks": len(active), "transcript": text}
