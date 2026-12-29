"""Behavioural scenarios derived from menu help and toggle evidence."""
from app.audit.feature_scenarios import plan_feature_scenario, visible_toggle_state


def _snapshot(label):
    return {"keyboard": {"flat": [{"row": 0, "column": 1, "text": label}]}}


def test_calculator_help_gets_real_math_input():
    scenario, reason = plan_feature_scenario(
        "ماشین حساب با فعال بودن این گزینه تمام معادلات و محاسبات ریاضی را جواب میدهد"
    )
    assert reason == ""
    assert scenario.feature_id == "calculator"
    assert scenario.input_text == "2+2*3"
    assert "8" in scenario.expected


def test_dangerous_or_multi_account_features_are_not_automated():
    scenario, reason = plan_feature_scenario("ضد لینک و بن خودکار کاربران")
    assert scenario is None
    assert "second account" in reason or "permissions" in reason


def test_exact_toggle_state_is_inferred_without_guessing():
    assert visible_toggle_state(_snapshot("✅ ماشین حساب روشن"), 0, 1) is True
    assert visible_toggle_state(_snapshot("❌ ماشین حساب خاموش"), 0, 1) is False
    assert visible_toggle_state(_snapshot("تنظیم ماشین حساب"), 0, 1) is None
