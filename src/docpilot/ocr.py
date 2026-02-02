from __future__ import annotations

from pathlib import Path
from collections import defaultdict
import numpy as np
import pandas as pd
import pytesseract
from PIL import Image

from .schema import OCRDocument, OCRLine


def _group_ocr_rows(df: pd.DataFrame, page: int, min_confidence: float):
    groups = defaultdict(list)
    for _, row in df.iterrows():
        text = str(row.get("text", "")).strip()
        try:
            conf = float(row.get("conf", -1))
        except Exception:
            conf = -1
        if not text or conf < min_confidence:
            continue

        key = (
            int(row.get("block_num", 0)),
            int(row.get("par_num", 0)),
            int(row.get("line_num", 0)),
        )
        groups[key].append(row)

    lines = []
    for idx, (_, rows) in enumerate(sorted(groups.items()), start=1):
        rows = sorted(rows, key=lambda r: int(r.get("left", 0)))
        text = " ".join(str(r["text"]).strip() for r in rows if str(r["text"]).strip())
        left = min(int(r["left"]) for r in rows)
        top = min(int(r["top"]) for r in rows)
        right = max(int(r["left"]) + int(r["width"]) for r in rows)
        bottom = max(int(r["top"]) + int(r["height"]) for r in rows)
        confs = [float(r["conf"]) for r in rows if float(r["conf"]) >= 0]
        confidence = float(np.mean(confs)) if confs else 0.0
        lines.append(
            OCRLine(
                text=text,
                page=page,
                line_id=f"P{page}:L{idx}",
                bbox=(left, top, right - left, bottom - top),
                confidence=confidence,
            )
        )
    return lines


def ocr_image(path: str | Path, page: int = 1, psm: int = 6, min_confidence: float = 20):
    image = Image.open(path).convert("RGB")
    config = f"--psm {int(psm)}"
    df = pytesseract.image_to_data(
        image,
        config=config,
        output_type=pytesseract.Output.DATAFRAME,
    )
    return _group_ocr_rows(df, page=page, min_confidence=min_confidence)


def build_document(
    image_paths,
    document_id: str = "document",
    psm: int = 6,
    min_confidence: float = 20,
):
    paths = [str(Path(p)) for p in image_paths]
    lines = []
    for i, path in enumerate(paths, start=1):
        lines.extend(
            ocr_image(
                path,
                page=i,
                psm=psm,
                min_confidence=min_confidence,
            )
        )
    return OCRDocument(
        document_id=document_id,
        image_paths=paths,
        lines=lines,
    )
