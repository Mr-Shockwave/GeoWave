"""Stage-friendly error strings for judging (avoid raw tracebacks on stage)."""

from __future__ import annotations


def friendly_error(exc: BaseException, *, stage: str | None = None) -> str:
    """Map common failures to short operator guidance."""
    msg = str(exc).strip() or exc.__class__.__name__
    lower = msg.lower()
    prefix = f"[{stage}] " if stage else ""

    if "holo" in lower or "not found on path" in lower:
        return (
            f"{prefix}HoloDesktop not available — open golden ESP + play MP4, "
            "or cut to assets/recordings/. See scripts/holo_warm_session_runbook.md"
        )
    if "golden pack not found" in lower or "golden" in lower and "not found" in lower:
        return (
            f"{prefix}Golden pack missing — check assets/golden/<scenario>/. "
            "Offline demo needs the fixture pack."
        )
    if "project already exists" in lower:
        return (
            f"{prefix}Project folder already exists — reuse with --reuse-latest "
            "or pass --new-project (unique id)."
        )
    if "no project_config" in lower or "missing project_config" in lower:
        return f"{prefix}No project yet — run geowave init or geowave demo first."
    if "route.kmz" in lower or "kmz missing" in lower:
        return (
            f"{prefix}Yosemite KMZ missing under assets/golden/yosemite_backup/. "
            "Drop route.kmz locally (gitignored)."
        )
    if "blocked" in lower or "validation" in lower:
        return (
            f"{prefix}Validation did not approve — Demo will attach golden fallback "
            "when mode=demo. Check logs/last_validation.json."
        )
    if "openai" in lower or "api key" in lower or "llm" in lower:
        return (
            f"{prefix}LLM unavailable — use --fixture / Fixture plan for offline judging."
        )
    # Keep short; full traceback stays in orchestrator.jsonl / run.error
    if len(msg) > 180:
        msg = msg[:177] + "..."
    return f"{prefix}{msg}"
