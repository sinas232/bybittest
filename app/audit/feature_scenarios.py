"""Safe behavioural tests for capabilities enabled from observed menus.

A menu label or help page is documentation, not proof that a feature works.
These scenarios send harmless, deterministic inputs after a capability is
observed in its enabled state and preserve the resulting probe as evidence.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class FeatureScenario:
    feature_id: str
    input_text: str
    expected: str
    description: str


# First match wins. Keep specific rules before broad chat/search rules.
_RULES: tuple[tuple[str, str, str, str, str], ...] = (
    ("calculator", r"ماشین\s*حساب|محاسبات?|معادلات?|calculator|\bmath\b",
     "2+2*3", "a computed result equivalent to 8", "محاسبه قطعی و بی‌خطر"),
    ("crypto_price", r"ارز\s*دیجیتال|کریپتو|بیت.?کوین|crypto|bitcoin",
     "قیمت بیت کوین", "a Bitcoin price or a documented service error", "درخواست قیمت عمومی بیت‌کوین"),
    ("currency_price", r"قیمت ارز|نرخ ارز|دلار|currency|exchange rate",
     "قیمت دلار", "a currency quote or a documented service error", "درخواست عمومی نرخ دلار"),
    ("weather", r"آب.?و.?هوا|هواشناسی|weather",
     "هوا تهران", "weather information for Tehran or a documented service error", "درخواست آب‌وهوای تهران"),
    ("translation", r"ترجمه|مترجم|translate|translator",
     "Hello world", "translated text or a documented mode-specific result", "متن انگلیسی ثابت برای ترجمه"),
    ("dictionary", r"لغت|دیکشنری|معنی کلمه|dictionary",
     "معنی computer", "a definition/translation or a documented service error", "واژه عمومی برای آزمون فرهنگ لغت"),
    ("wikipedia", r"ویکی|دانشنامه|wikipedia",
     "ویکی پایتون", "a Python encyclopaedia result or a documented service error", "جستجوی دانشنامه‌ای عمومی"),
    ("date_time", r"ساعت|تاریخ|تقویم|date|time",
     "ساعت", "current time/date information", "درخواست زمان جاری"),
    ("font_style", r"فونت|بولد|ایتالیک|زیرخط|خط.?خورده|کد|اسپویلر|ایموجی|bold|italic|underline|strike|codeall|spoiler|emoji|font",
     "Arox Feature Test", "a visibly formatted or transformed message", "متن ثابت برای بررسی قالب‌بندی"),
    ("auto_reaction", r"ری.?اکشن|واکنش خودکار|auto.?react|reaction",
     "Arox reaction fixture", "a Telegram reaction on the fixture message", "پیام ثابت برای بررسی واکنش خودکار"),
    ("auto_reply", r"پاسخ خودکار|جواب خودکار|منشی|auto.?reply|chatbot|چت.?بات",
     "سلام، این یک تست قابلیت است", "an automatic reply or a documented no-match result", "پیام گفت‌وگوی بی‌خطر"),
    ("search", r"جستجو|سرچ|گوگل|search|google",
     "جستجو Python programming language", "search results or a documented service error", "جستجوی عمومی بدون داده شخصی"),
    ("qr", r"کیو.?آر|بارکد|qr.?code",
     "QR Arox audit test", "a QR image/media response", "داده ثابت برای ساخت QR"),
    ("text_transform", r"برعکس|وارونه|کوچک|بزرگ|replace|reverse|uppercase|lowercase",
     "Arox Feature Test 123", "a deterministic transformed text", "متن ثابت برای تبدیل متن"),
    ("ping", r"پینگ|سرعت پاسخ|ping",
     "ping", "latency/pong information", "آزمون بی‌خطر پاسخ‌گویی"),
)

# These can be described precisely, but cannot be safely/faithfully exercised
# by the same account in an unattended group audit.
_UNATTENDED_BLOCKS: tuple[tuple[str, str], ...] = (
    (r"خوش.?آمد|welcome|عضو جدید|join", "requires a real membership event"),
    (r"ضد لینک|anti.?link|قفل لینک", "requires a second account to send a real link"),
    (r"ضد اسپم|anti.?spam|flood", "would require generating abusive/flood traffic"),
    (r"بن|اخراج|kick|ban|block|ادمین|promote", "would alter another user's permissions"),
    (r"پروفایل|بیو|نام اکانت|profile|bio", "would mutate the account profile"),
    (r"تایپینگ|typing|recording|online|seen", "presence status is not reliably testable from the same account"),
    (r"خرید|پرداخت|اشتراک|buy|payment|invoice", "payment/purchase actions are never automated"),
    (r"ریپورت|حمله|attack|report", "dangerous action class is never automated"),
)


def plan_feature_scenario(corpus: str) -> tuple[FeatureScenario | None, str]:
    text = " ".join((corpus or "").split())
    for pattern, reason in _UNATTENDED_BLOCKS:
        if re.search(pattern, text, re.I):
            return None, reason
    for feature_id, pattern, input_text, expected, description in _RULES:
        if re.search(pattern, text, re.I):
            return FeatureScenario(feature_id, input_text, expected, description), ""
    return None, "no deterministic safe scenario could be derived from observed text"


def visible_toggle_state(snapshot: dict, row: int, column: int) -> bool | None:
    """Infer current state only from the exact visible toggle label.

    True means the feature is currently enabled. Labels that are merely
    descriptive are intentionally UNKNOWN rather than guessed.
    """
    buttons = (snapshot.get("keyboard") or {}).get("flat", [])
    button = next((b for b in buttons if int(b.get("row", 0)) == row and
                   int(b.get("column", 0)) == column), None)
    if not button:
        return None
    label = str(button.get("text", "")).strip().casefold()
    if re.search(r"❌|✖️|🔴|\boff\b|غیرفعال$|خاموش$|فعال\s*کردن|روشن\s*کردن", label, re.I):
        return False
    if re.search(r"✅|✔️|☑️|🟢|\bon\b|غیرفعال\s*کردن|خاموش\s*کردن|فعال$|روشن$", label, re.I):
        return True
    return None
