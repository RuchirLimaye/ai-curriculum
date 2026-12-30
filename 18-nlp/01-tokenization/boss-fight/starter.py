"""Boss Fight starter: Subword Tokenizer."""


def build_and_encode(corpus: list[str], query: str, num_merges: int = 60) -> tuple[list[str], str]:
    """Return (tokens, decoded_text) for `query` using BPE trained on `corpus`."""
    raise NotImplementedError("Implement BPE training + encoding + decoding here!")
