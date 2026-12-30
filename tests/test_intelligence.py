"""Local model output is evidence-grounded and cannot bypass safety policy."""
from types import SimpleNamespace

from app.analyzer.intelligence import IntelligenceEngine


def _engine(**overrides):
    values = dict(
        semantic_analysis_enabled=True,
        semantic_model_provider="ollama",
        semantic_model_url="http://127.0.0.1:11434",
        semantic_model_name="local-test",
        semantic_model_timeout=1,
        semantic_confidence_threshold=0.7,
        semantic_allow_remote_endpoint=False,
    )
    values.update(overrides)
    return IntelligenceEngine(SimpleNamespace(**values))


def test_grounded_safe_model_scenario_is_accepted():
    engine = _engine()
    result = engine._validate({
        "feature_id": "calculator", "feature_name": "ماشین حساب",
        "purpose": "calculate expressions", "page_type": "toggle",
        "activation_state": "enabled", "risk": "safe", "confidence": 0.95,
        "input_kind": "text", "test_input": "2+2*3",
        "expected_observation": "8", "requires_context": [],
        "evidence_quotes": ["ماشین حساب"], "skip_reason": "",
    }, "راهنمای ماشین حساب")
    assert result.input_kind == "text"
    assert result.test_input == "2+2*3"


def test_executable_safe_test_clears_contradictory_skip_reason():
    engine = _engine()
    result = engine._validate({
        "feature_id": "calculator", "feature_name": "Calculator",
        "purpose": "calculate", "page_type": "menu",
        "activation_state": "enabled", "risk": "safe", "confidence": 0.95,
        "input_kind": "text", "test_input": "2+2*3",
        "expected_observation": "8", "requires_context": [],
        "evidence_quotes": ["ماشین حساب"],
        "skip_reason": "No additional test needed",
    }, "ماشین حساب")
    assert result.test_input == "2+2*3"
    assert result.skip_reason == ""


def test_known_safe_feature_repairs_small_model_none_response():
    engine = _engine()
    result = engine._validate({
        "feature_id": "calculator_menu", "feature_name": "Calculator",
        "purpose": "calculate", "page_type": "settings",
        "activation_state": "enabled", "risk": "safe", "confidence": 0.95,
        "input_kind": "none", "test_input": "None applicable",
        "expected_observation": "button enabled", "requires_context": [],
        "evidence_quotes": ["ماشین حساب"],
        "skip_reason": "testing impossible",
    }, "ماشین حساب و محاسبات ریاضی")
    assert result.input_kind == "text"
    assert result.test_input == "2+2*3"
    assert "8" in result.expected_observation
    assert result.skip_reason == ""


def test_model_cannot_authorize_dangerous_or_ungrounded_test():
    engine = _engine()
    result = engine._validate({
        "risk": "safe", "confidence": 0.99, "input_kind": "text",
        "test_input": "join https://t.me/example",
        "evidence_quotes": ["not present"],
    }, "تنظیمات")
    assert result.input_kind == "none"
    assert result.test_input == ""
    assert result.skip_reason


def test_remote_model_endpoint_is_denied_by_default():
    engine = _engine(semantic_model_url="https://models.example.com")
    assert engine._endpoint_allowed() is False


def test_loopback_ssh_tunnel_endpoint_is_allowed():
    engine = _engine(semantic_model_url="http://127.0.0.1:11435")
    assert engine._endpoint_allowed() is True
