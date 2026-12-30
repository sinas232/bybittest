# 🔬 Arox Live Inspector
## کنترل حساب تلگرام، تست ربات میدلاینِ متصل و استخراج شواهد واقعی

این پروژه **خودِ ربات میدلاین یا یک کپی محلی از Arox نیست**. معماری درست پروژه این است:

```text
مدیر ──Bot API──> ربات مدیریت
                       │
                       │ نشست رمز‌شده MTProto
                       ▼
                حساب تلگرام شما  ──پیام دستور──> گروه آزمایش
                       │                         │
                       └──── ویرایش/پاسخ واقعیِ سلف‌بات Arox
                                      │
                                      ▼
                         ثبت متن، منو، دکمه، رسانه، زمان و تاریخچه
```

حساب تلگرام از قبل به سرویس سلف‌بات/میدلاین متصل است. Inspector فقط همان حساب را کنترل می‌کند، دستور را در گروه تعیین‌شده می‌فرستد و هر چیزی را که واقعاً دیده می‌شود ثبت می‌کند. در اجرای Bot API هیچ selfbot محلی دیگری نصب یا راه‌اندازی نمی‌شود.

## قابلیت‌های اصلی

- اتصال امن یک حساب مجاز با Telethon و نگهداری Session به‌صورت Fernet؛
- تعیین و راستی‌آزمایی گروه آزمایش با لینک، username یا chat id؛
- اسکن زنده تمام پست‌های قابل‌دسترسی `@AroxSelf` در بازهٔ ۲۰۱۶ تا ۲۰۲۶؛
- استخراج و به‌روزرسانی کاتالوگ دستورات از متن واقعی کانال؛
- ارسال یک دستور دقیق با همان حساب و مشاهدهٔ bounded آن؛
- ثبت تمام stateهای پیام (قبل/بعد از edit)، reply، پیام جدید، entity، keyboard، callback payload، style معنایی، ترتیب row/column، reaction و latency؛
- خزش stateful منوها با اولویت دکمه بازگشت، بازگردانی toggle و replay ریشه فقط به‌عنوان fallback؛
- دانلود فایل واقعی رسانه‌های پاسخ و تولید `AGENT_REPLICATION_SPEC.md` برای پیاده‌سازی توسط ایجنت؛
- تست ترتیبی خودکار فقط برای دستورات `SAFE` و بدون آرگومان؛
- تست تکی دستورات تغییردهنده فقط با اقدام صریح مدیر؛
- خروجی JSON/HTML/CSV/ZIP شامل runها، probeها، snapshotها و تاریخ کانال؛
- رابط مدیریت فارسی و محدود به Telegram numeric admin id.

> واقعیت مهم: دادهٔ ۲۰۱۶–۲۰۲۶ فقط وقتی «کامل و واقعی» است که دستور اسکن زنده با حساب دارای دسترسی اجرا شود. دادهٔ seed آفلاین صرفاً مرجع `DOCUMENTED` است و هرگز با `TESTED` یکی محسوب نمی‌شود.

## نصب سریع

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# این دستور .env موجود را پاک نمی‌کند:
test -e .env || cp .env.example .env
python -m app.cli setup
python -m app.cli doctor
```

> هرگز بعد از تنظیم سرور دوباره `cp .env.example .env` نزنید؛ این کار توکن‌ها، API ID و SESSION_SECRET موجود را پاک می‌کند. دستور `setup` مقادیر موجود را حفظ می‌کند.

در `.env` حداقل این متغیرها وجود خواهند داشت:

```dotenv
BOT_TOKEN=...
ADMIN_ID=123456789
TELEGRAM_API_ID=...
TELEGRAM_API_HASH=...
TELEGRAM_PHONE=+...
SESSION_SECRET=...
TARGET_CHANNEL_USERNAME=AroxSelf
```

کلید Fernet:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

سپس:

```bash
python -m app.cli migrate
python -m app.cli connect
python -m app.cli seed
python -m app.cli run
```

کد ورود و رمز دومرحله‌ای فقط در ترمینال امن وارد می‌شوند؛ ربات مدیریت آن‌ها را درخواست یا ذخیره نمی‌کند.

## گردش کار صحیح

### از Bot API

```text
/target https://t.me/+GROUP_INVITE   تعیین گروه قابل‌نوشتن که سلف‌بات روی حساب در آن پاسخ می‌دهد
/scan_channel                        خواندن زنده کانال فقط‌خواندنی @AroxSelf از 2016 تا 2026
/run panel                           تست یک دستور دقیق و ثبت نتیجه واقعی
/audit_safe                          تست خودکار فقط SAFEهای بدون آرگومان
/audit_status                        پیشرفت/نتیجه آخرین اجرا
/selfbot_panel                       alias برای مشاهده دستور واقعی panel
/export                              راهنمای خروجی
```

### از CLI

```bash
python -m app.cli target 'https://t.me/+GROUP_INVITE'
python -m app.cli channel-scan --channel AroxSelf --start-year 2016 --end-year 2026
python -m app.cli probe 'پنل'
python -m app.cli crawl-menus 'پنل' --max-depth 8 --max-states 250
python -m app.cli crawl-menus 'راهنما' --max-depth 10 --max-states 500
python -m app.cli audit-safe
# حسابرسی تک‌تک ردیف‌های کاتالوگ؛ UNKNOWN و تغییردهنده فقط با تأیید صریح:
python -m app.cli audit-catalogue --include-unknown --approve-state-changing
# اجرای یکپارچه: کانال → کل دستورات → تمام پاسخ‌های دارای دکمه → خروجی نهایی
python -m app.cli full-audit --include-unknown --approve-state-changing \
  --max-depth 20 --max-states-per-root 2000
