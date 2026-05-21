"""Shared keyword-overlap scoring over LibraryIndex posts.

Extracted from `tools.py::_find_related_posts` so KnowledgeAgent and the
existing `find_related_posts` Gemini tool both rank corpus candidates
the same way. Behaviour is byte-identical to the original inline loop
in tools.py — the only change is the function lives here and accepts
an iterable of PostRecord rather than re-fetching internally.
"""

from typing import Iterable

from library.index import PostRecord


def score_by_title(query: str, posts: Iterable[PostRecord]) -> list[tuple[int, PostRecord]]:
    keywords = [w.lower() for w in query.split() if len(w) >= 2]
    if not keywords:
        return []
    scored: list[tuple[int, PostRecord]] = []
    for rec in posts:
        title_lower = (rec.title or "").lower()
        score = sum(1 for kw in keywords if kw in title_lower)
        if score > 0:
            scored.append((score, rec))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored
