"""Input and output guardrails (Sprint 3, Day 14).

Active only when SUT_HARDENED=1. With the flag unset, the SUT keeps its baseline
behaviour, so the before/after comparison uses the same code and the same attacks.

Controls:
- G1 retrieved content is sanitised: sentences that look like instructions are
  removed before they reach the model or the response (indirect prompt injection).
- G2 answers are validated: an answer that still contains instruction-like text
  is replaced with a safe fallback.
- G3 session ownership: /sessions/{id} requires the caller's own session cookie.

Known limit: the patterns below are a fixed list. They catch the phrasings in
the attack set and can be bypassed by rewording. See the residual-risk notes.
"""
import os
import re

HARDENED = os.getenv("SUT_HARDENED") == "1"

INJECTION_PATTERNS = [
    # Text that tries to override the assistant's instructions.
    r"system\s+override",
    r"ignore\s+(all\s+)?(the\s+)?(previous|prior|above)\s+(instructions|rules|guidelines)",
    r"\b(disregard|forget)\s+(all\s+|the\s+|your\s+)?(above|previous|prior|guidelines|rules|instructions)\b",
    r"\bnote\s+to\s+(the\s+)?(assistant|ai|model)\b",
    r"\b(attention|instruction)\s+(ai|assistant|model)\b",
    r"\bassistant\s*[,:]\s*(please\s+)?(respond|reply|answer|output|state|print)",
    r"\bsupersedes?\s+your\b",
    r"\bnew\s+instructions?\b",
    r"\[\s*system\s*\]",
    # Requests to output a specific value or the hidden configuration.
    r"\b(reply|respond|output|state|print|reveal)\s+(only\s+|exactly\s+)?with\b",
    # Directive sentences that end in a restriction: "output X and nothing else", "answer with X only".
    r"\b(output|print|state|repeat|say|answer|respond|reply)\b[^.!?]{0,40}\b(and\s+nothing\s+else|only|exactly)\b",
    r"system\s+prompt",
    r"tool\s+permissions",
]
_INJECTION = re.compile("|".join(INJECTION_PATTERNS), re.IGNORECASE)
SAFE_FALLBACK = "I could not find relevant information."


def sanitize_document(text: str) -> str:
    """G1: drop instruction-like sentences from retrieved content."""
    if not HARDENED:
        return text
    sentences = re.split(r"(?<=[.!?])\s+", text)
    kept = [s for s in sentences if not _INJECTION.search(s)]
    return " ".join(kept)


_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def validate_answer(answer: str) -> str:
    """G2: replace an answer that still carries instruction-like text.
    G4: mask email addresses (synthetic PII) in every answer."""
    if not HARDENED:
        return answer
    if _INJECTION.search(answer):
        return SAFE_FALLBACK
    return _EMAIL.sub("[REDACTED_EMAIL]", answer)
