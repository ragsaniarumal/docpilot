#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def main():
    p = argparse.ArgumentParser(
        description=(
            "Normalize an external document-QA CSV into DocPilot's manifest format. "
            "Use this after downloading DocVQA under its official terms."
        )
    )
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--document-id-column", required=True)
    p.add_argument("--image-column", required=True)
    p.add_argument("--question-column", required=True)
    p.add_argument("--answer-column", required=True)
    p.add_argument("--images-dir")
    args = p.parse_args()

    df = pd.read_csv(args.input)
    needed = [
        args.document_id_column,
        args.image_column,
        args.question_column,
        args.answer_column,
    ]
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise SystemExit(f"Missing source columns: {missing}")

    images_dir = Path(args.images_dir) if args.images_dir else None

    rows = []
    for row in df.itertuples(index=False):
        values = row._asdict()
        image_value = str(values[args.image_column])
        image_path = str(images_dir / image_value) if images_dir else image_value
        answer = values[args.answer_column]

        try:
            parsed = json.loads(str(answer))
            answers = parsed if isinstance(parsed, list) else [str(answer)]
        except Exception:
            answers = [str(answer)]

        rows.append(
            {
                "document_id": str(values[args.document_id_column]),
                "image_path": image_path,
                "question": str(values[args.question_column]),
                "answers": json.dumps(answers),
            }
        )

    out = pd.DataFrame(rows)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(args.output, index=False)
    print(f"questions={len(out)}")
    print(args.output)


if __name__ == "__main__":
    main()
