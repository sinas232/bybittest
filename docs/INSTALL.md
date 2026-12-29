# 📘 راهنمای نصب

> همهٔ دستورات به‌صورت `bash` و در محیط لینوکس/اتوکودش اجرا می‌شوند.

## پیش‌نیازها

| مورد | نسخه |
|---|---|
| Python | ۳.۱۱+ (۳.۱۲+ پیشنهادی) |
| pip | نسخه جدید |
| Docker | ۲۲+ (اختیاری) |
| PostgreSQL | ۱۴+ (اختیاری؛ پیش‌فرض SQLite) |
| Git | آخرین نسخه |

## گزینه A — توسعه محلی (نوت‌بوک)

```bash
git clone <repo-url> bybittest
cd bybittest
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# ویرایش .env:
#   BOT_TOKEN — توکن ربات مدیریت (از @BotFather)
#   ADMIN_ID — شماره شناسه عددی شما در تلگرام
#   SESSION_SECRET — زنجیره تصادفی منحصر به فرد (تولید شده زیر)
#   TELEGRAM_API_ID / TELEGRAM_API_HASH / TELEGRAM_PHONE — برای بخش MTProto
#   DATABASE_URL — پیش‌فرض SQLite؛ برای تولید:
#     postgresql+psycopg2://user:pass@host:5432/telegram_manager

python -m app.cli migrate
python -m app.cli seed
python -m app.cli run
```

تولید SESSION_SECRET:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

## گزینه B — داکر (توصیه شده برای تولید)

```bash
cp .env.example .env
# ویرایش .env
docker compose up -d --build
docker compose logs -f app
```

پایگاه دادهٔ PostgreSQL در همان شبکهٔ داکر با نام `postgres` قرار می‌گیرد.
پایگاه داده و لاگ‌ها در فولدرهای نام‌دار `app_data`/`app_logs`/`pg_data` نگه‌داری می‌شوند.

## گزینه C — نصب روی Ubuntu 24.04 با systemd

```bash
sudo bash scripts/install.sh
# سپس ویرایش .env در /opt/telegram-manager
sudo systemctl start telegram-manager
sudo systemctl enable telegram-manager
sudo journalctl -u telegram-manager -f
```

جزئیات در [UBUNTU_INSTALL.md](UBUNTU_INSTALL.md).

## گزینه D — API داخلی اختیاری (FastAPI)

```bash
# در .env:
API_ENABLED=true
API_HOST=127.0.0.1
API_PORT=8080

# اجرا:
uvicorn app.api.main:app --host 127.0.0.1 --port 8080
```

⚠️ فقط در localhost و با دیوار آتش محدود؛ هرگز بدون روکش در اینترنت عمومی.

## بررسی سلامت

```bash
python -m app.cli db-info     # وضعیت دیتابیس
python -m app.cli seed        # پر کردن کاتالوگ (فقط مستندات عمومی)
python -m app.cli monitor     # وضعیت تک‌ملک
```

## اتصال حساب MTProto (ویزارد ترمینال)

```bash
python -m app.cli connect
# یا
python -m app.cli connect +980000000000
```

این ویزارد به‌صورت تعاملی اجرا می‌شود؛ کد ورود و رمز عبور دو مرحله‌ای خصوصی بوده و در هیچ لاگ یا خروجی ثبت نمی‌شوند.

**تأیید:**

- کد ورود → فقط از ترمینال وارد شده و فقط در حافظه نگه‌داری می‌شوند.
- رمز عبور ۲FA → فقط با `getpass` وارد می‌شود؛ هرگز در دیتابیس ذخیره نمی‌شود.
- نشستٔ متصل → به‌صورت رمزشده (Fernet) در دیتابیس ذخیره می‌شود.

## لغو نصب

```bash
# حذف سرویس
sudo systemctl disable --now telegram-manager
sudo rm /etc/systemd/system/telegram-manager.service
sudo systemctl daemon-reload

# حذف داکر
docker compose down -v
```
