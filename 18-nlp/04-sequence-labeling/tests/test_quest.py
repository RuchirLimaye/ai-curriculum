"""Quest 04 tests: BIO decoding, span F1, Viterbi HMM, and PyTorch BiLSTM."""
import sys
from pathlib import Path
import unittest

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import decode_bio_spans, span_f1, train_hmm_tagger, viterbi_decode
from src.real_tool import NER_DATA, train_bilstm_tagger


class TestSequenceLabelingQuest(unittest.TestCase):
    def test_bio_span_decoding_and_f1(self):
        tokens = ["Ada", "Lovelace", "worked", "in", "New", "York"]
        tags = ["B-PER", "I-PER", "O", "O", "B-LOC", "I-LOC"]
        spans = decode_bio_spans(tokens, tags)
        self.assertEqual(spans, [("PER", 0, 2, "Ada Lovelace"), ("LOC", 4, 6, "New York")])
        self.assertAlmostEqual(span_f1(spans, spans), 1.0)
        self.assertAlmostEqual(span_f1([], spans), 0.0)

    def test_viterbi_hmm_tagger_accuracy(self):
        sents = [s for s, _ in NER_DATA]
        tseqs = [t for _, t in NER_DATA]
        model = train_hmm_tagger(sents, tseqs)
        pred = viterbi_decode(sents[0], model)
        self.assertEqual(pred, tseqs[0])

    def test_bilstm_learns_ner_tags(self):
        _, losses, accs = train_bilstm_tagger(epochs=30)
        self.assertLess(losses[-1], losses[0])
        self.assertGreaterEqual(accs[-1], 0.90)


if __name__ == "__main__":
    unittest.main()
