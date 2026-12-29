"""Self-bot command catalog / time helpers / panel — mocked (no Telegram)."""
import asyncio
from datetime import datetime

import pytest

from app.selfbot.commands import (
    CommandContext, SAFE_COMMANDS, GATED_COMMANDS, EXCLUDED_COMMANDS,
    find_command, find_command_args, stats,
)
from app.selfbot import timefmt
from app.selfbot.timefmt import (
    fa_digits, format_time, format_date, format_full_time, weekday_name,
    month_name, week_number, month_number, current_year,
)


# -- timefmt ----------------------------------------------------------------

def test_fa_digits():
    assert fa_digits("2025-12-29") == "۲۰۲۵-۱۲-۲۹"


def test_weekday_en_fa():
    dt = datetime(2026, 12, 29)  # Tuesday
    assert weekday_name(dt, fa=False) == "Tuesday"
    assert weekday_name(dt, fa=True) == "سه‌شنبه"


def test_month_name():
    assert month_name(False, 12) == "December"
    assert month_name(True, 12) == "اسفند"


def test_week_and_month_number():
    assert week_number(datetime(2026, 12, 29)) == 53
    assert month_number(datetime(2026, 1, 5)) == 1


def test_year_fa():
    assert current_year(datetime(2025, 6, 1), fa=True) == 2025
    assert current_year(datetime(2025, 6, 1), fa=False) == 2025


def test_format_time_24h_vs_12h():
    dt = datetime(2026, 12, 29, 9, 5, 3)
    assert format_time(dt, fmt_24=True, show_seconds=True, fa=False) == "09:05:03"
    assert format_time(dt, fmt_24=False, show_seconds=True, fa=False) == "09:05:03 AM"
    assert format_time(dt, fmt_24=False, show_seconds=True, fa=True).endswith(" ص")


def test_full_time():
    assert format_full_time(datetime(2026, 1, 2, 3, 4, 5), fa=False) == "2026-01-02 03:04:05"
    assert format_full_time(datetime(2026, 1, 2, 3, 4, 5), fa=True) == "۲۰۲۶-۰۱-۰۲ ۰۳:۰۴:۰۵"


def test_date_format():
    assert format_date(datetime(2026, 12, 29), fa=True) == "۲۰۲۶-۱۲-۲۹"


# -- catalog -----------------------------------------------------------------

def test_stats_match_lengths():
    s = stats()
    assert s["safe"] == len(SAFE_COMMANDS)
    assert s["gated"] == len(GATED_COMMANDS)
    assert s["excluded"] == len(EXCLUDED_COMMANDS)
    assert s["total"] == s["safe"] + s["gated"] + s["excluded"]


def test_find_command_case_insensitive_and_exact():
    assert find_command("ping").id == "ping"
    assert find_command("PING").id == "ping"
    assert find_command("ENtime").id == "time_en"       # exact trigger
    assert find_command("ENTIME").id == "fulltime"      # exact trigger
    assert find_command("FADAY").id == "day"
    assert find_command("panel").id == "panel"
    assert find_command("پنل").id == "panel"


def test_find_command_randnum_args():
    m, args = find_command_args("RANDNUM100-200")
    assert m.id == "randnum"
    assert args == "100-200"


def test_find_command_none():
    assert find_command("zzzz") is None


def test_all_safe_have_handler():
    for c in SAFE_COMMANDS:
        assert c.handler is not None, c.id
        assert c.safety == "SAFE"


def test_every_command_has_persian_and_notes():
    for c in SAFE_COMMANDS + GATED_COMMANDS + EXCLUDED_COMMANDS:
        assert c.persian_name
        assert c.category
        assert c.id


# -- SAFE handlers -----------------------------------------------------------

def test_randnum_handler():
    ctx = CommandContext(fa=True)
    from app.selfbot.commands import cmd_randnum
    out = asyncio.run(cmd_randnum(ctx, "100-200"))
    assert "عدد رندوم" in out or "🎯" in out


def test_randnum_handler_bad_args():
    ctx = CommandContext(fa=True)
    from app.selfbot.commands import cmd_randnum
    out = asyncio.run(cmd_randnum(ctx, "nope"))
    assert "⚠️" in out


