"""Create sample documents (Markdown, HTML, TXT with PII, a 3-page PDF with running header/footer, a duplicate).

python make_samples.py sample_docs        (needs fpdf2 for the PDF)
"""
from __future__ import annotations

import sys
from pathlib import Path

POLICY_MD = """# Refund Policy

This policy explains when customers can get their money back.

## Eligibility

Customers can request a refund within 30 days of purchase. The product must be unused and in its
original packaging. Proof of purchase is required for every refund request.

## Exceptions

Digital downloads, gift cards and personalised items are not refundable once delivered.
Sale items can be exchanged but not refunded.

## How to request

Email support with your order number. Refunds are paid to the original payment method within
5 to 7 business days after the returned item is inspected.
"""

SHIPPING_HTML = """<!doctype html>
<html><head><title>Shipping Information</title><style>body{font:14px}</style></head>
<body>
<nav><a href="/">Home</a> | <a href="/shop">Shop</a></nav>
<main>
<h1>Shipping Information</h1>
<p>We ship to over 40 countries. Orders placed before 2 pm are dispatched the same business day.</p>
<h2>Delivery times</h2>
<table>
<tr><th>Region</th><th>Standard</th><th>Express</th></tr>
<tr><td>Domestic</td><td>3-5 days</td><td>1-2 days</td></tr>
<tr><td>International</td><td>7-14 days</td><td>3-5 days</td></tr>
</table>
<h2>Tracking</h2>
<ul><li>A tracking number is emailed when the parcel leaves the warehouse.</li>
<li>Tracking updates can take 24 hours to appear.</li></ul>
</main>
<footer>Copyright 2025 Example Shop. All rights reserved.</footer>
<script>trackVisitor();</script>
</body></html>
"""

SUPPORT_TXT = """Support escalation notes

Customer Asha Rao (asha.rao@example.com, +91 98765 43210) reported a damaged laptop.
Payment card 4111 1111 1111 1111 was charged twice; refund approved by the billing team.
Order ORD-2025-1234567 shipped from warehouse 10.0.12.7 on Monday.
Agents must never paste full card numbers into tickets.
"""

PDF_PAGES = [
    ("Warranty Terms", [
        ("Coverage", "All electronics include a one-year limited warranty covering manufacturing defects. "
                     "The warranty starts on the delivery date shown on the invoice."),
        ("Not covered", "Accidental damage, water damage and normal wear are not covered by the limited "
                        "warranty. Unauthorised repairs void the warranty."),
    ]),
    (None, [
        ("Claims", "To make a warranty claim, contact support with the serial number and a description of the "
                   "fault. A replacement or repair is offered within 15 business days."),
    ]),
    (None, [
        ("Extended warranty", "An extended warranty of two additional years can be purchased within 60 days "
                              "of delivery. It includes one accidental damage repair per year."),
    ]),
]


def make_pdf(path: Path) -> None:
    from fpdf import FPDF

    class Doc(FPDF):
        def header(self) -> None:
            self.set_font("Helvetica", "I", 8)
            self.cell(0, 8, "Example Shop - Internal Use Only", align="C")
            self.ln(10)

        def footer(self) -> None:
            self.set_y(-15)
            self.set_font("Helvetica", "I", 8)
            self.cell(0, 10, f"Page {self.page_no()} of 3", align="C")

    pdf = Doc()
    pdf.set_title("Warranty Terms")
    for title, sections in PDF_PAGES:
        pdf.add_page()
        if title:
            pdf.set_font("Helvetica", "B", 16)
            pdf.cell(0, 10, title)
            pdf.ln(12)
        for heading, body in sections:
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(0, 8, heading)
            pdf.ln(9)
            pdf.set_font("Helvetica", "", 11)
            pdf.multi_cell(0, 6, body)
            pdf.ln(4)
    pdf.output(str(path))


def make_samples(out: str | Path) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "refund_policy.md").write_text(POLICY_MD, encoding="utf-8")
    (out / "shipping.html").write_text(SHIPPING_HTML, encoding="utf-8")
    (out / "support_notes.txt").write_text(SUPPORT_TXT, encoding="utf-8")
    (out / "refund_policy_copy.md").write_text(POLICY_MD.replace("  ", " "), encoding="utf-8")   # duplicate
    (out / "fake.pdf").write_text("this is not really a pdf", encoding="utf-8")                 # extension lies
    make_pdf(out / "warranty.pdf")
    return out


if __name__ == "__main__":
    print("samples written to", make_samples(sys.argv[1] if len(sys.argv) > 1 else "sample_docs"))
