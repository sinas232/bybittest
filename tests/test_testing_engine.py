"""Testing engine safety-gate tests."""
from __future__ import annotations

import asyncio

import pytest

from app.database import crud


def run(coro):
    return asyncio.run(coro)


def _cmd(db, bot_id, key, safety, args="[]", name=None):
    return crud.upsert_command(db, bot_id, key,
                               name=name or key, original_syntax=key,
                               persian_description="test", category="Information",
                               safety_class=safety, arguments_json=args)


def test_destructive_never_runs(isolated_db):
    from app.testing.engine import run_command_test
    bot = crud.get_or_create_bot(isolated_db, "testbot")
    cmd = _cmd(isolated_db, bot.id, "nuke", "DESTRUCTIVE")

    async def executor(*a, **k):
        return {"ok": True, "text": "x"}

    outcome = run(run_command_test(isolated_db, cmd, executor))
    assert outcome.executed is False
    assert outcome.result == "UNSUPPORTED"
    tests = isolated_db.query(crud.CommandTests).all()
    assert len(tests) == 1
    assert tests[0].result == "UNSUPPORTED"


def test_requires_approval_blocked_without_approval(isolated_db):
    from app.testing.engine import run_command_test
    bot = crud.get_or_create_bot(isolated_db, "testbot")
    cmd = _cmd(isolated_db, bot.id, "setreaction", "REQUIRES_APPROVAL",
               '[{"name": "emoji", "required": true}]')

    async def executor(*a, **k):
        return {"ok": True, "text": "x"}

    outcome = run(run_command_test(isolated_db, cmd, executor))
    assert outcome.executed is False
    assert outcome.result == "REQUIRES_MANUAL_APPROVAL"


def test_safe_with_arguments_requires_arguments(isolated_db):
    from app.testing.engine import run_command_test
    bot = crud.get_or_create_bot(isolated_db, "testbot")
    cmd = _cmd(isolated_db, bot.id, "randnum", "SAFE",
               '[{"name": "range", "required": true}]')

    async def executor(*a, **k):
        return {"ok": True, "text": "x"}

    outcome = run(run_command_test(isolated_db, cmd, executor))
    assert outcome.executed is False
    assert outcome.result == "REQUIRES_ARGUMENTS"


def test_safe_no_args_runs(isolated_db):
    from app.testing.engine import run_command_test
    bot = crud.get_or_create_bot(isolated_db, "testbot")
    cmd = _cmd(isolated_db, bot.id, "getjoins", "SAFE")

    async def executor(key, args):
        return {"ok": True, "text": "ok"}

    outcome = run(run_command_test(isolated_db, cmd, executor))
    assert outcome.executed is True
    assert outcome.result == "TESTED_OK"
    assert cmd.test_status == "TESTED_OK"


def test_requires_approval_runs_when_approved(isolated_db):
    from app.testing.engine import run_command_test
    bot = crud.get_or_create_bot(isolated_db, "testbot")
    cmd = _cmd(isolated_db, bot.id, "setreaction", "REQUIRES_APPROVAL",
               '[{"name": "emoji", "required": true}]')

    async def executor(key, args):
        return {"ok": True, "text": "set"}

    outcome = run(run_command_test(isolated_db, cmd, executor, approved=True,
                                   arguments={"emoji": "👍"}))
    assert outcome.executed is True
    assert outcome.result == "TESTED_OK"


def test_executor_exception_recorded(isolated_db):
    from app.testing.engine import run_command_test
    bot = crud.get_or_create_bot(isolated_db, "testbot")
    cmd = _cmd(isolated_db, bot.id, "getjoins", "SAFE")

    async def executor(*a, **k):
        raise RuntimeError("boom")

    outcome = run(run_command_test(isolated_db, cmd, executor))
    assert outcome.result == "TESTED_ERRORS"
    assert "boom" in outcome.error