def test_time_handlers_render():
    ctx = CommandContext(fa=True)
    from app.selfbot.commands import cmd_time_en, cmd_time_fa, cmd_fulltime, cmd_second, cmd_day
    async def _run():
        s1 = await cmd_time_en(ctx, "")
        s2 = await cmd_time_fa(ctx, "")
        s3 = await cmd_fulltime(ctx, "")
        s4 = await cmd_second(ctx, "")
        s5 = await cmd_day(ctx, "")
        return s1, s2, s3, s4, s5
    s1, s2, s3, s4, s5 = asyncio.run(_run())
    assert s1 and s2 and s3 and s4 and s5
    assert "۲۰۲۶" in s3


def test_getjoins_empty_and_filled():
    from app.selfbot.commands import cmd_getjoins, cmd_getlefts
    ctx = CommandContext(fa=True)
    assert asyncio.run(cmd_getjoins(ctx, "")) is not None
    ctx.last_joins = ["user_1", "user_2"]
    out = asyncio.run(cmd_getjoins(ctx, ""))
    assert "user_1" in out and "user_2" in out
    ctx2 = CommandContext(fa=True)
    out2 = asyncio.run(cmd_getlefts(ctx2, ""))
    assert out2 and " شناسایی" in out2


def test_set_24h_toggle():
    from app.selfbot.commands import cmd_set_24h
    ctx = CommandContext(fa=True, is_24h=True)
    assert asyncio.run(cmd_set_24h(ctx, "")) is not None
    assert ctx.is_24h is False


# -- panel --------------------------------------------------------------------

def test_panel_text_and_keyboard():
    from app.selfbot.panel import panel_text, panel_keyboard, approval_keyboard
    txt = panel_text(fa=True)
    assert "پانل" in txt
    kb = panel_keyboard()
    assert isinstance(kb, list) and len(kb) > 0
    for row in kb:
        assert len(row) >= 1
    ak = approval_keyboard("attack")
    assert ak is not None


# -- reverse engineering -------------------------------------------------------

def test_reverse_engineering_consistency():
    from app.selfbot import reverse_engineering as re_
    specs = re_.AROXHISTORY
    assert len(specs) == 26
    implemented = [s for s in specs if s.implementation == "implemented_safe"]
    gated = [s for s in specs if s.implementation == "gated"]
    excluded = [s for s in specs if s.implementation == "excluded"]
    assert implemented and gated and excluded
    for s in specs:
        assert s.syntax
        assert s.persian
        assert s.name


# -- new commands ------------------------------------------------------------

def test_convertdate_handler():
    from app.selfbot.commands import cmd_convertdate
    ctx = CommandContext(fa=True)
    out = asyncio.run(cmd_convertdate(ctx, "1401/9/11"))
    assert "۲۰۲۲" in out


def test_convertdate_handler_bad():
    from app.selfbot.commands import cmd_convertdate
    ctx = CommandContext(fa=True)
    out = asyncio.run(cmd_convertdate(ctx, "garbage"))
    assert "⚠️" in out


def test_convertdate_fa_digits():
    from app.selfbot.jalali import convert_date_text
    out = convert_date_text("1401/09/11", fa=True)
    assert "۲۰۲۲-۱۲-۰۲" in out


def test_myprofile_no_client():
    from app.selfbot.commands import cmd_myprofile
    ctx = CommandContext(fa=True)
    out = asyncio.run(cmd_myprofile(ctx, ""))
    assert "اتصال" in out


def test_wsay_no_group():
    from app.selfbot.commands import cmd_wsay
    ctx = CommandContext(fa=True)
    out = asyncio.run(cmd_wsay(ctx, "hello"))
    assert "اتصال" in out


def test_wsay_empty_text():
    from app.selfbot.commands import cmd_wsay
    ctx = CommandContext(fa=True)
    out = asyncio.run(cmd_wsay(ctx, ""))
    assert "⚠️" in out


def test_clean_profile_no_client():
    from app.selfbot.commands import cmd_clean_profile
    ctx = CommandContext(fa=True)
    out = asyncio.run(cmd_clean_profile(ctx, ""))
    assert "اتصال" in out


def test_newtitle_no_client():
    from app.selfbot.commands import cmd_newtitle
    ctx = CommandContext(fa=True)
    out = asyncio.run(cmd_newtitle(ctx, "mytitle"))
    assert "اتصال" in out


def test_lifecycle_flags():
    from app.selfbot.commands import SAFE_COMMANDS, GATED_COMMANDS
    from app.selfbot.commands import cmd_newtitle, cmd_clean_profile, cmd_wsay
    new_title = next(c for c in GATED_COMMANDS if c.id == "newtitle")
    assert new_title.implemented is True
    assert new_title.takes_args is True
    clean = next(c for c in GATED_COMMANDS if c.id == "clean_profile")
    assert clean.implemented is True
    wsay = next(c for c in GATED_COMMANDS if c.id == "wsay")
    assert wsay.implemented is True
    assert wsay.takes_args is True
    lock = next(c for c in GATED_COMMANDS if c.id == "lockgroup")
    assert lock.implemented is True
    unlock = next(c for c in GATED_COMMANDS if c.id == "unlockgroup")
    assert unlock.implemented is True
    leave = next(c for c in GATED_COMMANDS if c.id == "leave")
    assert leave.implemented is True
    su = next(c for c in GATED_COMMANDS if c.id == "setusername")
    assert su.implemented is True
    assert su.takes_args is True
    so = next(c for c in GATED_COMMANDS if c.id == "status_off")
    assert so.implemented is True
    # untouched stubs are not implemented
    real_ids = ("newtitle", "clean_profile", "wsay", "lockgroup", "unlockgroup",
                "leave", "setusername", "status_off",
                "unmuteall", "repin", "delmychat", "cleanbots")
    for c in GATED_COMMANDS:
        if c.id in real_ids:
            assert c.implemented is True, c.id
            continue
        assert c.implemented is False, c.id


def test_runner_dispatch_unknown_and_excluded():
    from app.selfbot.runner import SelfbotRunner
    import asyncio
    from app.config import get_settings

    r = SelfbotRunner(group="", fa=True)
    # no setup: no group/client — execute returns refused texts without sending
    out = asyncio.run(r.execute("asdfgh"))
    assert "شناسایی نشد" in out
    out2 = asyncio.run(r.execute("attack"))
    assert "حذف شده" in out2
    out3 = asyncio.run(r.execute(""))
    assert "⚠️" in out3


def test_runner_approve_without_pending():
    from app.selfbot.runner import SelfbotRunner
    import asyncio

    r = SelfbotRunner(group="", fa=True)
    out = asyncio.run(r.execute("approve newtitle"))
    assert "⚠️" in out


def test_runner_dispatch_safe_without_client():
    from app.selfbot.runner import SelfbotRunner
    import asyncio

    r = SelfbotRunner(group="", fa=True)
    out = asyncio.run(r.execute("RANDNUM100-200"))
    assert "عدد رندوم" in out
    out2 = asyncio.run(r.execute("convertdate 1401/9/11"))
    assert "۲۰۲۲" in out2


# -- lock/unlock (real GATED commands) --------------------------------------

def test_lock_group_no_client():
    import asyncio
    from app.selfbot.runner import SelfbotRunner
    from app.selfbot.commands import cmd_lock_group, cmd_unlock_group, CommandContext
    ctx = CommandContext(client=None, group=None)
    out = asyncio.run(cmd_lock_group(ctx, ""))
    assert "اتصال گروه" in out
    out2 = asyncio.run(cmd_unlock_group(ctx, ""))
    assert "اتصال گروه" in out2


def test_lock_group_registered_and_gated():
    from app.selfbot.commands import GATED_COMMANDS
    lock = next(c for c in GATED_COMMANDS if c.id == "lockgroup")
    assert lock.implemented is True
    assert lock.safety == "GATED"
    assert lock.takes_args is False
    un = next(c for c in GATED_COMMANDS if c.id == "unlockgroup")
    assert un.implemented is True


def test_hub_test_arming_does_not_run_gated():
    """hub:lock must show an approval menu, never run the lock."""
    import asyncio
    from app.selfbot.runner import SelfbotRunner
    from app.selfbot.commands import GATED_COMMANDS

    r = SelfbotRunner(group="", fa=True)
    async def go():
        cmd = next(c for c in GATED_COMMANDS if c.id == "lockgroup")
        result = await r._arm_gated(cmd, "", None)
        return result
    out = asyncio.run(go())
    assert "تأیید" in out
    # a second call (the actual approve) without prior pending must not run
    out2 = asyncio.run(r._run_gated("lockgroup"))
    assert "⚠️" in out2


def test_hub_test_all_safe_runs_every_safe_command():
    import asyncio
    from app.selfbot.runner import SelfbotRunner

    r = SelfbotRunner(group="", fa=True)
    out = asyncio.run(r._test_all_safe())
    # every SAFE command appears in the report
    from app.selfbot.commands import safe_commands
    for c in safe_commands():
        assert c.name in out, c.id
    assert "🧪" in out


