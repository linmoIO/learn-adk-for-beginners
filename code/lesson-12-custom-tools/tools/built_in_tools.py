"""
Built-in tools (emulated) examples.

Notes: The docs reference built-in tools (e.g., search, code execution, RAG).
Here we emulate them with simple pure functions:
- exec_python: restricted evaluation (eval only, no builtins), demonstrates
  a minimal code-execution tool.
- simple_rag: extremely simple retrieval via keyword scoring.

Replace with real built-ins when your environment provides them.
"""

import math
from typing import Dict, List, Tuple


def exec_python(code: str) -> Dict:
    """Evaluate a restricted Python expression (eval-only).

    Safety (KISS/YAGNI):
    - Disable __builtins__; expose a read-only math context.
    - Expressions only; no statements (import/for/while/def/etc.).
    - Return 'error' on any exception.
    """
    safe_globals = {"__builtins__": {}}
    safe_locals = {"math": math}
    try:
        result = eval(code, safe_globals, safe_locals)
        return {"status": "success", "result": result}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}


_DOCS: List[str] = [
    "ADK is a toolkit for building agent workflows quickly.",
    "Volcengine provides LLM inference and rich cloud services.",
    "Long running tools suit time-consuming async computation or I/O.",
]


def simple_rag(query: str) -> Dict:
    """Minimal retrieval: keyword match scoring, return top 2 snippets."""
    q = query.strip().lower()
    words = [w for w in q.replace(",", " ").split() if w]
    scored: List[Tuple[int, str]] = []
    for doc in _DOCS:
        score = sum(doc.lower().count(w) for w in words)
        scored.append((score, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    hits = [d for s, d in scored[:2]]
    return {"status": "success", "hits": hits}
