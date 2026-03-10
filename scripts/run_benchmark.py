#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
from pathlib import Path

from docpilot.evaluation import evaluate_manifest, summarize


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--manifest", required=True)
    p.add_argument("--output-dir", required=True)
    p.add_argument("--psm", type=int, default=6)
    p.add_argument("--min-confidence", type=float, default=20)
    p.add_argument("--top-k", type=int, default=5)
    args = p.parse_args()

    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    results = evaluate_manifest(
        args.manifest,
        output_path=out / "predictions.csv",
        psm=args.psm,
        min_confidence=args.min_confidence,
        top_k=args.top_k,
    )
    summary = summarize(results)
    (out / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )

    print(json.dumps(summary, indent=2))
    print(f"outputs -> {out}")


if __name__ == "__main__":
    main()