def test_panel_help_pages_cover_all_commands():
    from app.selfbot.panel import help_pages_texts, HELP_PAGES, help_page
    from app.selfbot.commands import ALL_COMMANDS
    pages = help_pages_texts(True)
    assert len(pages) == HELP_PAGES >= 1
    # every command appears in the pages (by its base syntax or Persian name)
    def norm(s):
        return "".join(c for c in s.lower() if ord(c) not in (0x200c, 0x200d)).replace(" ", "")
    text = norm(" ".join(pages))
    for c in ALL_COMMANDS:
        ok = any(norm(t) in text for t in c.triggers)
        ok = ok or norm(c.syntax).split("realm")[0] in text
        ok = ok or norm(c.id) in text
        assert ok, f"missing {c.id} ({c.triggers})"
    # help_page bounds
    assert help_page(1).startswith("<b>📖 راهنما")
    assert help_page(HELP_PAGES).startswith("<b>📖 راهنما")
    assert help_page(0).startswith("<b>📖 راهنما")  # falls back to page 1
    assert help_page(99).startswith("<b>📖 راهنما")


def test_help_keyboard_pagination_and_back():
    from app.selfbot.panel import help_keyboard, HELP_PAGES
    kb = help_keyboard(1)
    row = kb[0]
    texts = [r.text for r in row]
    assert any("صفحه" in t for t in texts)
    kb2 = help_keyboard(HELP_PAGES)
    row2 = kb2[0]
    assert any("⬅️" in r.text for r in row2)  # prev button present
    # no next button on the last page
    assert not any("➡️" in r.text for r in row2)
    # back button row
    assert len(kb[1]) == 1
    assert "بازگشت" in kb[1][0].text


def test_panel_keyboard_offers_test_and_lock():
    from app.selfbot.panel import panel_keyboard
    kb = panel_keyboard()
    labels = []
    for row in kb:
        for btn in row:
            labels.append(btn.text)
    assert any("آزمایش" in s for s in labels)
    assert any("قفل" in s for s in labels)
    assert any("راهنما" in s for s in labels)


def test_excluded_commands_always_refused_with_reason():
    import asyncio
    from app.selfbot.runner import SelfbotRunner
    r = SelfbotRunner(group="", fa=True)
    for cid in ("attack", "autoaccept", "getreport", "getjoinrequests", "pmeme",
                "sedit", "sreplace", "delprofile", "gtweet", "gmusic", "searchmusic", "copycontent"):
        out = asyncio.run(r.execute(cid))
        assert "حذف شده" in out or "حذف" in out, (cid, out)


# -- new AroxSelf commands (2023 additions) -----------------------------------

def test_calc_safe_arithmetic():
    import asyncio
    from app.selfbot.commands import cmd_calc, CommandContext
    ctx = CommandContext(fa=True)
    out = asyncio.run(cmd_calc(ctx, "100/4*25"))
    assert "625" in out
    out2 = asyncio.run(cmd_calc(ctx, "2+2*3"))
    assert "8" in out2
    out3 = asyncio.run(cmd_calc(ctx, "bad"))
    assert "⚠️" in out3
    # no eval of functions / attributes
    out4 = asyncio.run(cmd_calc(ctx, "import('os').system('ls')"))
    assert "⚠️" in out4 or "خطا" in out4


def test_calc_no_client_safe():
    """calc is pure — no client needed."""
    import asyncio
    from app.selfbot.runner import SelfbotRunner
    r = SelfbotRunner(group="", fa=True)
    out = asyncio.run(r.execute("calc 2**10"))
    assert "1024" in out


def test_mychats_and_leave_setusername_status_off_no_client():
    import asyncio
    from app.selfbot.commands import (
        cmd_mychats, cmd_leave, cmd_setusername, cmd_status_off, CommandContext,
    )
    ctx = CommandContext(client=None, group=None)
    assert "اتصال" in asyncio.run(cmd_mychats(ctx, ""))
    assert "اتصال گروه" in asyncio.run(cmd_leave(ctx, ""))
    assert "اتصال" in asyncio.run(cmd_setusername(ctx, "test"))
    assert "اتصال" in asyncio.run(cmd_status_off(ctx, ""))


def test_leave_groups_only():
    from app.selfbot.commands import GATED_COMMANDS
    leave = next(c for c in GATED_COMMANDS if c.id == "leave")
    assert leave.safety == "GATED"
    assert leave.implemented is True
    assert leave.takes_args is False


# -- mechanical completeness: every command is verified, none left out ------

