def ctc_greedy_decode(tokens: list[str], blank: str = "<blk>") -> list[str]:
    collapsed = []
    prev = None
    for tok in tokens:
        if tok != prev:
            collapsed.append(tok)
        prev = tok
    return [t for t in collapsed if t != blank]
