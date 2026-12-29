"""Curated command catalogue, built ONLY from public documentation.

Source: @AroxSelf channel (public) — command reference posts of the
AroxSelf self-bot. Everything here is marked DOCUMENTED, not verified by
live execution. Nothing is fabricated: commands that we could not find in
the public channel are NOT listed.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class CatalogueEntry:
    name: str
    syntax: str
    persian_description: str
    english_description: str
    category: str
    safety_class: str = "REQUIRES_APPROVAL"  # SAFE | REQUIRES_APPROVAL | DESTRUCTIVE | SPAM | UNSUPPORTED
    arguments: list = field(default_factory=list)
    evidence: str = "https://t.me/AroxSelf/696"
    source_post_id: str = "696"


# Safety classes:
#   SAFE              — read-only / informational, no state change
#   REQUIRES_APPROVAL — changes the user's account / bot configuration
#   DESTRUCTIVE       — deletes/overwrites data (never auto-tested)
#   SPAM              — mass/channel-wide actions (never auto-tested)
#   UNSUPPORTED       — cannot be safely automated
ENTRIES: list[CatalogueEntry] = [
    CatalogueEntry("Getjoins", "Getjoins", "دریافت عضویت ها", "Fetch joins", "Information", "SAFE"),
    CatalogueEntry("Getlefts", "Getlefts", "دریافت خروج ها", "Fetch leaves", "Information", "SAFE"),
    CatalogueEntry("RANDNUM", "RANDNUM<min>-<max>", "عدد تصادفی", "Random number", "Information", "SAFE",
                   [{"name": "range", "required": True, "description": "مانند 100-200"}]),
    CatalogueEntry("searchmusic", "searchmusic <Query>", "جست و جو اهنگ", "Search music", "Media", "SAFE",
                   [{"name": "query", "required": True, "description": "نام اهنگ"}]),
    CatalogueEntry("Gmusic", "Gmusic", "دریافت اهنگ", "Download music", "Media", "REQUIRES_APPROVAL"),
    CatalogueEntry("ENSTRDAY", "ENSTRDAY", "هفته جاری (انگلیسی)", "Current week (EN)", "Information", "SAFE"),
    CatalogueEntry("FASTRDAY", "FASTRDAY", "هفته جاری (فارسی)", "Current week (FA)", "Information", "SAFE"),
    CatalogueEntry("ENSTRMONTH", "ENSTRMONTH", "ماه جاری (انگلیسی)", "Current month (EN)", "Information", "SAFE"),
    CatalogueEntry("FASTRMONTH", "FASTRMONTH", "ماه جاری (فارسی)", "Current month (FA)", "Information", "SAFE"),
    CatalogueEntry("ENDAY", "ENDAY", "روز (انگلیسی)", "Day (EN)", "Information", "SAFE"),
    CatalogueEntry("FADAY", "FADAY", "روز (فارسی)", "Day (FA)", "Information", "SAFE"),
    CatalogueEntry("ENYEAR", "ENYEAR", "سال (انگلیسی)", "Year (EN)", "Information", "SAFE"),
    CatalogueEntry("FAYEAR", "FAYEAR", "سال (فارسی)", "Year (FA)", "Information", "SAFE"),
    CatalogueEntry("ENDATE", "ENDATE", "تاریخ (انگلیسی)", "Date (EN)", "Information", "SAFE"),
    CatalogueEntry("FADATE", "FADATE", "تاریخ (فارسی)", "Date (FA)", "Information", "SAFE"),
    CatalogueEntry("ENtime", "ENtime", "زمان (انگلیسی)", "Time (EN)", "Information", "SAFE"),
    CatalogueEntry("FAtime", "FAtime", "زمان (فارسی)", "Time (FA)", "Information", "SAFE"),
    CatalogueEntry("ENTIME", "ENTIME", "زمان (انگلیسی، فرمت کامل)", "Full time (EN)", "Information", "SAFE"),
    CatalogueEntry("FATIME", "FATIME", "زمان (فارسی، فرمت کامل)", "Full time (FA)", "Information", "SAFE"),
    CatalogueEntry("ENSEC", "ENSEC", "ثانیه (انگلیسی)", "Seconds (EN)", "Information", "SAFE"),
    CatalogueEntry("FASEC", "FASEC", "ثانیه (فارسی)", "Seconds (FA)", "Information", "SAFE"),
    CatalogueEntry("ENMIN", "ENMIN", "دقیقه (انگلیسی)", "Minutes (EN)", "Information", "SAFE"),
    CatalogueEntry("FAMIN", "FAMIN", "دقیقه (فارسی)", "Minutes (FA)", "Information", "SAFE"),
    CatalogueEntry("ENHOUR", "ENHOUR", "ساعت (انگلیسی)", "Hours (EN)", "Information", "SAFE"),
    CatalogueEntry("FAHOUR", "FAHOUR", "ساعت (فارسی)", "Hours (FA)", "Information", "SAFE"),
    CatalogueEntry("set tsave realm", "set tsave realm", "تنظیم ذخیره زمان‌دار ریلم", "Set scheduled real-time save", "Automation", "REQUIRES_APPROVAL"),
    CatalogueEntry("set saveprofile realm", "set saveprofile realm", "تنظیم ذخیره پروفایل ریلم", "Set scheduled profile save", "Automation", "REQUIRES_APPROVAL"),
    CatalogueEntry("set save realm", "set save realm", "تنظیم ذخیره ریلم", "Set realm save", "Automation", "REQUIRES_APPROVAL"),
    CatalogueEntry("set savepv realm", "set savepv realm", "تنظیم ذخیره پیوی ریلم", "Set scheduled profile save (PV)", "Automation", "REQUIRES_APPROVAL"),
    CatalogueEntry("set savedelete realm", "set savedelete realm", "تنظیم ذخیره حذف ریلم", "Set delete-save realm", "Automation", "DESTRUCTIVE"),
    CatalogueEntry("set saveedit realm", "set saveedit realm", "تنظیم ذخیره ویرایش ریلم", "Set edit-save realm", "Automation", "REQUIRES_APPROVAL"),
    CatalogueEntry("set antilogin realm", "set antilogin realm", "تنظیم انتی لاگین ریلم", "Set antilogin realm", "Account", "REQUIRES_APPROVAL"),
    CatalogueEntry("set forcejoinsave realm", "set forcejoinsave realm", "تنظیم ذخیره عضویت اجباری", "Set forcejoin save realm", "Group", "REQUIRES_APPROVAL"),
    CatalogueEntry("set trmode realm", "set trmode realm", "تنظیم حالت ترجمه ریلم", "Set translate mode realm", "Automation", "REQUIRES_APPROVAL"),
    CatalogueEntry("Newtitle", "Newtitle", "عنوان جدید", "New title", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("Deltitle", "Deltitle", "حذف عنوان", "Delete title", "Profile", "DESTRUCTIVE"),
    CatalogueEntry("Titles", "Titles", "عنوان ها", "List titles", "Profile", "SAFE"),
    CatalogueEntry("Clean Titles", "Clean Titles", "پاکسازی عنوان ها", "Clean titles", "Profile", "DESTRUCTIVE"),
    CatalogueEntry("Title On-Off", "Title On-Off", "عنوان روشن-خاموش", "Title on-off", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("Emojiall On-Off", "Emojiall On-Off", "تنظیم همگانی ایموجی", "Emoji on-off", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("Boldall On-Off", "Boldall On-Off", "تنظیم همگانی بولد", "Bold on-off", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("italicall On-Off", "italicall On-Off", "تنظیم همگانی ایتالیک", "Italic on-off", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("strikeall On-Off", "strikeall On-Off", "تنظیم همگانی استرایک", "Strikethrough on-off", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("codeall On-Off", "codeall On-Off", "تنظیم همگانی کد", "Code on-off", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("underlineall On-Off", "underlineall On-Off", "تنظیم همگانی آندرلاین", "Underline on-off", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("mentionall On-Off", "mentionall On-Off", "تنظیم همگانی امنشن", "Mention on-off", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("fontenall On-Off", "fontenall On-Off", "تنظیم همگانی فونت", "Font on-off", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("fontfaall On-Off", "fontfaall On-Off", "تنظیم همگانی فونت فارسی", "Persian font on-off", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("tagall On-Off", "tagall On-Off", "تنظیم همگانی تگ", "Tag on-off", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("signall On-Off", "signall On-Off", "تنظیم همگانی امضا", "Signature on-off", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("spoilerall On-Off", "spoilerall On-Off", "تنظیم همگانی اسپویلر", "Spoiler on-off", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("setreaction", "setreaction", "تنظیم واکنش", "Set reaction", "Messages", "REQUIRES_APPROVAL",
                   [{"name": "emoji", "required": True, "description": "ایموجی واکنش"}]),
    CatalogueEntry("delreaction", "delreaction", "حذف واکنش", "Delete reaction", "Messages", "REQUIRES_APPROVAL"),
    CatalogueEntry("setreactionall", "setreactionall", "تنظیم واکنش همگانی", "Set all reactions", "Messages", "DESTRUCTIVE"),
    CatalogueEntry("delreactionall", "delreactionall", "حذف واکنش همگانی", "Delete all reactions", "Messages", "DESTRUCTIVE"),
    CatalogueEntry("set 24h", "set 24h", "تنظیم ساعت 24 ساعته", "24-hour format", "Information", "REQUIRES_APPROVAL"),
    CatalogueEntry("setforcejoin", "setforcejoin", "تنظیم عضویت اجباری", "Set forced join", "Group", "REQUIRES_APPROVAL"),
    CatalogueEntry("forcejoin", "forcejoin On-Off", "عضویت اجباری روشن-خاموش", "Forced join on-off", "Group", "REQUIRES_APPROVAL"),
    CatalogueEntry("setforcejoinchat", "setforcejoinchat", "تنظیم چت عضویت اجباری", "Set forced join chat", "Group", "REQUIRES_APPROVAL"),
    CatalogueEntry("setforcejointimer", "setforcejointimer", "تنظیم زمان عضویت اجباری", "Set forced join timer", "Group", "REQUIRES_APPROVAL"),
    CatalogueEntry("setforcejoinsleep", "setforcejoinsleep", "تنظیم عضویت اجباری آرام", "Set forced join sleep", "Group", "REQUIRES_APPROVAL"),
    CatalogueEntry("forcejoinsave", "forcejoinsave On-Off", "ذخیره عضویت اجباری روشن-خاموش", "Forced join save on-off", "Group", "REQUIRES_APPROVAL"),
    CatalogueEntry("forcejoinsleep", "forcejoinsleep On-Off", "عضویت اجباری آرام روشن-خاموش", "Forced join sleep on-off", "Group", "REQUIRES_APPROVAL"),
    CatalogueEntry("id", "id", "شناسه", "ID", "Information", "SAFE"),
    CatalogueEntry("setremoji", "setremoji", "تنظیم واکنش", "Set emoji", "Profile", "REQUIRES_APPROVAL"),
    CatalogueEntry("attack", "attack", "شمارش", "Counting", "Automation", "REQUIRES_APPROVAL",
                   [{"name": "target", "required": True, "description": "هدف شمارش"}],
                   "https://t.me/AroxSelf/696", "696"),
]


def get_catalogue_entries() -> list[CatalogueEntry]:
    return list(ENTRIES)


def catalogue_as_records():
    """Convert to discovery CommandRecord-like dicts for seeding the DB."""
    from app.discovery.extractor import CommandRecord
    records = []
    for e in ENTRIES:
        records.append(CommandRecord(
            name=e.name,
            syntax=e.syntax,
            persian_description=e.persian_description,
            english_description=e.english_description,
            category=e.category,
            evidence=e.evidence,
            source_post_id=e.source_post_id,
            arguments=e.arguments,
        ))
    return records