def test_every_command_is_findable_and_classified():
    """Every command in the catalogue must be findable and have a valid class."""
    from app.selfbot.commands import ALL_COMMANDS, find_command
    for c in ALL_COMMANDS:
        found = find_command(c.triggers[0]) if c.triggers else None
        # unified lookup on the first trigger
        assert found is not None and found.id == c.id, (c.id, c.triggers)
        assert c.safety in ("SAFE", "GATED", "EXCLUDED")
        assert c.persian_name.strip(), f"{c.id} missing Persian name"
        assert c.category.strip(), f"{c.id} missing category"


def test_every_safe_command_dispatches_and_returns_text():
    import asyncio
    from app.selfbot.commands import SAFE_COMMANDS
    from app.selfbot.runner import SelfbotRunner
    r = SelfbotRunner(group="", fa=True)
    async def go():
        for c in SAFE_COMMANDS:
            args = ""
            if c.id == "randnum": args = "100-200"
            elif c.id == "convertdate": args = "1401/9/11"
            elif c.id == "calc": args = "2+2"
            result = await r._dispatch_safe(c, args)
            assert isinstance(result, str) and result.strip(), (c.id, "empty result")
    asyncio.run(go())


def test_every_gated_command_arms_approval_never_auto_runs():
    import asyncio
    from app.selfbot.commands import GATED_COMMANDS
    from app.selfbot.runner import SelfbotRunner
    r = SelfbotRunner(group="", fa=True)
    async def go():
        for c in GATED_COMMANDS:
            result = await r._arm_gated(c, "test", None)
            assert "تأیید" in result, (c.id, result)
            assert c.id in r._approval_pending, (c.id, "not stored")
        # the approval stored for a not-implemented stub must not execute
        result = await r._run_gated("setforcejoin")
        assert "پیاده‌سازی نشده" in result or "تأیید" in result
    asyncio.run(go())


def test_every_excluded_command_is_always_refused():
    import asyncio
    from app.selfbot.commands import EXCLUDED_COMMANDS
    from app.selfbot.runner import SelfbotRunner
    r = SelfbotRunner(group="", fa=True)
    async def go():
        for c in EXCLUDED_COMMANDS:
            out = await r.execute(c.triggers[0])
            assert "حذف" in out or "حذف شده" in out, (c.id, out)
    asyncio.run(go())


def test_help_pages_cover_every_command_verbatim():
    from app.selfbot.panel import help_pages_texts
    from app.selfbot.commands import ALL_COMMANDS
    def norm(s):
        return "".join(ch for ch in s.lower() if ord(ch) not in (0x200c, 0x200d)).replace(" ", "")
    text = norm(" ".join(help_pages_texts(True)))
    for c in ALL_COMMANDS:
        ok = any(norm(t) in text for t in c.triggers)
        ok = ok or norm(c.syntax).split("realm")[0] in text
        ok = ok or norm(c.id) in text
        assert ok, f"missing from help pages: {c.id}"


def test_verify_report_lists_every_category():
    from app.selfbot.runner import SelfbotRunner
    from app.selfbot.commands import ALL_COMMANDS, GATED_COMMANDS, EXCLUDED_COMMANDS, SAFE_COMMANDS
    r = SelfbotRunner(group="", fa=True)
    out = r._verify_catalogue()
    excluded = [c.name for c in EXCLUDED_COMMANDS]
    safe = [c.name for c in SAFE_COMMANDS]
    for n in excluded + safe:
        assert n in out, n
    # every GATED command is either listed fully or counted in the stubs summary
    from app.selfbot.commands import gated_commands
    real = [c for c in gated_commands() if c.implemented]
    for c in real:
        assert c.name in out, c.name
    gated_total = len(gated_commands())
    # full catalogue details are in the help pages
    from app.selfbot.panel import help_pages_texts
    text = " ".join(help_pages_texts(True))
    for c in gated_commands():
        assert (c.name in text or c.triggers[0].lower() in text.lower()), c.id
    assert f"کل: {len(ALL_COMMANDS)}" in out

# -- new AroxSelf commands (posts 63–94, 2018) ------------------------------

def test_age_jalali_and_gregorian_and_warning():
    import asyncio
    from app.selfbot.commands import cmd_age, CommandContext
    ctx = CommandContext(fa=True)
    out = asyncio.run(cmd_age(ctx, "27/7/1378"))
    assert "سن" in out and "1999" in out
    out2 = asyncio.run(cmd_age(ctx, "1990/5/15"))
    assert "سن" in out2 and "1990" in out2
    out3 = asyncio.run(cmd_age(ctx, "bad"))
    assert "⚠️" in out3
    out4 = asyncio.run(cmd_age(ctx, "2099/1/1"))
    assert "آینده" in out4


