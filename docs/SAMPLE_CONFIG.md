# ⚙️ نمونه پیکربندی

نمونه کامل در `.env.example` (در ریشه پروژه) موجود است. این سند توضیحات پیکربندی را برمی‌گرداند.

## تنظیمات مورد نیاز

| متغیر | اجباری | توضیح |
|---|---|---|
| `BOT_TOKEN` | ✅ | توکن ربات مدیریت (از @BotFather) |
| `ADMIN_ID` | ✅ | شناسهٔ عددی تلگرام شما |
| `SESSION_SECRET` | ✅ | زنجیرهٔ تصادفی (تولیدشده با Fernet) |
| `TARGET_BOT_USERNAME` | در صورت وجود | نام کاربری ربات هدف (بدون @) |
| `TARGET_CHANNEL_USERNAME` | در صورت وجود | کانال مستندات (بدون @) |

## تنظیمات اختیاری (بخش MTProto)

| متغیر | اجباری | توضیح |
|---|---|---|
| `TELEGRAM_API_ID` | ✅برای MTProto | — |
| `TELEGRAM_API_HASH` | ✅ | — |
| `TELEGRAM_PHONE` | ✅ | فارمت بین‌المللی |

## تنظیمات پایگاه داده

| متغیر | اجباری | توضیح |
|---|---|---|
| `DATABASE_URL` | خیر (پیش‌فرض SQLite) | PostgreSQL برای production |

## تنظیمات برنامه

| متغیر | توضیح |
|---|---|
| `APP_DATA_DIR` | مسیر داده‌های نشست/خروجی |
| `LOG_LEVEL` | INFO / DEBUG |
| `RATE_LIMIT_CONTACTS` | محدودیت شناسایی در دقیقه (پیش‌فرض ۱۰) |
| `RATE_LIMIT_COMMANDS` | محدودیت دستور در دقیقه (پیش‌فرض ۳۰) |
| `API_ENABLED` | `true`/`false` |
| `API_HOST` | host FastAPI (پیش‌فرض 0.0.0.0) |
| `API_PORT` | پورت FastAPI (پیش‌فرض 8080) |

## تنظیمات پیش‌فرض (پیش‌فرض .env)

```dotenv
ADMIN_ID=
BOT_TOKEN=
SESSION_SECRET=
TARGET_BOT_USERNAME=AroxSelfBot
TARGET_CHANNEL_USERNAME=AroxSelf
APP_DATA_DIR=./data
LOG_LEVEL=INFO
RATE_LIMIT_CONTACTS=10
RATE_LIMIT_COMMANDS=30
```

## بخش تولید (production)

```dotenv
BOT_TOKEN=<token>
ADMIN_ID=<your-numeric-id>
EXTRA_ADMIN_IDS=<extra-ids-comma-separated>
SESSION_SECRET=<random-fernet-key>
DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/telegram_manager
APP_DATA_DIR=/var/lib/telegram-manager
LOG_LEVEL=INFO
RATE_LIMIT_CONTACTS=10
RATE_LIMIT_COMMANDS=30
API_ENABLED=false
```

## یادآوری‌های امنیتی
- هرگز `.env` را درمخزن ذخیره نکنید.
- هرگز مقدارهای حساس را در کد، لاگ‌ها یا خروجی‌ها ثبت نکنید.
- هرگاه کلید جدید `SESSION_SECRET` ایجاد کنید، نشست‌های قدیمی خراب می‌شوند — باید دوباره متصل شوید.
