"""Panel builder — Persian, glass-styled inline menus (the "Linear + Inline" surface).

Faithful to the reference architecture (https://github.com/MhdiTaheri/TelegramSelf):
  * Linear = NewMessage command handlers (the runner).
  * Inline = interactive inline-keyboard menus (hub, help, approval) that
    the SAME MTProto account sends/edits — with glass-style buttons
    (primary / success / danger — bg_primary, bg_success, bg_danger).

The help section is a paginated 4-page menu (like the reference). All pages
cover the full AroxSelf catalogue: basic, time, info, profile, group,
messages, automation, account and excluded sections.
"""
from __future__ import annotations

# ---------------------------------------------------------------------------
# texts
# ---------------------------------------------------------------------------

_BANNER = "🕸️ <b>پانل AROX SELF</b>\n<i>— همان ربات آروکس سلف · روی همین حساب · روی همین گروه —</i>"


def panel_text(fa: bool = True) -> str:
    from app.selfbot.commands import stats
    s = stats()
    if not fa:
        return (
            "🕸 <b>AROX SELF — Panel</b>\n"
            "<i>Same account · same group</i>\n\n"
            "📊 <b>Status</b>\n"
            f"  ✅ Safe commands: {s['safe']}\n"
            f"  🛡 Gated (approval): {s['gated']}\n"
            f"  ⛔ Excluded: {s['excluded']}\n\n"
            "👇 Pick a section or run a command in the group."
        )
    return (
        _BANNER + "\n\n"
        "📊 <b>وضعیت</b>\n"
        f"  ✅ دستورات ایمن: {s['safe']}\n"
        f"  🛡 دستورات پوینده (تأیید دستی): {s['gated']}\n"
        f"  ⛔ دستورات حذف‌شده: {s['excluded']}\n\n"
        "👇 یک بخش انتخاب کنید یا دستور را در گروه تایپ کنید."
    )


def _help_pages_fa() -> list[str]:
    return [
        # page 1 — basic + time + info
        "<b>📖 راهنما — صفحه ۱ از ۴</b>\n"
        "━━ <b>بخش اول · پایه و زمان</b> ━━\n"
        "• <code>ping</code> — 🏓 پاسخ پنگ\n"
        "• <code>panel</code> / <code>پنل</code> — نمایش پنل\n"
        "• <code>help</code> / <code>راهنما</code> — نمایش راهنما\n"
        "• <code>id</code> — نمایش شناسه خود\n\n"
        "━━ <b>بخش دوم · زمان و تاریخ</b> ━━\n"
        "• <code>ENtime</code>/<code>FAtime</code> — 🕒 زمان فعلی\n"
        "• <code>ENTIME</code>/<code>FATIME</code> — 🕐 زمان کامل\n"
        "• <code>ENSEC</code>/<code>FASEC</code> — ⏳ ثانیه\n"
        "• <code>ENMIN</code>/<code>FAMIN</code> — ⏳ دقیقه\n"
        "• <code>ENHOUR</code>/<code>FAHOUR</code> — ⏳ ساعت\n"
        "• <code>ENSTRDAY</code>/<code>FASTRDAY</code> — 📅 هفتهٔ جاری\n"
        "• <code>ENSTRMONTH</code>/<code>FASTRMONTH</code> — 📅 ماه جاری\n"
        "• <code>ENYEAR</code>/<code>FAYEAR</code> — 📅 سال جاری\n"
        "• <code>ENDATE</code>/<code>FADATE</code> — 📅 تاریخ\n"
        "• <code>ENDAY</code>/<code>FADAY</code> — 📅 روز\n"
        "• <code>set 24h</code> — 🔄 قالب ۲۴/۱۲ ساعته\n\n"
        "━━ <b>بخش سوم · اطلاعات</b> ━━\n"
        "• <code>RANDNUM&lt;min&gt;-&lt;max&gt;</code> — 🎲 عدد رندوم\n"
        "• <code>getjoins</code> — 👥 آخرین عضویت‌ها\n"
        "• <code>getlefts</code> — 👋 آخرین خروج‌ها\n"
        "• <code>convertdate &lt;تاریخ&gt;</code> — 📅 تبدیل تاریخ جلالی هجری\n"
        "• <code>MyProfile</code> — 👤 نمایش پروفایل خود\n"
        "• <code>calc &lt;عبارت&gt;</code> — 🧮 محاسبهٔ عبارت ریاضی\n"
        "• <code>mychats</code> — 💬 لیست چت‌های حساب",
        # page 2 — profile + group + messages
        "<b>📖 راهنما — صفحه ۲ از ۴</b>\n"
        "━━ <b>بخش چهارم · پروفایل</b> ━━\n"
        "• <code>Newtitle &lt;متن&gt;</code> — ✏️ عنوان پروفایل (تأیید دستی)\n"
        "• <code>Clean Profile</code> — 🧹 پاکسازی بیو (تأیید دستی)\n"
        "• <code>Deltitle</code> — 🗑️ حذف عنوان (تأیید دستی)\n"
        "• <code>Titles</code> — 📋 لیست عناوین (تأیید دستی)\n"
        "• <code>Clean Titles</code> — 🧹 پاکسازی عناوین (تأیید دستی)\n"
        "• <code>Title On-Off</code> — 🔄 روشن/خاموش عنوان (تأیید دستی)\n"
        "• <code>Emojiall On-Off</code> — 😶 روشن/خاموش ایموجی (تأیید دستی)\n"
        "• <code>Boldall On-Off</code> — 🔤 روشن/خاموش بولد (تأیید دستی)\n"
        "• <code>italicall On-Off</code> — 🔤 روشن/خاموش ایتالیک (تأیید دستی)\n"
        "• <code>strikeall On-Off</code> — 🔤 روشن/خاموش استرایک (تأیید دستی)\n"
        "• <code>codeall On-Off</code> — 🔤 روشن/خاموش کد (تأیید دستی)\n"
        "• <code>underlineall On-Off</code> — 🔤 روشن/خاموش آندرلاین (تأیید دستی)\n"
        "• <code>mentionall On-Off</code> — 🔤 روشن/خاموش امنشن (تأیید دستی)\n"
        "• <code>fontenall On-Off</code> — 🔤 روشن/خاموش فونت (تأیید دستی)\n"
        "• <code>fontfaall On-Off</code> — 🔤 روشن/خاموش فونت فارسی (تأیید دستی)\n"
        "• <code>tagall On-Off</code> — 🏷️ روشن/خاموش تگ (تأیید دستی)\n"
        "• <code>signall On-Off</code> — ✍️ روشن/خاموش امضا (تأیید دستی)\n"
        "• <code>spoilerall On-Off</code> — 🎭 روشن/خاموش اسپویلر (تأیید دستی)\n\n"
        "━━ <b>بخش پنجم · گروه</b> ━━\n"
        "• <code>lockgroup</code> — 🔒 قفل گروه (فقط ادمین؛ تأیید دستی)\n"
        "• <code>unlockgroup</code> — 🔓 بازگشایی گروه (فقط ادمین؛ تأیید دستی)\n"
        "• <code>forcejoin On-Off</code> — 🔗 عضویت اجباری (تأیید دستی)\n"
        "• <code>setforcejoin &lt;متن&gt;</code> — 🔗 تنظیم عضویت اجباری (تأیید دستی)\n"
        "• <code>setforcejoinchat &lt;آیدی&gt;</code> — 🔗 تنظیم چت عضویت (تأیید دستی)\n"
        "• <code>setforcejointimer &lt;زمان&gt;</code> — 🔗 تنظیم زمان (تأیید دستی)\n"
        "• <code>setforcejoinsleep</code> — 🔗 عضویت اجباری آرام (تأیید دستی)\n"
        "• <code>forcejoinsave On-Off</code> — 💾 ذخیره عضویت (تأیید دستی)\n"
        "• <code>forcejoinsleep On-Off</code> — 😴 عضویت آرام (تأیید دستی)\n\n"
        "━━ <b>پیام‌ها</b> ━━\n"
        "• <code>wsay &lt;متن&gt;</code> — 🗣️ ارسال متن در گروه (تأیید دستی)\n"
        "• <code>setreaction</code> / <code>delreaction</code> — 👍 تنظیم/حذف واکنش (تأیید دستی)\n"
        "• <code>setreactionall</code> / <code>delreactionall</code> — 🤯 واکنش همگانی (تأیید دستی؛ بسیار خطرناک)\n"
        "• <code>setremoji</code> — 😶 تنظیم ایموجی (تأیید دستی)\n\n"
        "━━ <b>بخش هشتم · حساب و خروج (۱۴۰۲+)</b> ━━\n"
        "• <code>leave</code> — 🚪 خروج از گروه (تأیید دستی)\n"
        "• <code>setusername &lt;نام&gt;</code> — 🏷️ تنظیم نام کاربری (تأیید دستی)\n"
        "• <code>status off</code> — 🔕 پاکسازی وضعیت ایموجی (تأیید دستی)\n"
        "• <code>status on</code> / <code>newstatus</code> / <code>delstatus</code> / <code>statuses</code> / <code>clean statuses</code> / <code>setstatus</code> — 🟢 وضعیت‌های پرمیوم (تأیید دستی — فقط مستند)\n"
        "• <code>sfootball</code> — ⚽ وضعیت لیگ فوتبال (تأیید دستی — فقط مستند؛ سرویس خارجی)\n"
        "• <code>OcrFa</code> — 🔤 خواندن متن فارسی از تصویر (تأیید دستی — فقط مستند؛ OCR)\n"
        "• <code>buser</code> — 👤 بکاپ پروفایل کاربر (تأیید دستی — فقط مستند)\n"
        "• <code>sgif</code> — 🎬 تبدیل به گیف (تأیید دستی — فقط مستند)\n"
        "• <code>امار</code> — 📊 امار (تأیید دستی — فقط مستند)",
        # page 3 — automation + account
        "<b>📖 راهنما — صفحه ۳ از ۴</b>\n"
        "━━ <b>بخش ششم · اتوماسیون</b> ━━\n"
        "• <code>set tsave &lt;realm&gt;</code> — 🕒 ذخیره زمان‌دار (تأیید دستی)\n"
        "• <code>set saveprofile &lt;realm&gt;</code> — 👤 ذخیره پروفایل (تأیید دستی)\n"
        "• <code>set save &lt;realm&gt;</code> — 💾 ذخیره (تأیید دستی)\n"
        "• <code>set savepv &lt;realm&gt;</code> — 💾 ذخیره پیوی (تأیید دستی)\n"
        "• <code>set savedelete &lt;realm&gt;</code> — 🗑️ ذخیره حذف (تأیید دستی؛ خطرناک)\n"
        "• <code>set saveedit &lt;realm&gt;</code> — ✏️ ذخیره ویرایش (تأیید دستی)\n"
        "• <code>set forcejoinsave &lt;realm&gt;</code> — 💾 ذخیره عضویت اجباری (تأیید دستی)\n"
        "• <code>set trmode &lt;realm&gt;</code> — 🌐 حالت ترجمه (تأیید دستی)\n\n"
        "━━ <b>بخش هفتم · حساب</b> ━━\n"
        "• <code>set antilogin &lt;realm&gt;</code> — 🔐 انتی لاگین (تأیید دستی؛ خطرناک)\n\n"
        "<b>⚠</b> این دستورات هنوز در این نسخه پیاده‌سازی نشده‌اند؛ تأیید شما ثبت می‌شود\n"
        "اما هیچ عمل واقعی روی حساب یا گروه اجرا نخواهد شد.",
        # page 4 — excluded + safety
        "<b>📖 راهنما — صفحه ۴ از ۴</b>\n"
        "━━ <b>بخش هشتم · حذف‌شده — هرگز اجرا نمی‌شوند</b> ━━\n"
        "• <code>attack</code> — 💥 حمله (حذف‌شده)\n"
        "• <code>Autoaccept on-off</code> — ✅ تأیید خودکار (حذف‌شده؛ خطرناک)\n"
        "• <code>getreport</code> — 📋 دریافت ریپورت (حذف‌شده؛ غیرقابل تأیید)\n"
        "• <code>getjoinrequests</code> — 📋 دریافت لیست درخواست (حذف‌شده)\n"
        "• <code>Pmeme</code> — 🖼️ میم فارسی (سرویس خارجی)\n"
        "• <code>sedit</code> — ✏️ ویرایش (حذف‌شده)\n"
        "• <code>sreplace</code> — 🔄 جایگزین (حذف‌شده)\n"
        "• <code>delprofile</code> — 🗑️ حذف پروفایل (حذف‌شده)\n"
        "• <code>Gtweet</code> — 🐦 توییت (سرویس خارجی)\n"
        "• <code>Gmusic</code> — 🎵 اهنگ (سرویس خارجی)\n"
        "• <code>searchmusic</code> — 🔎 جست‌و‌جو اهنگ (سرویس خارجی)\n"
        "• <code>copycontent</code> — 📋 کپی محتوای کانال بسته (حذف‌شده؛ نقض حریم محتوا)\n\n"
        "━━ <b>قوانین</b> ━━\n"
        "۱. دستور <b>آمن</b> خودکار اجرا می‌شود؛ <b>پوینده</b> فقط با تأیید صریح شما\n"
        "۲. همه پاسخ‌ها در <b>گروه مجاز</b> همان حساب ارسال می‌شوند\n"
        "۳. <b>هیچ دستور</b> خارج از لیست مجاز و پوینده هرگز اجرا نمی‌شود\n"
        "۴. ریسپکاوی و Rate-limit را دور نمی‌زنیم",
    ]


def _help_pages_en() -> list[str]:
    return [
        "<b>📖 Help — page 1 of 4</b>\n"
        "━━ <b>Basic &amp; Time</b> ━━\n"
        "• <code>ping</code> — 🏓 pong\n• <code>panel</code>/<code>پنل</code> — show panel\n"
        "• <code>help</code>/<code>راهنما</code> — show help\n• <code>id</code> — own id\n\n"
        "━━ <b>Time &amp; Date</b> ━━\n"
        "• <code>ENtime</code>/<code>FAtime</code> — 🕒 time\n• <code>ENTIME</code>/<code>FATIME</code> — 🕐 full datetime\n"
        "• <code>ENSEC</code>/<code>FASEC</code> — ⏳ seconds\n• <code>ENMIN</code>/<code>FAMIN</code> — ⏳ minutes\n"
        "• <code>ENHOUR</code>/<code>FAHOUR</code> — ⏳ hours\n• <code>ENSTRDAY</code>/<code>FASTRDAY</code> — 📅 week\n"
        "• <code>ENSTRMONTH</code>/<code>FASTRMONTH</code> — 📅 month\n• <code>ENYEAR</code>/<code>FAYEAR</code> — 📅 year\n"
        "• <code>ENDATE</code>/<code>FADATE</code> — 📅 date\n• <code>ENDAY</code>/<code>FADAY</code> — 📅 day\n"
        "• <code>set 24h</code> — 🔄 toggle 24h/12h\n\n"
        "━━ <b>Info</b> ━━\n"
        "• <code>RANDNUM&lt;min&gt;-&lt;max&gt;</code> — 🎲 random number\n• <code>getjoins</code> — 👥 recent joins\n"
        "• <code>getlefts</code> — 👋 recent leaves\n• <code>convertdate &lt;date&gt;</code> — 📅 Jalali conversion\n"
        "• <code>MyProfile</code> — 👤 my profile",
        "<b>📖 Help — page 2 of 4</b>\n"
        "━━ <b>Profile</b> ━━\n"
        "• <code>Newtitle &lt;text&gt;</code> — ✏️ title (approval)\n• <code>Clean Profile</code> — 🧹 wipe bio (approval)\n"
        "• <code>Deltitle</code>/<code>Titles</code>/<code>Clean Titles</code>\n"
        "• <code>Title On-Off</code>, <code>Emojiall On-Off</code>, <code>Boldall On-Off</code>,\n"
        "  <code>italicall On-Off</code>, <code>strikeall On-Off</code>, <code>codeall On-Off</code>,\n"
        "  <code>underlineall On-Off</code>, <code>mentionall On-Off</code>, <code>fontenall On-Off</code>,\n"
        "  <code>fontfaall On-Off</code>, <code>tagall On-Off</code>, <code>signall On-Off</code>,\n"
        "  <code>spoilerall On-Off</code>\n\n"
        "━━ <b>Group</b> ━━\n"
        "• <code>lockgroup</code> — 🔒 lock group (admin, approval)\n• <code>unlockgroup</code> — 🔓 unlock group (admin, approval)\n"
        "• <code>forcejoin On-Off</code>, <code>setforcejoin &lt;text&gt;</code>, <code>setforcejoinchat &lt;id&gt;</code>,\n"
        "  <code>setforcejointimer &lt;time&gt;</code>, <code>setforcejoinsleep</code>, <code>forcejoinsave On-Off</code>,\n"
        "  <code>forcejoinsleep On-Off</code>\n\n"
        "━━ <b>Messages</b> ━━\n"
        "• <code>wsay &lt;text&gt;</code> — 🗣️ send text in group (approval)\n"
        "• <code>setreaction</code>/<code>delreaction</code> — 👍 reaction (approval)\n"
        "• <code>setreactionall</code>/<code>delreactionall</code> — 🤯 all reactions (approval; dangerous)\n"
        "• <code>setremoji</code> — 😶 emoji (approval)",
        "<b>📖 Help — page 3 of 4</b>\n"
        "━━ <b>Automation</b> ━━\n"
        "• <code>set tsave &lt;realm&gt;</code> — 🕒 timed save (approval)\n"
        "• <code>set saveprofile &lt;realm&gt;</code> — 👤 profile save (approval)\n"
        "• <code>set save &lt;realm&gt;</code> — 💾 save (approval)\n"
        "• <code>set savepv &lt;realm&gt;</code> — 💾 PV save (approval)\n"
        "• <code>set savedelete &lt;realm&gt;</code> — 🗑️ delete save (approval; dangerous)\n"
        "• <code>set saveedit &lt;realm&gt;</code> — ✏️ edit save (approval)\n"
        "• <code>set forcejoinsave &lt;realm&gt;</code> — 💾 forcejoin save (approval)\n"
        "• <code>set trmode &lt;realm&gt;</code> — 🌐 translate mode (approval)\n\n"
        "━━ <b>Account</b> ━━\n"
        "• <code>set antilogin &lt;realm&gt;</code> — 🔐 antilogin (approval; dangerous)\n\n"
        "<b>⚠</b> Not implemented in this version — approval is logged but no change occurs.",
        "<b>📖 Help — page 4 of 4</b>\n"
        "━━ <b>Excluded — never run</b> ━━\n"
        "• <code>attack</code> — 💥 attack\n• <code>Autoaccept on-off</code> — ✅ auto-accept\n"
        "• <code>getreport</code> — 📋 report\n• <code>getjoinrequests</code> — 📋 join requests\n"
        "• <code>Pmeme</code> — 🖼️ meme\n• <code>sedit</code> — ✏️ edit\n• <code>sreplace</code> — 🔄 replace\n"
        "• <code>delprofile</code> — 🗑️ delete profile\n• <code>Gtweet</code> — 🐦 tweet\n"
        "• <code>Gmusic</code> — 🎵 music\n• <code>searchmusic</code> — 🔎 search music\n\n"
        "━━ <b>Rules</b> ━━\n"
        "1. SAFE commands run automatically; GATED only with your explicit approval\n"
        "2. All responses are sent to the authorized group via the same account\n"
        "3. No command outside SAFE/GATED is ever executed\n"
        "4. Flood-wait/rate limits are respected, never bypassed",
    ]


HELP_PAGES = 4


def help_pages_texts(fa: bool = True) -> list[str]:
    return _help_pages_fa() if fa else _help_pages_en()


def help_page(page: int, fa: bool = True) -> str:
    pages = help_pages_texts(fa)
    return pages[page - 1] if 1 <= page <= len(pages) else pages[0]


# ---------------------------------------------------------------------------
# keyboards (glass-style)
# ---------------------------------------------------------------------------

def _glass(buttons):
    return buttons


def panel_keyboard():
    """Hub keyboard — glass-style buttons (primary/danger)."""
    try:
        from telethon import Button
        return [
            [Button.inline("❓ راهنما", b"help", style="primary"),
             Button.inline("📌 پروفایل", b"hub:profile")],
            [Button.inline("🔒 قفل گروه", b"hub:lock", style="danger"),
             Button.inline("🕒 زمان", b"hub:time")],
            [Button.inline("📊 آمار", b"hub:stats"),
             Button.inline("⛔ حذف‌شده", b"hub:excluded")],
            [Button.inline("🧪 آزمایش همهٔ ایمن", b"hub:test", style="primary"),
             Button.inline("✅ بررسی کامل", b"hub:verify")],
            [Button.inline("📌 بستن", b"hub:close", style="danger")],
        ]
    except Exception:
        return None


def help_keyboard(page: int = 1, fa: bool = True):
    """Paginated help keyboard with Back to hub."""
    try:
        from telethon import Button
        labels = ["۱", "۲", "۳", "۴"]
        btns = []
        for i in range(1, HELP_PAGES + 1):
            style = "primary" if i == page else None
            mark = {"۱": "Ⅰ", "۲": "Ⅱ", "۳": "Ⅲ", "۴": "Ⅳ"}[labels[i - 1]]
            btns.append(Button.inline(f"صفحهٔ {mark}", f"help_{i}".encode(), style=style))
        return [
            btns,
            [Button.inline("« بازگشت به پنل", b"back")],
        ]
    except Exception:
        return None


def approval_keyboard(cmd_id: str):
    """Approval keyboard — success/danger glass buttons."""
    try:
        from telethon import Button
        return [
            [
                Button.inline("✅ تأیید و اجرا", f"approve:{cmd_id}".encode(), style="success"),
                Button.inline("⛔ لغو", f"cancel:{cmd_id}".encode(), style="danger"),
            ]
        ]
    except Exception:
        return None


def gated_notice(cmd_name: str) -> str:
    return (
        f"🛡 <b>{cmd_name}</b> — این دستور روی حساب یا گروه شما اثر می‌گذارد.\n"
        "تأیید صریح لازم است. این دستور هرگز خودکار اجرا نمی‌شود."
    )


def excluded_notice() -> str:
    return (
        "⛔ <b>دستورات حذف‌شده</b>\n"
        "این دستورات حمله/تحریف/سرویس خارجی هستند و هرگز اجرا نمی‌شوند.\n"
        "جزئیات در مستند ردگیری (reverse engineering)."
    )