def test_sinfo_no_client():
    import asyncio
    from app.selfbot.commands import cmd_sinfo, CommandContext
    ctx = CommandContext(client=None)
    assert "اتصال" in asyncio.run(cmd_sinfo(ctx, "@someone"))
    assert "⚠️" in asyncio.run(cmd_sinfo(ctx, ""))


def test_typing_and_untyping_no_client():
    import asyncio
    from app.selfbot.commands import cmd_typing, cmd_untyping, CommandContext
    ctx = CommandContext(client=None, group=None)
    assert "اتصال گروه" in asyncio.run(cmd_typing(ctx, ""))
    assert "اتصال گروه" in asyncio.run(cmd_untyping(ctx, ""))


def test_gated_real_commands_no_client_report_honestly():
    import asyncio
    from app.selfbot.commands import (
        cmd_unmute_all, cmd_repin, cmd_delmychat, cmd_clean_bots, CommandContext,
    )
    ctx = CommandContext(client=None, group=None)
    assert "اتصال گروه" in asyncio.run(cmd_unmute_all(ctx, ""))
    assert "اتصال گروه" in asyncio.run(cmd_repin(ctx, ""))
    assert "اتصال گروه" in asyncio.run(cmd_delmychat(ctx, ""))
    assert "اتصال گروه" in asyncio.run(cmd_clean_bots(ctx, ""))


def test_new_commands_in_verify_report():
    import asyncio
    from app.selfbot.runner import SelfbotRunner
    r = SelfbotRunner(group="", fa=True)
    out = r._verify_catalogue()
    for n in ("Age", "Sinfo", "Typing", "Untyping", "Unmute all", "Repin", "Delete mine", "Clean bots"):
        assert n in out, n


def test_catalog_total_counts_current():
    from app.selfbot.commands import stats, ALL_COMMANDS
    s = stats()
    assert s["safe"] + s["gated"] + s["excluded"] == len(ALL_COMMANDS) == s["total"]
    assert s["total"] >= 169  # 2018 block adds ~60 commands on top of 91


def test_2018_block_commands_present_in_help():
    from app.selfbot.panel import help_pages_texts
    from app.selfbot.commands import ALL_COMMANDS
    text = " ".join(help_pages_texts(True)).lower()
    for trigger in ("age", "sinfo", "typing", "untyping", "unmute all", "repin", "delmychat", "clean bots"):
        assert trigger in text, trigger

def test_2019_commands_findable_and_classified():
    from app.selfbot.commands import ALL_COMMANDS, find_command
    triggers = ["quick", "del", "Music", "Whois", "savefont", "downs",
                "enemylist", "clean enemylist", "delquick", "setenemy", "gpid", "myid"]
    for t in triggers:
        cmd = find_command(t)
        assert cmd is not None, t
    # completeness: every catalogue entry findable on its first trigger
    for c in ALL_COMMANDS:
        assert find_command(c.triggers[0]) is not None, c.id


def test_help_pages_cover_2019_commands():
    from app.selfbot.panel import help_pages_texts
    text = " ".join(help_pages_texts(True)).lower()
    for trigger in ("quick", "del", "enemylist", "savefont", "downs", "stime", "scan",
                    "stextfa", "setfa", "tag", "quicklist", "typingall on", "pokerall on"):
        assert trigger in text, trigger


def test_verify_lists_2019_commands():
    """2019-era commands are listed in the verify report via help pages (full list)."""
    from app.selfbot.runner import SelfbotRunner
    from app.selfbot.panel import help_pages_texts
    r = SelfbotRunner(group="", fa=True)
    out = r._verify_catalogue()
    assert "299" in out or "کل:" in out  # catalogue total is shown
    text = " ".join(help_pages_texts(True)).lower()
    for trigger in ("quick", "downs", "enemylist", "stime", "scan", "savefont", "enemy"):
        assert trigger in text, trigger


def test_help_keyboard_navigation_consistency():
    from app.selfbot.panel import help_keyboard, HELP_PAGES, help_page
    kb = help_keyboard(1)
    r0 = kb[0]
    texts = [b.text for b in r0]
    assert not any("⬅️" in t for t in texts)  # no prev on page 1
    kb_last = help_keyboard(HELP_PAGES)
    r_last = kb_last[0]
    assert any("⬅️" in b.text for b in r_last)
    assert not any("➡️" in b.text for b in r_last)

