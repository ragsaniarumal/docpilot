from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

from .agent import DocPilotAgent
from .metrics import anls_single
from .ocr import build_document


def parse_answers(value):
    if isinstance(value, list):
        return [str(x) for x in value]
    text = str(value)
    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return [str(x) for x in parsed]
    except Exception:
        pass
    return [text]


def evaluate_manifest(
    manifest_path,
    output_path=None,
    psm=6,
    min_confidence=20,
    top_k=5,
):
    df = pd.read_csv(manifest_path)
    required = {"document_id", "image_path", "question", "answers"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"manifest missing columns: {sorted(missing)}")

    document_cache = {}
    rows = []

    for row in df.itertuples(index=False):
        doc_id = str(row.document_id)
        image_path = str(row.image_path)

        if doc_id not in document_cache:
            document_cache[doc_id] = build_document(
                [image_path],
                document_id=doc_id,
                psm=psm,
                min_confidence=min_confidence,
            )

        agent = DocPilotAgent(
            document_cache[doc_id],
            top_k=top_k,
        )
        result = agent.answer(str(row.question))
        gold = parse_answers(row.answers)

        rows.append(
            {
                "document_id": doc_id,
                "question": str(row.question),
                "gold_answers": json.dumps(gold),
                "prediction": result.answer,
                "intent": result.intent,
                "expected_intent": getattr(row, "expected_intent", ""),
                "abstained": result.abstained,
                "confidence": result.confidence,
                "anls": anls_single(result.answer, gold),
                "exact_match": float(
                    result.answer.strip().lower()
                    in {x.strip().lower() for x in gold}
                ),
                "evidence": json.dumps(result.evidence),
                "trace": json.dumps(
                    [
                        {
                            "tool": x.tool,
                            "input": x.input,
                            "output": x.output,
                        }
                        for x in result.trace
                    ],
                    default=str,
                ),
            }
        )

    out = pd.DataFrame(rows)
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        out.to_csv(output_path, index=False)
    return out


def summarize(results):
    summary = {
        "questions": int(len(results)),
        "exact_match": float(results["exact_match"].mean()) if len(results) else 0.0,
        "anls": float(results["anls"].mean()) if len(results) else 0.0,
        "abstention_rate": float(results["abstained"].mean()) if len(results) else 0.0,
    }
    if "expected_intent" in results.columns and (results["expected_intent"].astype(str) != "").any():
        mask = results["expected_intent"].astype(str) != ""
        summary["tool_route_accuracy"] = float(
            (results.loc[mask, "intent"] == results.loc[mask, "expected_intent"]).mean()
        )
    return summary
