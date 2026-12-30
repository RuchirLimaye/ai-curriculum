def position_debiased_verdict(forward_winner: str, swapped_winner: str) -> str:
    # forward compares (A, B) -> 'A'|'B'|'tie'; swapped compares (B, A) -> 'A' means B won, 'B' means A won
    if forward_winner == "A" and swapped_winner == "B":
        return "A"
    if forward_winner == "B" and swapped_winner == "A":
        return "B"
    return "tie"

def faithfulness_rate(supported_claims: int, total_claims: int) -> float:
    if total_claims < 0 or supported_claims < 0 or supported_claims > total_claims:
        raise ValueError("Invalid claim counts")
    return 1.0 if total_claims == 0 else supported_claims / total_claims

def hallucination_rate(supported_claims: int, total_claims: int) -> float:
    return 1.0 - faithfulness_rate(supported_claims, total_claims)
