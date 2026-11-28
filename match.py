"""Find where a feeling lives in the book.

Score for each passage in a cycle:
  words = TF-IDF cosine similarity (scikit-learn),
          scaled so the best passage = 1
  arc   = 1 - |your arc - passage arc| / 2
          (only if your words hit the arc lists)
  total = 0.7 * words + 0.3 * arc
"""
from sklearn.feature_extraction.text import (
    TfidfVectorizer,
)
from sklearn.metrics.pairwise import (
    cosine_similarity,
)

import arc

W_WORDS = 0.7
W_ARC = 0.3


class Matcher:
    def __init__(self, passages):
        self.ps = [
            p for p in passages
            if p["cycle"] is not None
        ]
        self.vec = TfidfVectorizer(
            stop_words="english",
            sublinear_tf=True,
            token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z\-]+\b",
        )
        texts = [p["text"] for p in self.ps]
        self.X = self.vec.fit_transform(texts)

    def match(self, feeling, top=5):
        text, used = arc.bridge(feeling)
        uc = arc.counts(text)
        ua = arc.score(uc)
        q = self.vec.transform([text])
        sims = cosine_similarity(q, self.X)[0]
        best = float(sims.max()) if len(sims) else 0.0
        if best <= 0 and ua is None:
            return None
        rows = []
        for p, s in zip(self.ps, sims):
            w = float(s) / best if best > 0 else 0.0
            if ua is None:
                total = w
                close = None
            else:
                pa = p["arc"] if p["arc"] is not None else 0
                close = 1 - abs(ua - pa) / 2
                total = W_WORDS * w + W_ARC * close
            rows.append({
                "id": p["id"],
                "cosine": round(float(s), 4),
                "arc_close": None if close is None
                else round(close, 3),
                "total": round(total, 4),
            })
        rows.sort(key=lambda r: r["total"], reverse=True)
        win = rows[0]
        pid = win["id"]
        cycle = next(
            p["cycle"] for p in self.ps if p["id"] == pid
        )
        return {
            "passage": pid,
            "cycle": cycle,
            "top": rows[:top],
            "user_counts": uc,
            "user_arc": ua,
            "bridge": used,
        }
