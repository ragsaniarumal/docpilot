from __future__ import annotations

import re


def route_question(question: str):
    q = question.lower().strip()

    if any(x in q for x in ("what percentage", "what percent", "percentage of", "percent of")):
        return "percentage"

    if any(x in q for x in (
        "difference between",
        "how much larger",
        "how much greater",
        "how much more",
        "subtract",
    )):
        return "difference"

    if any(x in q for x in (
        "plus",
        "added to",
        "combined",
        "sum of",
        "add ",
        "total of ",
    )):
        return "addition"

    if q.startswith("how many") or "number of items" in q or "count of" in q:
        return "count"

    if any(x in q for x in ("is there", "does the document", "does this document")):
        return "existence"

    return "lookup"
