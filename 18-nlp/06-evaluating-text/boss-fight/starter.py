"""Boss Fight starter: Text Evaluation Suite."""


def evaluate_generation(candidate: str, reference: str, token_probs: list[float]) -> dict[str, float]:
    """Return {'bleu1': ..., 'rouge1_f1': ..., 'perplexity': ...}."""
    raise NotImplementedError("Implement BLEU-1, ROUGE-1 F1, and Perplexity here!")
