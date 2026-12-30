"""Dataset quality pipeline: raw JSONL -> validate -> exact dedup -> group split -> CSV + report + manifest."""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from dsquality import Example, assign_group_splits, exact_dedup, quality_report, validate_jsonl, validate_split_isolation


def run_pipeline(raw_path: str | Path, out_dir: str | Path, eval_csv: str | Path | None = None) -> dict:
    raw_path, out_dir = Path(raw_path), Path(out_dir)
    report = validate_jsonl(raw_path, Example)
    errors_path = out_dir / "rejects.jsonl"
    out_dir.mkdir(parents=True, exist_ok=True)
    errors_path.write_text("\n".join(json.dumps(e) for e in report.errors) + ("\n" if report.errors else ""), encoding="utf-8")

    rows, dupes = exact_dedup(report.valid)
    rows = assign_group_splits(rows, salt="ds-v1")
    leaks = validate_split_isolation(rows)
    if leaks:
        raise ValueError(f"group leakage: {leaks[:3]}")

    # Verify a supplied evaluation file does not contain normalised text from the training set.
    eval_leaks = []
    if eval_csv and Path(eval_csv).exists():
        with open(eval_csv, newline="", encoding="utf-8") as f:
            ev = list(csv.DictReader(f))
        train_text = {r["text"] for r in rows if r["split"] == "train"}
        eval_leaks = [r["id"] for r in ev if r["question"] in train_text]

    # Write into staging; swap the entire output directory only after all files are complete.
    out_dir.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".{out_dir.name}.staging-", dir=out_dir.parent))
    try:
        for split in ("train", "validation", "test"):
            data = [r for r in rows if r["split"] == split]
            with open(staging / f"{split}.jsonl", "w", encoding="utf-8") as f:
                for r in data:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")

        (staging / "rejects.jsonl").write_text(errors_path.read_text(encoding="utf-8"), encoding="utf-8")
        card = {
            "dataset": out_dir.name, "version": "v1", "source_file": str(raw_path),
            "source_sha256": hashlib.sha256(raw_path.read_bytes()).hexdigest(),
            "rows_raw": len(report.valid) + len(report.errors), "rows_valid": len(report.valid),
            "rows_after_exact_dedup": len(rows), "exact_duplicate_pairs": len(dupes),
            "label_counts": dict(Counter(r["label"] for r in rows)),
            "split_counts": dict(Counter(r["split"] for r in rows)),
            "group_count": len({r["group"] for r in rows}), "reject_counts": {"total": len(report.errors)},
            "eval_overlap_ids": eval_leaks,
        }
        (staging / "manifest.json").write_text(json.dumps(card, indent=2), encoding="utf-8")
        (staging / "quality.json").write_text(json.dumps(quality_report(rows), indent=2), encoding="utf-8")
        if eval_leaks:
            (staging / "eval_overlap.txt").write_text("\n".join(eval_leaks) + "\n", encoding="utf-8")
        if out_dir.exists():
            backup = out_dir.with_name(f".{out_dir.name}.old")
            if backup.exists():
                shutil.rmtree(backup)
            out_dir.rename(backup)
            staging.rename(out_dir)
            shutil.rmtree(backup)
        else:
            staging.rename(out_dir)
        return card
    except BaseException:
        if staging.exists():
            shutil.rmtree(staging)
        raise


def main(argv: list[str] | None = None) -> int:
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--raw", default="raw.jsonl")
    p.add_argument("--out", default="processed")
    p.add_argument("--eval", default="eval_v1.csv")
    a = p.parse_args(argv)
    card = run_pipeline(a.raw, a.out, a.eval)
    print(json.dumps(card, indent=2))
    return 1 if card["eval_overlap_ids"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
