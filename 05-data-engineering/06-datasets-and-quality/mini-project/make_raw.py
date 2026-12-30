import json
from pathlib import Path

from dsquality import Example, exact_dedup, assign_group_splits, quality_report

rows = [
    {"id": "1", "text": "The policy states that leave is granted.", "label": "leave", "group": "doc-1"},
    {"id": "2", "text": "The policy states that leave is granted!", "label": "leave", "group": "doc-1"},
    {"id": "3", "text": "Refunds are available in 30 days.", "label": "refund", "group": "doc-2", "synthetic": True},
]

with open(Path(__file__).parent / "raw.jsonl", "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
    f.write('{bad json\n')
    f.write(json.dumps({"id": "4", "text": "", "label": "leave", "group": "doc-3"}) + "\n")
    f.write(json.dumps({"id": "5", "text": "Great service.", "label": "positive", "group": "doc-4"}) + "\n")
