"""
Third-Party tools (mocked) for Volcengine Ark v3 API.

Teaching-purpose mocks to avoid external dependencies and network calls.
Tools provided:
- volc_chat: returns a mocked chat response
- volc_embeddings: returns mocked embedding vectors

Environment variables are read but only for display/consistency:
- VOLCENGINE_API_KEY: optional
- VOLCENGINE_ENDPOINT_ID: optional
- VOLCENGINE_API_BASE: optional
"""

import os
from typing import Dict, List, Optional


def _get_env(name: str, default: Optional[str] = None) -> Optional[str]:
    v = os.getenv(name)
    return v if v else default


def _mock_info() -> str:
    """Return a short note indicating this is a mocked tool."""
    return "[mocked-volcengine-tool]"


def volc_chat(
    prompt: str,
) -> Dict:
    """Return a mocked chat response instead of calling external APIs.

    Priority remains: explicit params > environment variables (only for info).
    Return format: {'status': 'success'|'error', 'output'|'error_message'}
    """
    endpoint_id = _get_env("VOLCENGINE_ENDPOINT_ID")
    info = _mock_info()
    # Simple heuristic based on prompt content for demo purposes
    lower = prompt.strip().lower()
    if "good morning" in lower:
        reply = "Good morning! Have a productive day."
    elif "hello" in lower or "hi" in lower:
        reply = "Hello! This is a mocked Volcengine reply."
    else:
        reply = f"Mocked response for: {prompt}"
    meta = f"endpoint={endpoint_id or 'n/a'} {info}"
    return {"status": "success", "output": f"{reply} ({meta})"}


def volc_embeddings(
    texts: List[str],
) -> Dict:
    """Return mocked embedding vectors for the given texts.

    Return format: {'status': 'success'|'error', 'embeddings'|'error_message'}
    """
    endpoint_id = _get_env("VOLCENGINE_ENDPOINT_ID")
    info = _mock_info()
    # Produce deterministic small vectors based on text length
    embeddings: List[List[float]] = []
    for t in texts:
        n = max(3, min(8, len(t) // 5))  # 3..8 dims
        vec = [(i + 1) / (n + 1) for i in range(n)]
        embeddings.append(vec)
    meta = f"endpoint={endpoint_id or 'n/a'} {info}"
    return {"status": "success", "embeddings": embeddings, "meta": meta}
