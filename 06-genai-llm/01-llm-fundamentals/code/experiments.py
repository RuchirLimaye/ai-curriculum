from .fundamentals import perplexity
from .implementation import learn_bpe_merges, top_p_filter
if __name__ == "__main__":
    print({"ppl": round(perplexity([0.5, 0.25]), 4), "merges": learn_bpe_merges(["low", "lower", "lowest"], 2), "top_p": top_p_filter([0.7, 0.2, 0.1], 0.85)})
