"""Context-aware command scenario planning."""
from types import SimpleNamespace

from app.audit.scenarios import automatic_policy_block, plan_command


def _command(syntax, description="", name="test", notes=""):
    return SimpleNamespace(
        original_syntax=syntax, command_key=syntax, name=name,
        persian_description=description, english_description="", notes=notes,
        category="Test",
    )


def test_concretizes_documented_arguments_and_on_off_variants():
    assert [s.command_text for s in plan_command(_command("RANDNUM<min>-<max>"))] == [
        "RANDNUM100-200"
    ]
    assert [s.command_text for s in plan_command(_command("forcejoin On-Off"))] == [
        "forcejoin on", "forcejoin off"
    ]
    assert plan_command(_command("Music TEXT"))[0].command_text == "Music Arox audit test"


def test_calculator_and_on_toggle_get_behaviour_inputs():
    calc = plan_command(_command("calc"))
    assert [s.command_text for s in calc] == ["calc 2+2*3"]

    bold = plan_command(_command("Boldall on", "فعال کردن بولد همه پیام‌ها"))
    assert bold[0].command_text == "Boldall on"
    assert any("font_style" in s.description for s in bold[1:])


def test_detects_reply_media_contexts():
    assert plan_command(_command("OcrFa", "خواندن متن فارسی از تصویر"))[0].reply_kind == "photo"
    assert plan_command(_command("stextfa", "تبدیل ویس به متن فارسی"))[0].reply_kind == "voice"
    assert plan_command(_command("enemy", "دشمن با ریپلی"))[0].reply_kind == "text"
    reaction = plan_command(_command("setreaction", "تنظیم واکنش"))[0]
    assert reaction.reply_kind == "text"
    assert reaction.command_text == "setreaction ❤️"


def test_approval_never_enables_dangerous_action_classes():
    assert automatic_policy_block(_command("forcejoin On-Off", "عضویت اجباری"))
    assert automatic_policy_block(_command("promote", "ارتقای عضو به ادمین"))
    assert automatic_policy_block(_command("buy", "purchase service"))
    assert not automatic_policy_block(_command("پنل", "نمایش پنل"))
