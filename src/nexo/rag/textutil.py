from __future__ import annotations

import hashlib
import math
import re
from collections import Counter

TOKEN_RE = re.compile(r"[a-záéíóúñü0-9]+", re.IGNORECASE)


def tokenize(text: str) -> list[str]:
    return [t.lower() for t in TOKEN_RE.findall(text)]


def content_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def hashing_embed(text: str, dim: int = 256) -> list[float]:
    """Embedding local por hashing trick. Sirve para estudiar el contrato
    vectorial sin GPU ni API. En producción se cambia por un modelo real."""
    vec = [0.0] * dim
    tokens = tokenize(text)
    grams = tokens + [text[i : i + 3].lower() for i in range(max(len(text) - 2, 0))]
    for gram in grams:
        digest = hashlib.sha256(gram.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "little") % dim
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b, strict=True))


def bm25_scores(query: str, docs: list[str], k1: float = 1.5, b: float = 0.75) -> list[float]:
    tokenized = [tokenize(doc) for doc in docs]
    q_tokens = tokenize(query)
    n = len(docs) or 1
    avgdl = sum(len(doc) for doc in tokenized) / n
    df: Counter[str] = Counter()
    for doc in tokenized:
        df.update(set(doc))
    scores = []
    for doc in tokenized:
        tf = Counter(doc)
        score = 0.0
        dl = len(doc) or 1
        for term in q_tokens:
            if term not in tf:
                continue
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            freq = tf[term]
            score += idf * (freq * (k1 + 1)) / (freq + k1 * (1 - b + b * dl / avgdl))
        scores.append(score)
    return scores