python -m app.cli export zip
```

لینک خصوصی باعث join مخفیانه نمی‌شود. حساب باید قبلاً با Telegram عضو گروه شده باشد؛ Inspector فقط عضویت را راستی‌آزمایی می‌کند. **خود `https://t.me/AroxSelf` را هرگز به‌عنوان target ندهید**: آن کانال منبع مستندات و فقط‌خواندنی است. `target` باید گروه/سوپرگروهی باشد که حساب اجازه ارسال پیام دارد؛ نسخه جدید کانال را در این مرحله رد می‌کند.

## مدل تست و ایمنی

| نوع | اجرای گروهی خودکار | اجرای دستی |
|---|---:|---:|
| `SAFE` بدون آرگومان | بله، ترتیبی و rate-limited | بله |
| `SAFE` با آرگومان | خیر؛ آرگومان حدس زده نمی‌شود | بله |
| `REQUIRES_APPROVAL` | خیر | فقط اقدام صریح مدیر |
| `UNKNOWN` | خیر | فقط اقدام صریح مدیر |
| `DESTRUCTIVE` / `SPAM` / `UNSUPPORTED` | هرگز | در UI کاتالوگ مسدود؛ `/run` مسئولیت آگاهانه مدیر است |

برای جلوگیری از FloodWait، زمان مشاهده و فاصلهٔ دستورها قابل تنظیم است:

```dotenv
AUDIT_OBSERVE_SECONDS=8
AUDIT_POLL_INTERVAL=0.25
AUDIT_COMMAND_DELAY=3
CATALOGUE_OBSERVE_SECONDS=1.5
CATALOGUE_POLL_INTERVAL=0.10
CATALOGUE_COMMAND_DELAY=0.25
MENU_POLL_INTERVAL=0.05
MENU_ACTION_TIMEOUT=0.40
MENU_ACTION_DELAY=0.03
MENU_ROOT_TIMEOUT=5
MENU_FEATURE_TESTS_ENABLED=true
MENU_FEATURE_OBSERVE_SECONDS=2
# اختیاری: مدل Deep Learning محلی برای قابلیت‌های ناشناخته
SEMANTIC_ANALYSIS_ENABLED=false
SEMANTIC_MODEL_PROVIDER=ollama
SEMANTIC_MODEL_URL=http://127.0.0.1:11434
SEMANTIC_MODEL_NAME=
SEMANTIC_MODEL_KEEP_ALIVE=30m
SEMANTIC_MODEL_NUM_CTX=8192
SEMANTIC_MODEL_NUM_PREDICT=800
SEMANTIC_FAILURE_COOLDOWN=60
SEMANTIC_CONFIDENCE_THRESHOLD=0.70
SEMANTIC_ALLOW_REMOTE_ENDPOINT=false
# راه‌اندازی امن مدل روی سرور GPU جدا: docs/REMOTE_MODEL_SERVER.md
# اختیاری برای سناریوهای reply-based که رسانه واقعی لازم دارند:
AUDIT_FIXTURE_VIDEO=/absolute/path/test.mp4
AUDIT_FIXTURE_STICKER=/absolute/path/test.webp
```

## خروجی شواهد

`export_full.json` شامل این بخش‌هاست:

- `channel_publications`: پست‌های واقعی، تاریخ، متن، نسخه و لینک منبع؛
- `commands`: مستندات، safety class، نتیجه و پاسخ واقعی؛
- `audit_runs`: وضعیت، پیشرفت، موفق/ناموفق/skip؛
- `audit_probes`: متن دقیق دستور، message id، latency و همه snapshotها؛
- `messages`: آرشیو نرمال‌شده؛
- `targets`: گروه‌های آزمایش بدون هیچ credential.

Session، کد ورود، رمز 2FA، API hash و token در خروجی قرار نمی‌گیرند.

## تست توسعه

```bash
pytest -q
```

تست‌های repository آفلاین و mocked هستند؛ سبز بودن آن‌ها به معنی موفقیت تست زنده Telegram نیست. نتیجه زنده فقط با `AuditRun/AuditProbe` و snapshot واقعی ثبت می‌شود.

## ساختار مهم

```text
app/audit/service.py       موتور اسکن کانال و مشاهدهٔ پروب‌ها
app/mtproto/client.py      اتصال و Session رمز‌شده حساب
app/analyzer/extraction.py استخراج دقیق پیام/منو/رسانه/reaction
app/archive/response.py    آرشیو snapshotها
app/bot/main.py            Bot API مدیریتی
app/exports/exporter.py    خروجی جامع
```

کد قدیمی `app/selfbot/` تنها برای سازگاری تاریخی و کاتالوگ قبلی باقی مانده و توسط `python -m app.cli run` اجرا نمی‌شود. مسیر عملیاتی پروژه `app/audit/` است.

جزئیات مرحله‌به‌مرحله: [docs/LIVE_AUDIT_GUIDE.md](docs/LIVE_AUDIT_GUIDE.md)
