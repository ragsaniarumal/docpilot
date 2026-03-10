from __future__ import annotations


def levenshtein(a: str, b: str):
    a = str(a)
    b = str(b)
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(
                min(
                    current[j - 1] + 1,
                    previous[j] + 1,
                    previous[j - 1] + (ca != cb),
                )
            )
        previous = current
    return previous[-1]


def normalized_similarity(prediction: str, answer: str):
    p = str(prediction).strip().lower()
    a = str(answer).strip().lower()
    if not p and not a:
        return 1.0
    denom = max(len(p), len(a), 1)
    return 1.0 - levenshtein(p, a) / denom


def anls_single(prediction: str, answers, threshold: float = 0.5):
    if isinstance(answers, str):
        answers = [answers]
    best = max((normalized_similarity(prediction, a) for a in answers), default=0.0)
    return best if best >= threshold else 0.0
