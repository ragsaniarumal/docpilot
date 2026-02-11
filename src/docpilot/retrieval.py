from __future__ import annotations

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .schema import OCRDocument


class LineRetriever:
    def __init__(self, document: OCRDocument):
        self.lines = list(document.lines)
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            stop_words="english",
            sublinear_tf=True,
        )
        docs = [line.text for line in self.lines]
        self.matrix = self.vectorizer.fit_transform(docs) if docs else None

    def search(self, query: str, k: int = 5):
        if not self.lines:
            return []
        q = self.vectorizer.transform([query])
        scores = (self.matrix @ q.T).toarray().ravel()
        order = np.argsort(-scores, kind="stable")[: min(k, len(scores))]
        return [
            {
                "line_id": self.lines[int(i)].line_id,
                "text": self.lines[int(i)].text,
                "score": float(scores[int(i)]),
                "bbox": self.lines[int(i)].bbox,
                "page": self.lines[int(i)].page,
            }
            for i in order
        ]
