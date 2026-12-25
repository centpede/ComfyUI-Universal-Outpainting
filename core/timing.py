"""Associate measurements with the executing prompt when the host exposes it."""
from time import perf_counter


def context():
    try:
        from comfy_execution.utils import get_executing_context
        return get_executing_context().prompt_id
    except (ImportError, AttributeError):
        return None


def stamp(start):
    return (context(), perf_counter() - start)
