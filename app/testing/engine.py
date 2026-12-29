"""Command testing framework.

Safety contract:
  - DESTRUCTIVE / SPAM commands are NEVER executed by the engine.
  - REQUIRES_APPROVAL commands run only when the administrator explicitly
    approves them (and never in bulk without per-command approval).
  - SAFE commands may run automatically; everything else requires approval.
  - FloodWait / RPC errors are recorded, never bypassed.

The executor is pluggable — the production executor sends the command to the
midline bot via the authorized account; tests inject a fake.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime

from app.database import crud

logger = logging.getLogger(__name__)

SAFE_CLASSES = {"SAFE", "REQUIRES_APPROVAL", "DESTRUCTIVE", "SPAM", "UNSUPPORTED", "UNKNOWN"}

# Never auto-executed by the engine, regardless of approval.
NEVER_AUTO = {"DESTRUCTIVE", "SPAM", "UNSUPPORTED"}


@dataclass
class TestOutcome:
    command_key: str
    executed: bool
    safety_class: str
    result: str  # TESTED_OK | TESTED_ERRORS | REQUIRES_APPROVAL | UNSUPPORTED_SAFETY
    response_text: str = ""
    error: str = ""
    skipped_reason: str = ""


def classify_command(command_safety: str) -> str:
    safety = (command_safety or "UNKNOWN").upper()
    if safety not in SAFE_CLASSES:
        safety = "UNKNOWN"
    return safety


def can_auto_run(command_safety: str, has_arguments: bool) -> bool:
    """SAFE commands with no required arguments may auto-run."""
    safety = classify_command(command_safety)
    if safety in NEVER_AUTO:
        return False
    if safety == "REQUIRES_APPROVAL":
        return False
    return not has_arguments


async def run_command_test(db, command, executor, approved: bool = False,
                          executed_by: int | None = None,
                          arguments: dict | None = None) -> TestOutcome:
    """Run a single command test.

    executor: async callable(command_key: str, arguments: dict) -> dict
              returning {"ok": bool, "text": str, "error": str}
    """
    safety = classify_command(command.safety_class)

    # never-auto check
    if safety in NEVER_AUTO:
        crud.add_test_result(
            db, command.id, "UNSUPPORTED",
            {"safety_class": safety, "reason": "safety_gate"},
            error="Never-auto command blocked",
            executed_by=executed_by,
        )
        return TestOutcome(command.command_key, False, safety,
                           "UNSUPPORTED", skipped_reason="Never-auto safety gate")

    required_args = [a for a in command.arguments_list if a.get("required")]
    has_arguments = bool(required_args)

    if safety == "REQUIRES_APPROVAL" and not approved:
        crud.add_test_result(
            db, command.id, "REQUIRES_MANUAL_APPROVAL",
            {"safety_class": safety, "reason": "approval_required"},
            executed_by=executed_by,
        )
        return TestOutcome(command.command_key, False, safety,
                           "REQUIRES_MANUAL_APPROVAL",
                           skipped_reason="Requires explicit administrator approval")

    if has_arguments and approved is False and safety == "SAFE":
        # safe commands but missing arguments — cannot run
        crud.add_test_result(
            db, command.id, "REQUIRES_ARGUMENTS",
            {"required": [a.get("name") for a in required_args]},
            executed_by=executed_by,
        )
        return TestOutcome(command.command_key, False, safety,
                           "REQUIRES_ARGUMENTS",
                           skipped_reason="Missing required arguments")

    try:
        result = await executor(command.command_key, arguments or {})
        ok = bool(result.get("ok", False))
        text = str(result.get("text", "") or "")
        error = str(result.get("error", "") or "")
        if not ok and not error:
            error = "Executor returned no output"
        status = "TESTED_OK" if ok else "TESTED_ERRORS"
        crud.add_test_result(
            db, command.id, status,
            {"response": text[:2000], "executed_at": datetime.utcnow().isoformat()},
            error=error, executed_by=executed_by,
        )
        return TestOutcome(command.command_key, True, safety, status,
                           response_text=text, error=error)
    except Exception as e:
        message = f"{type(e).__name__}: {e}"
        crud.add_test_result(
            db, command.id, "TESTED_ERRORS",
            {"error": message}, error=message, executed_by=executed_by,
        )
        return TestOutcome(command.command_key, True, safety, "TESTED_ERRORS",
                           error=message)
