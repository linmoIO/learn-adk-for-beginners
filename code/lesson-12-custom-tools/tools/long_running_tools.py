"""
Long Running Function Tools examples.

Showcase async/long-running tools: using asyncio.sleep or time.sleep to
simulate slow operations. Provide a sync wrapper for direct ADK invocation.
"""

import asyncio
import time
from typing import Dict


async def _async_generate_report(topic: str, seconds: int) -> Dict:
    """Asynchronously simulate generating a report."""
    await asyncio.sleep(max(0, int(seconds)))
    return {
        "status": "success",
        "report": f"[Async] Report about '{topic}' (took {seconds}s)",
    }


def generate_report(topic: str, seconds: int) -> Dict:
    """Synchronously simulate generating a report (blocking sleep).

    Note: some environments prefer avoiding event-loop management; blocking
    sleep is simple and robust here.
    """
    time.sleep(max(0, int(seconds)))
    return {
        "status": "success",
        "report": f"[Sync] Report about '{topic}' (took {seconds}s)",
    }


def generate_report_async_compat(topic: str, seconds: int) -> Dict:
    """Compatibility path: run async logic inside a regular function."""
    try:
        return asyncio.run(_async_generate_report(topic, seconds))
    except RuntimeError:
        # Fallback to sync logic if already running in an event loop
        return generate_report(topic, seconds)
