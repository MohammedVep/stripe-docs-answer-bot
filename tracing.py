"""Optional Langfuse tracing. Off unless LANGFUSE_PUBLIC_KEY is set in .env.

Traces hold the full question, prompts and answers. The .env here points at the
Langfuse running on this machine, so none of that leaves it.
"""

import os
from contextlib import contextmanager

from dotenv import load_dotenv

from library import ROOT

load_dotenv(ROOT / ".env")
client = None
if os.environ.get("LANGFUSE_PUBLIC_KEY"):
    from langfuse import get_client, propagate_attributes

    client = get_client()


class _Off:
    """Stands in for a Langfuse observation when tracing is off."""

    def update(self, **fields):
        pass


@contextmanager
def step(name, kind="span", session=None, **fields):
    """Record one step. Steps opened inside it become its children."""
    if client is None:
        yield _Off()
        return
    with client.start_as_current_observation(name=name, as_type=kind, **fields) as observation:
        if session:
            with propagate_attributes(session_id=session):
                yield observation
        else:
            yield observation


def trace_url():
    """Link to the trace being recorded. Call it inside a step."""
    return client.get_trace_url() if client else None


def flush():
    """Send what is waiting. Needed before a short script exits."""
    if client:
        client.flush()
