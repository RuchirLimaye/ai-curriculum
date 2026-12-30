from __future__ import annotations

import unittest

from docai_lab import (
    ColPaliPageIndex,
    PageImage,
    character_error_rate,
    field_f1,
    route_page,
    validate_invoice,
    word_error_rate,
)


class TestDocAILab(unittest.TestCase):
    def test_cer_and_wer(self) -> None:
        self.assertAlmostEqual(character_error_rate("INV-1O42", "INV-1042"), 1 / 8)
        self.assertAlmostEqual(word_error_rate("hello world", "hello brave world"), 1 / 3)

    def test_field_f1_exact_and_partial(self) -> None:
        gold = {"invoice_no": "INV-1", "total": "50.00"}
        self.assertEqual(field_f1({"invoice_no": "INV-1", "total": "50.00"}, gold), 1.0)
        self.assertAlmostEqual(field_f1({"invoice_no": "INV-1", "total": "99.00"}, gold), 0.5)

    def test_invoice_validation_routes_mismatch_to_human_review(self) -> None:
        ok, _ = validate_invoice({"subtotal": 100.0, "tax": 8.25, "total": 108.25})
        self.assertTrue(ok)
        bad, msg = validate_invoice({"subtotal": 100.0, "tax": 8.25, "total": 199.0})
        self.assertFalse(bad)
        self.assertIn("human_review", msg)

    def test_route_page_handles_garbled_text_layer(self) -> None:
        self.assertEqual(
            route_page(text_sample="Clean digital text paragraph for indexing.", has_charts_or_handwriting=False),
            "text",
        )
        self.assertEqual(
            route_page(text_sample="### 9981234567890 ??? !!!", has_charts_or_handwriting=False),
            "ocr_layout",
        )
        self.assertEqual(
            route_page(text_sample="Clean text", has_charts_or_handwriting=True),
            "vlm",
        )

    def test_colpali_maxsim_ranks_matching_page_first(self) -> None:
        idx = ColPaliPageIndex()
        idx.add_page(PageImage("doc.pdf", 1, ((0.1, 0.9),)))
        idx.add_page(PageImage("doc.pdf", 2, ((0.9, 0.1),)))
        hits = idx.search(((1.0, 0.0),), top_k=2)
        self.assertEqual(hits[0][1], 2)


if __name__ == "__main__":
    unittest.main()
