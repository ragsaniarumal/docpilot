from __future__ import annotations

import re

from .fields import best_field, extract_fields, matching_fields, normalize_label
from .retrieval import LineRetriever
from .router import route_question
from .schema import AgentAnswer, ToolStep
from .tools import format_number, parse_number, safe_calculate


class DocPilotAgent:
    def __init__(self, document, top_k: int = 5, abstain_threshold: float = 0.10):
        self.document = document
        self.fields = extract_fields(document)
        self.retriever = LineRetriever(document)
        self.top_k = int(top_k)
        self.abstain_threshold = float(abstain_threshold)

    def _abstain(self, intent, trace, evidence=None, confidence=0.0):
        return AgentAnswer(
            answer="<ABSTAIN>",
            intent=intent,
            confidence=float(confidence),
            evidence=list(evidence or []),
            trace=trace,
            abstained=True,
        )

    def _numeric_matches(self, question):
        matches = []
        for score, field in matching_fields(question, self.fields, minimum=0.22):
            number = parse_number(field.value)
            if number is None:
                continue
            label = normalize_label(field.label)
            q = normalize_label(question)
            match = re.search(
                r"(?<![a-z0-9])" + re.escape(label) + r"(?![a-z0-9])",
                q,
            )
            position = match.start() if match else 10_000
            matches.append((position, -score, score, field, number))
        matches.sort()
        return matches

    def answer(self, question: str):
        intent = route_question(question)
        trace = [
            ToolStep(
                tool="route_question",
                input={"question": question},
                output={"intent": intent},
            )
        ]

        if intent == "lookup":
            field, score = best_field(question, self.fields)
            trace.append(
                ToolStep(
                    tool="field_lookup",
                    input={"question": question},
                    output=(
                        None
                        if field is None
                        else {
                            "label": field.label,
                            "value": field.value,
                            "line_id": field.line_id,
                            "score": score,
                        }
                    ),
                )
            )

            if field is not None and score >= self.abstain_threshold:
                return AgentAnswer(
                    answer=field.value,
                    intent=intent,
                    confidence=min(1.0, score),
                    evidence=[field.line_id],
                    trace=trace,
                )

            retrieved = self.retriever.search(question, self.top_k)
            trace.append(
                ToolStep(
                    tool="search_text",
                    input={"query": question, "k": self.top_k},
                    output=retrieved,
                )
            )
            return self._abstain(
                intent,
                trace,
                evidence=[x["line_id"] for x in retrieved[:2]],
                confidence=score,
            )

        if intent == "existence":
            field, score = best_field(question, self.fields)
            trace.append(
                ToolStep(
                    tool="field_exists",
                    input={"question": question},
                    output={
                        "matched_label": field.label if field else None,
                        "score": score,
                    },
                )
            )
            if field is not None and score >= 0.25:
                return AgentAnswer(
                    answer="yes",
                    intent=intent,
                    confidence=min(1.0, score),
                    evidence=[field.line_id],
                    trace=trace,
                )
            return AgentAnswer(
                answer="no",
                intent=intent,
                confidence=max(0.5, 1.0 - score),
                evidence=[],
                trace=trace,
            )

        if intent == "count":
            q = question.lower()
            if "item" in q or "product" in q:
                item_lines = [
                    line for line in self.document.lines
                    if re.match(r"^\s*(item|product)\s*#?\d+\b", line.text, flags=re.I)
                ]
                trace.append(
                    ToolStep(
                        tool="count_lines",
                        input={"pattern": r"^(item|product)\s*#?\d+"},
                        output={
                            "count": len(item_lines),
                            "line_ids": [x.line_id for x in item_lines],
                        },
                    )
                )
                if item_lines:
                    return AgentAnswer(
                        answer=str(len(item_lines)),
                        intent=intent,
                        confidence=0.95,
                        evidence=[x.line_id for x in item_lines],
                        trace=trace,
                    )
            return self._abstain(intent, trace)

        numeric = self._numeric_matches(question)
        trace.append(
            ToolStep(
                tool="numeric_field_lookup",
                input={"question": question},
                output=[
                    {
                        "label": field.label,
                        "value": field.value,
                        "number": number,
                        "score": score,
                        "line_id": field.line_id,
                    }
                    for _, _, score, field, number in numeric[:4]
                ],
            )
        )

        if len(numeric) < 2:
            return self._abstain(intent, trace)

        first = numeric[0]
        second = numeric[1]
        _, _, score_a, field_a, value_a = first
        _, _, score_b, field_b, value_b = second
        evidence = [field_a.line_id, field_b.line_id]

        if intent == "addition":
            expression = f"{value_a}+{value_b}"
        elif intent == "difference":
            q = question.lower()
            # Question order is preserved by _numeric_matches. For "A than B",
            # compute A-B. Use absolute difference for generic "difference between".
            if "difference between" in q:
                expression = f"abs({value_a}-{value_b})"
                result = abs(value_a - value_b)
                trace.append(
                    ToolStep(
                        tool="calculator",
                        input={"operation": "absolute_difference", "values": [value_a, value_b]},
                        output=result,
                    )
                )
                return AgentAnswer(
                    answer=format_number(result),
                    intent=intent,
                    confidence=min(score_a, score_b),
                    evidence=evidence,
                    trace=trace,
                )
            expression = f"{value_a}-{value_b}"
        elif intent == "percentage":
            # "what percentage of TOTAL is SHIPPING?" => SHIPPING / TOTAL * 100.
            denominator = value_a
            numerator = value_b
            if denominator == 0:
                return self._abstain(intent, trace, evidence=evidence)
            expression = f"{numerator}/{denominator}*100"
        else:
            return self._abstain(intent, trace)

        result = safe_calculate(expression)
        trace.append(
            ToolStep(
                tool="calculator",
                input={"expression": expression},
                output=result,
            )
        )
        suffix = "%" if intent == "percentage" else ""
        return AgentAnswer(
            answer=f"{format_number(result)}{suffix}",
            intent=intent,
            confidence=min(score_a, score_b),
            evidence=evidence,
            trace=trace,
        )
