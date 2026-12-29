# 🖥 نصب روی Ubuntu 24.04 (production)

این راهنما برای قرار دادن سیستم روی یک سرور Ubuntu 24.04 با systemd است.

## مرحله ۱ — ایجاد کاربر سرویس
```bash
sudo useradd --system --home /opt/telegram-manager --shell /usr/sbin/nologin telegram
```

## مرحله ۲ — دریافت پالس
```bash
sudo mkdir -p /opt/telegram-manager
sudo chown telegram:telegram /opt/telegram-manager
cd /opt/telegram-manager
git clone <repo-url> .
```

## مرحله ۳ — نصب پیش‌نیازها
```bash
sudo apt-get update
sudo apt-get install -y python3.12 python3.12-venv postgresql-client sqlite3
```

## مرحله ۴ — آماده‌سازی دیتابیس PostgreSQL
```bash
sudo -u postgres psql <<'SQL'
CREATE USER telegram_manager WITH PASSWORD 'change-me-in-production';
CREATE DATABASE telegram_manager OWNER telegram_manager;
GRANT ALL PRIVILEGES ON DATABASE telegram_manager TO telegram_manager;
SQL
```

بازگرداندن رمز: در production رمز را با یک عبارت تصادفی امن جایگزین کنید.

## مرحله ۵ — تنظیم `.env`
```bash
sudo -u telegram cp /opt/telegram-manager/.env.example /opt/telegram-manager/.env
sudo chown telegram:telegram /opt/telegram-manager/.env
sudo chmod 600 /opt/telegram-manager/.env
sudo -u telegram nano /opt/telegram-manager/.env
# مقدارهای زیر را جایگزین کنید:
#   BOT_TOKEN
#   ADMIN_ID
#   SESSION_SECRET
#   DATABASE_URL=postgresql+psycopg2://telegram_manager:<password>@127.0.0.1:5432/telegram_manager
```

## مرحله ۶ — ایجاد محیط مجازی و نصب
```bash
sudo -u telegram python3.12 -m venv /opt/telegram-manager/.venv
sudo -u telegram /opt/telegram-manager/.venv/bin/pip install --upgrade pip
sudo -u telegram /opt/telegram-manager/.venv/bin/pip install -r /opt/telegram-manager/requirements.txt
```

## مرحله ۷ — جداول و مهاجرت
```bash
sudo -u telegram bash -c 'cd /opt/telegram-manager && .venv/bin/python -m app.cli migrate'
sudo -u telegram bash -c 'cd /opt/telegram-manager && .venv/bin/python -m app.cli seed'
```

## مرحله ۸ — systemd سرویس
```bash
sudo cp /opt/telegram-manager/scripts/systemd/telegram-manager.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable telegram-manager
sudo systemctl start telegram-manager
sudo journalctl -u telegram-manager -f
```

## مرحله ۹ — مانیتورینگ
```bash
# بررسی وضعیت
sudo systemctl status telegram-manager

# لاگ‌های زنده
sudo journalctl -u telegram-manager -f

# آمار دیتابیس
sudo -u telegram /opt/telegram-manager/.venv/bin/python -m app.cli db-info
```

## ذخیره‌سازی و بک‌آپ

- دیتابیس در PostgreSQL با ابزارهای استاندارد بک‌آپ بگیرید.
- اسنپ‌شات باک‌آپ: `pg_dump telegram_manager > backup-$(date +%F).sql`
- لاگ‌ها از `/var/log` یا `journalctl` گرفته می‌شوند.

## به‌روزرسانی

```bash
cd /opt/telegram-manager
git pull
sudo -u telegram bash -c 'cd /opt/telegram-manager && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m app.cli migrate'
sudo systemctl restart telegram-manager
```
