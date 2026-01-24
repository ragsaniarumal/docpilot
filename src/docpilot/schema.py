from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class OCRLine:
    text: str
    page: int
    line_id: str
    bbox: tuple[int, int, int, int]
    confidence: float


@dataclass
class OCRDocument:
    document_id: str
    image_paths: list[str]
    lines: list[OCRLine]


@dataclass
class ToolStep:
    tool: str
    input: dict[str, Any]
    output: Any


@dataclass
class AgentAnswer:
    answer: str
    intent: str
    confidence: float
    evidence: list[str] = field(default_factory=list)
    trace: list[ToolStep] = field(default_factory=list)
    abstained: bool = False
