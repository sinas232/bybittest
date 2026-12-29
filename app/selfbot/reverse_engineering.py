"""Reverse-engineering data — what the Arox Self bot actually is.

Source: @AroxSelf public channel, Users Guide (post 696, ~26 command groups,
2022). Everything here is a best-effort documentation — it is not executed
against the real bot.

Key observations (documented):
  - AroxSelf is a paid "selfbot" service (سلف) — users rent a selfbot that
    runs in *their own* Telegram account with commands that modify the
    account's profile/messages/groups.
  - It advertises affiliate invite links (ارسال لینک هدایت).
  - It offers an "ENnection/affiliate" system (لینک شما).
  - Pricing/expiry notifications (انقضا) — the service is paid and timed.
  - Known features (documented, not verified):
      - Auto-accept join requests (خطرناک — حذف شده)
      - Panel/training: ping, help, all commands
      - Secret-admin commands: getjoin/getleft, RANDNUM, Time commands,
        profiles, titles, reactions, forcejoin, realm-save, etc.
  - Attack/enemy-mode features are advertised by the channel and are NOT
    implemented here (they are harassment-like features and are rejected).
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class AroxCommandSpec:
    number: int
    name: str
    persian: str
    syntax: str
    description: str          # Persian description
    implementation: str       # "implemented_safe" | "gated" | "excluded"
    notes: str = ""


# 26 numbered groups from the guide (posts 672-690, December 2022)
AROXHISTORY: list[AroxCommandSpec] = [
    AroxCommandSpec(1, "wsay", "وسی؟", "wsay", "نوشتن/ارسال پیام همگانی", "excluded",
                    "ارسال پیام همگانی — حذف‌شده؛ تحریف‌آفرینانه"),
    AroxCommandSpec(2, "Clean Profile", "پاکسازی پروفایل", "Clean Profile", "پاکسازی پروفایل", "excluded",
                    "حذف‌وپاکسازی پروفایل — حذف‌شده"),
    AroxCommandSpec(3, "getjoinrequests", "دریافت لیست درخواست", "getjoinrequests",
                    "دریافت لیست درخواست‌های عضویت ناشناس", "excluded",
                    "تأیید ناشناس — حذف‌شده"),
    AroxCommandSpec(4, "Pmeme", "پرشین میم", "Pmeme", "دریافت میم Persian", "excluded",
                    "سرویس خارجی — غیرقابل اجرا"),
    AroxCommandSpec(5, "MyProfile / CopyProfile", "پروفایل من", "MyProfile / CopyProfile",
                    "نمایش/کپی پروفایل", "excluded", "پروفایل دیگران — حذف‌شده"),
    AroxCommandSpec(6, "getreport", "دریافت ریپورت", "getreport", "دریافت گزارش کاربر", "excluded",
                    "گزارش دیگران — حذف‌شده"),
    AroxCommandSpec(7, "AntiFlood", "آنتی فود", "AntiFlood On-Off / Antifloodwarn On-Off / Skipsleepwarn",
                    "کنترل‌های جلوگیری از فود", "gated", "کنترل‌های گروه — حذف/تأیید دستی"),
    AroxCommandSpec(8, "?", "16", "(متن/آهنگ)", "کدام دستور است", "excluded",
                    "مشخص نشده — حذف‌شده"),
    AroxCommandSpec(9, "searchmusic", "جست و جو اهنگ", "searchmusic",
                    "جست‌و‌جوی موسیقی", "excluded",
                    "سرویس خارجی — غیرقابل اجرا"),
    AroxCommandSpec(10, "Autoaccept", "تأیید خودکار", "Autoaccept on-off",
                    "تأیید خودکار درخواست عضویت", "excluded",
                    "تأیید ناشناس — حذف‌شده"),
    AroxCommandSpec(11, "sedit", "ویرایش", "sedit",
                    "ویرایش پروفایل", "excluded", "ویرایش پروفایل — حذف‌شده"),
    AroxCommandSpec(12, "sreplace", "جایگزین", "sreplace",
                    "جایگزینی متن", "excluded", "جایگزینی — حذف‌شده"),
    AroxCommandSpec(13, "delprofile", "حذف پروفایل", "delprofile", "حذف پروفایل", "excluded",
                    "حذف پروفایل — حذف‌شده"),
    AroxCommandSpec(14, "convertdate", "تبدیل تاریخ", "convertdate", "تبدیل تاریخ میلادی به جلالی", "excluded",
                    "نیازمند کتابخانه جلالی — حذف‌شده"),
    AroxCommandSpec(15, "Gtweet", "دریافت توییت", "Gtweet", "دریافت توییت", "excluded",
                    "سرویس خارجی — غیرقابل اجرا"),
    AroxCommandSpec(16, "?", "20", "(متن)", "کدام دستور است", "excluded",
                    "مشخص نشده — حذف‌شده"),
    AroxCommandSpec(17, "Getjoins / Getlefts", "دریافت عضویت ها/خروج ها", "Getjoins / Getlefts",
                    "آخرین عضویت/خروج (پس از شروع سرویس)", "implemented_safe",
                    "تاریخچهٔ قدیمی دردسترس نیست؛ فقط رویدادهای زنده"),
    AroxCommandSpec(18, "RANDNUM", "عدد تصادفی", "RANDNUM<min>-<max>",
                    "عدد تصادفی در بازه", "implemented_safe", ""),
    AroxCommandSpec(19, "Gmusic", "دریافت اهنگ", "Gmusic", "دریافت اهنگ", "excluded",
                    "سرویس خارجی — غیرقابل اجرا"),
    AroxCommandSpec(20, "Time commands", "زمان و تاریخ",
                    "ENSTRDAY/FASTRDAY/ENSTRMONTH/FASTRMONTH/ENDAY/FADAY/ENYEAR/FAYEAR/ENDATE/FADATE/ENtime/FAtime/ENTIME/FATIME/ENSEC/FASEC/ENMIN/FAMIN/ENHOUR/FAHOUR",
                    "نمایش زمان/تاریخ در قالب انگلیسی/فارسی", "implemented_safe", ""),
    AroxCommandSpec(21, "Realm commands", "ریلم",
                    "set tsave realm / set saveprofile realm / set save realm / set savepv realm / set savedelete realm / set saveedit realm / set antilogin realm / set forcejoinsave realm / set trmode realm",
                    "ذخیره/تنظیمات ریلم", "gated", "تغییر تنظیمات ریلم — تأیید دستی"),
    AroxCommandSpec(22, "Titles", "عنوان",
                    "Newtitle / Deltitle / Titles / Clean Titles / Title On-Off",
                    "عنوان پروفایل", "gated", "تغییر عنوان پروفایل — تأیید دستی"),
    AroxCommandSpec(23, "Formatting", "قالب",
                    "Emojiall/Boldall/italicall/strikeall/codeall/underlineall/mentionall/fontenall/fontfaall/tagall/signall/spoilerall On-Off",
                    "قالب‌بندی پیام‌ها", "gated", "تغییر تنظیمات پروفایل — تأیید دستی"),
    AroxCommandSpec(24, "Reactions", "واکنش",
                    "setreaction / delreaction / setreactionall / delreactionall",
                    "تنظیم/حذف واکنش", "gated", "تغییر واکنش‌های حساب — تأیید دستی"),
    AroxCommandSpec(25, "set 24h", "ساعت ۲۴ ساعته", "set 24h",
                    "تغییر میان ساعت ۲۴/۱۲ ساعته", "implemented_safe",
                    "تغییر در حافظه فقط; وضعیت مود در حافظه"),
    AroxCommandSpec(26, "Forcejoin", "عضویت اجباری",
                    "setforcejoin / forcejoin On-Off / setforcejoinchat / setforcejointimer / setforcejoinsleep / forcejoinsave On-Off / forcejoinsleep On-Off",
                    "تنظیمات ضد-نیچر عضویت اجباری", "gated",
                    "تغییر تنظیمات گروه — تأیید دستی"),
]


# Known branded behavior from the guide (date 2022, 12.7.x)
KNOWN_BEHAVIORS = [
    ("ENtime / FAtime", "زمان جاری؛ فارسسی/انگلیسی (نمایش)"),
    ("ENTIME / FATIME", "تاریخ+زمان کامل"),
    ("RANDNUM100-200", "مثال مشخص: «عدد تصادفی شما RANDNUM100-200 است»"),
    ("Title On-Off", "عنوان روشن-خاموش"),
    ("set 24h", "تغییر میان ساعت ۲۴ و ۱۲ ساعته"),
    ("Forcejoin", "گزارش عضویت اجباری؛ از کانال @SelfExpireBot (گزارش نشده)"),
]

# Found in the channel but NOT in the guide (not documented):
UNKNOWN_BEHAVIORS = [
    "getjoinrequests — تأیید ناشناس (بر اساس کد SOURCE)",
    "Autoaccept — تأیید خودکار درخواست‌های ناشناس",
    "attack / enemy mode — توصیف‌شده در تغییرات اما مشخص نشده",
    "getreport — حذف‌شده؛ نمی‌دانیم با چه منبعی",
]


def grouped_by_implementation() -> dict:
    """Group the guide commands by how they are implemented here."""
    groups = {"implemented_safe": [], "gated": [], "excluded": []}
    for spec in AROXHISTORY:
        groups[spec.implementation].append(spec)
    return groups


def panel_layout() -> dict:
    """Describe the panel layout (buttons/sections) like AroxSelf users guide."""
    return {
        "title": "آروکس سلف — Paneل",
        "sections": [
            "قیمت / Buy",
            "پشتیبانی / Support",
            "لینک شما / Your invite link",
            "احراز هویت / Authentication",
            "قابلیت‌های کاربردی / Useful features",
            "Getting API ID & API HASH",
        ],
        "branding": "AroxSelf",
        "branding_tag": "سلف — AroxSelf",
    }
