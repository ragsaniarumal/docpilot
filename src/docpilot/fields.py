from __future__ import annotations

from dataclasses import dataclass
import re
from difflib import SequenceMatcher

from .schema import OCRDocument


@dataclass
class Field:
    label: str
    value: str
    line_id: str
    raw_text: str


LABEL_VALUE_PATTERNS = [
    re.compile(r"^\s*([^:]{2,50})\s*:\s*(.+?)\s*$"),
    re.compile(r"^\s*([A-Za-z][A-Za-z /#_-]{2,35})\s{2,}(.+?)\s*$"),
]


def normalize_label(text: str):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def extract_fields(document: OCRDocument):
    fields = []
    for line in document.lines:
        for pattern in LABEL_VALUE_PATTERNS:
            m = pattern.match(line.text)
            if m:
                label = m.group(1).strip()
                value = m.group(2).strip()
                if label and value:
                    fields.append(
                        Field(
                            label=label,
                            value=value,
                            line_id=line.line_id,
                            raw_text=line.text,
                        )
                    )
                break
    return fields


def label_match_score(question: str, label: str):
    q = normalize_label(question)
    l = normalize_label(label)
    q_tokens = set(q.split())
    l_tokens = set(l.split())
    overlap = len(q_tokens & l_tokens) / max(len(l_tokens), 1)
    sequence = SequenceMatcher(None, q, l).ratio()
    contained = 1.0 if l and l in q else 0.0
    return 0.55 * overlap + 0.30 * contained + 0.15 * sequence


def best_field(question: str, fields: list[Field]):
    if not fields:
        return None, 0.0
    scored = sorted(
        ((label_match_score(question, f.label), f) for f in fields),
        key=lambda x: x[0],
        reverse=True,
    )
    return scored[0][1], float(scored[0][0])


def matching_fields(question: str, fields: list[Field], minimum=0.28):
    scored = [
        (label_match_score(question, f.label), f)
        for f in fields
    ]
    scored = [x for x in scored if x[0] >= minimum]
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored
