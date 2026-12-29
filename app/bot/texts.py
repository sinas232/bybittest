"""Persian (RTL) interface strings — used across the management bot."""
from __future__ import annotations

APP_NAME = "🤖 مرکز مدیریت استبیوت / میدلین"
APP_SUB = "Telegram Selfbot / Midline Management"

MAIN_MENU_TITLE = f"{APP_NAME}\n{APP_SUB}\n\nیک بخش را انتخاب کنید:"
UNAUTHORIZED = "⛔ شما دسترسی به این مرکز مدیریت را ندارید."
RATE_LIMITED = "⏳ خیلی سریع! لطفاً چند لحظه صبر کنید."

SECTIONS = [
    ("account_connection", "🔐 اتصال حساب"),
    ("account_status", "📊 وضعیت حساب"),
    ("bot_info", "🤖 اطلاعات ربات میدلین"),
    ("command_explorer", "🔍 کشف دستورات"),
    ("command_testing", "🧪 تست دستورات"),
    ("menu_explorer", "🌳 کشف منوها"),
    ("response_archive", "🗃 آرشیو پاسخ‌ها"),
    ("media_archive", "🖼 آرشیو رسانه‌ای"),
    ("analysis_reports", "📈 گزارش‌های تحلیل"),
    ("live_monitor", "👁 مانیتور زنده"),
    ("database_mgmt", "🗄 مدیریت دیتابیس"),
    ("export_center", "📤 مرکز خروجی‌ها"),
    ("system_settings", "⚙️ تنظیمات سیستم"),
    ("security", "🛡 امنیت و مدیران"),
    ("logs", "📜 لاگ‌ها"),
    ("history", "🕰 تاریخ کشف"),
    ("version_history", "📊 تاریخ نسخه‌ها"),
    ("help", "❓ راهنما"),
]

BUTTONS = {
    "back": "⬅️ بازگشت",
    "main": "🏠 منوی اصلی",
    "next": "بعدی ➡️",
    "prev": "⬅️ قبلی",
    "refresh": "🔄 تازه‌سازی",
    "approve": "✅ تأیید و اجرا",
    "cancel": "⛔ لغو",
}

SECTION_TITLES = {key: label for key, label in SECTIONS}

# Section bodies
S = {
    "account_connection": """🔐 <b>اتصال حساب</b>

اتصال حساب مجاز باید از طریق ترمینال و امن انجام شود (ویزارد ترمینالی).
اتصال مستقیم از طریق ربات توصیه نمی‌شود و کد ورود/رمز هرگز از طریق ربات ارسال نمی‌شود.

<b>وضعیت:</b> {status}

برای متصل شدن، ترمینال را باز کرده و دستور را اجرا کنید:
<code>python -m app.cli connect</code>

<b>شماره موبایل:</b> {phone}

⚠️ برای لغو/قطع اتصال با دستیار امن فراخوانی کنید.""",
    "account_status": """📊 <b>وضعیت حساب</b>

<b>وضعیت اتصال:</b> {status}
<b>حالت دومرحله‌ای (2FA):</b> {two_step}
<b>آخرین فعالیت:</b> {last_seen}

<b>نشست‌های ثبت‌شده:</b> {sessions}

{account}""",
    "bot_info": """🤖 <b>اطلاعات ربات میدلین</b>

<b>ربات هدف:</b> @{username}
<b>نام:</b> {title}
<b>تعداد دستورات:</b> {commands}
<b>دسته‌های موجود:</b> {categories}

⚠️ این اطلاعات از مستندات عمومی و استخراج‌شده از ربات ساخته شده است و ممکن است قدیمی باشد.""",
    "command_explorer": """🔍 <b>کشف دستورات</b>

<b>صفحه {page} / {total_pages}</b>

{list}

<i>دستورات با وضعیت DOCUMENTED به‌صورت مستندات عمومی نشان داده می‌شوند، نه تست‌شده.</i>""",
    "command_testing": """🧪 <b>تست دستورات</b>

<b>صفحه {page} / {total_pages}</b>

{list}

⚠️ دستورات DESTRUCTIVE/SPAM هرگز به‌صورت خودکار اجرا نمی‌شوند.
دستورات REQUIRES_APPROVAL فقط با تأیید صریح شما اجرا می‌شوند.""",
    "menu_explorer": """🌳 <b>کشف منوها</b>

{tree}

<i>این درخت از مشاهده واقعی ساختاربندی دکمه‌ها ساخته شده است.</i>""",
    "response_archive": """🗃 <b>آرشیو پاسخ‌ها</b>

<b>صفحه {page} / {total_pages}</b>

{list}""",
    "media_archive": """🖼 <b>آرشیو رسانه‌ای</b>

<b>صفحه {page} / {total_pages}</b>

{list}""",
    "analysis_reports": """📈 <b>گزارش‌های تحلیل</b>

<b>آمار:</b>
{stats}

<b>وضعیت تست:</b>
{status_breakdown}""",
    "live_monitor": """👁 <b>مانیتور زنده</b>

<b>وضعیت اتصال:</b> {account}
<b>نشست فعال:</b> {session}
<b>آخرین رویداد:</b> {event}
<b>نشست‌های ثبت‌شده:</b> {sessions}

<i>مانیتور فقط برای حساب مجاز و ربات هدف است.</i>""",
    "database_mgmt": """🗄 <b>مدیریت دیتابیس</b>

<b>نوع دیتابیس:</b> {database_type}
<b>آمار جدول:</b>
{stats}

<b>نسخه طرح (schema):</b> {version}""",
    "export_center": """📤 <b>مرکز خروجی‌ها</b>

<b>خروجی‌های موجود:</b>
{exports}

<b>تولید خروجی جدید:</b>""",
    "system_settings": """⚙️ <b>تنظیمات سیستم</b>

<b>سطح لاگ:</b> {log_level}
<b>محدودیت هر ثانیه:</b> {rate}
<b>مسیر داده:</b> {data_dir}
<b>ربات هدف:</b> @{target_bot}
<b>کانال مستندات:</b> @{target_channel}

<i>تنظیمات حساس در .env مدیریت می‌شوند و در ربات تغییر داده نمی‌شوند.</i>""",
    "security": """🛡 <b>امنیت و مدیران</b>

<b>مدیران فعال:</b> {admins}
<b>تعداد:</b> {count}

<b>فرمان‌ها:</b>
<code>/add_admin &lt;id&gt;</code> — افزودن مدیر
<code>/remove_admin &lt;id&gt;</code> — حذف مدیر (غیرفعال)

<b>یادآوری:</b> تنها شناسه عددی تلگرام معتبر است؛ نام کاربری به‌عنوان اصالت شناخته نمی‌شود.""",
    "logs": """📜 <b>لاگ‌ها</b>

{logs}""",
    "history": """🕰 <b>تاریخ کشف (۱۰ سال خط زمانی)</b>

<b>تعداد نشریات ثبت‌شده:</b> {publications}
<b>تعداد نسخه‌های نسخه‌دار:</b> {versions}
<b>دستورهای منجر به انتشار:</b> {commands}
<b>منابع مستند:</b> {sources}
<b>آخرین پست ثبت‌شده:</b> #{latest_post}

{timeline}

<i>همهٔ داده‌ها از دیتابیسٔ محلی حقیقت‌محور ساخته شده‌اند؛ هیچ‌چیزی بر اساس نماد فرض شده پر نشده‌است.</i>""",
    "version_history": """📊 <b>تاریخ نسخه‌ها</b>

<b>نسخه‌ها (از کانال رسمی آروکس سلف):</b>

{versions}

<i>فقط نسخه‌های منتشر شده توسط کانال نمایش داده می‌شود.</i>""",
    "help": """❓ <b>راهنما</b>

این مرکز برای سازگاری حساب مجاز و بررسی و تست دستورات ربات میدلین
به‌صورت مسئولانه و امن طراحی شده است.

<b>دستورات:</b>
/start — منوی اصلی
/help — راهنما
/status — وضعیت سیستم
/stats — آمار دیتابیس
/export — خروجی کامل
/seed — پر کردن کاتالوگ از مستندات عمومی
/monitor — مانیتور زنده
/admins — مدیران

<b>امنیت:</b> رمزها و سشن‌ها هرگز در لاگ‌ها یا خروجی‌ها ذخیره نمی‌شوند.""",
}

CONNECTION_STATUS_LABELS = {
    "revoked": "⛔ غیرفعال",
    "connected": "✅ متصل",
    "connecting": "🔄 در حال اتصال",
    "disconnected": "⛔ قطع شده",
    "not_connected": "⛔ متصل نیست",
    "not_authorized": "⛔ احراز هویت نشده",
}
