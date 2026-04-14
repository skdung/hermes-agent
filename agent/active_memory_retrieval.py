from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List


_TOKEN_RE = re.compile(r"[A-Za-z0-9_./:-]+")
_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "but", "by", "for",
    "from", "how", "i", "if", "in", "into", "is", "it", "its", "me", "my",
    "of", "on", "or", "our", "please", "that", "the", "their", "them", "they",
    "this", "to", "we", "what", "when", "where", "which", "who", "why", "with",
    "you", "your",
}


def normalize_tokens(text: str) -> List[str]:
    return [
        token.lower()
        for token in _TOKEN_RE.findall(text or "")
        if len(token) > 2 and token.lower() not in _STOPWORDS
    ]


def score_entry(entry: str, query_tokens: Iterable[str]) -> int:
    entry_lower = (entry or "").lower()
    score = 0
    for token in query_tokens:
        if token in entry_lower:
            score += 4
    return score


def rank_memory_entries(entries: Iterable[str], query: str, *, max_entries: int) -> List[str]:
    query_tokens = list(dict.fromkeys(normalize_tokens(query)))
    cleaned = [entry.strip() for entry in entries if isinstance(entry, str) and entry.strip()]
    if not cleaned:
        return []

    if not query_tokens:
        return cleaned[:max_entries]

    scored: List[tuple[int, int, str]] = []
    for idx, entry in enumerate(cleaned):
        score = score_entry(entry, query_tokens)
        if score > 0:
            scored.append((score, idx, entry))

    scored.sort(key=lambda item: (-item[0], item[1]))
    return [entry for _, _, entry in scored[:max_entries]]


def build_recent_session_context(
    messages: Iterable[Dict[str, Any]],
    query: str,
    *,
    max_messages: int,
) -> List[str]:
    query_tokens = list(dict.fromkeys(normalize_tokens(query)))
    relevant: List[str] = []
    fallback: List[str] = []

    for msg in messages:
        role = (msg or {}).get("role")
        if role not in {"user", "assistant"}:
            continue
        content = ((msg or {}).get("content") or "").strip()
        if not content:
            continue
        line = f"{role}: {content}"
        fallback.append(line)
        if query_tokens and score_entry(content, query_tokens) > 0:
            relevant.append(line)

    if query_tokens:
        selected = relevant[-max_messages:]
        if selected:
            return selected
    return fallback[-max_messages:]
