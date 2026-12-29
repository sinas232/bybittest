# 📊 گزارش تست‌ها

## وضعیت کلی

- **تعداد تست‌ها:** ۵۴
- **موفق:** ۵۴
- **ناموفق:** ۰

## محیط تست

- تست‌ها **موک‌شده** هستند (Mocked) — هرگز به تلگرام یا حساب‌های واقعی دسترسی ندارند.
- همه تست‌ها بدون نیاز به `BOT_TOKEN` واقعی و بدون `TELEGRAM_API_ID`/`HASH` اجرا می‌شوند.

## فایل‌های تست

| فایل | تست‌جا | توضیح |
|---|---|---|
| `tests/conftest.py` | fixture | پیکربندی محیطی + دیتابیس موقتی |
| `tests/test_config_security.py` | ۷ | پیکربندی، احراز هویت، رمزنگاری، نرخ محدودیت |
| `tests/test_discovery.py` | ۴ | کاتالوگ، استخراج، seed |
| `tests/test_extraction.py` | ۴ | استخراج متون، رسانه، تکیه‌ها |
| `tests/test_testing_engine.py` | ۶ | موتور تست — SAFE/APPROVAL/NEVER_AUTO |
| `tests/test_menus.py` | ۴ | ساخت درخت منو |
| `tests/test_exports.py` | ۵ | خروجی‌ها — JSON/HTML/CSV/ZIP (بدون رمز) |
| `tests/test_archive_and_db.py` | ۴ | CRUD، آمار، نسخه‌ها |
| `tests/test_bot_helpers.py` | ۴ | متن‌های بخش‌ها، صفحه‌بندی |
| `tests/test_mtproto.py` | ۷ | کلاینت MTProto، کرونشیت، لغو — همه بدون شبکه |
| `tests/test_bot_integration.py` | ۴ | ادغام واقعی در dispatcher — احراز هویت، منو، Rate Limit |

## پاکسازی روان

- همهٔ تست‌ها با `asyncio_mode = auto` اجرا می‌شوند (pytest-asyncio).
- fixture دیتابیس موقت (`isolated_db`) حافظهٔ test اختصاصی ایجاد می‌کند.
- پیکربندی محیطی را به‌صورت monkeypatch تغییر می‌دهد — بدون side effects.

## دستورات تست

```bash
# تست کامل
.venv/bin/python -m pytest tests/ -q

# تست اتصال ربات فقط (فاینال به‌جای ادغام)
.venv/bin/python -m pytest tests/test_bot_integration.py -v

# تست یک فایل
.venv/bin/python -m pytest tests/test_exports.py -v
```

## توضیح

- **هیچ تستی به تلگرام متصل نمی‌شود.**
- ربات با **هیچ token واقعی** اجرا نمی‌شود.
- تست‌ها می‌توانند CI شوند اما هرگز به‌عنوان تأییدکنندهٔ واقعیِ اتصال تلگرام.

## گرفتن گزارش نهایی

```
54 passed
```

## این تست‌ها چه چیزی را ثابت نمی‌کنند

- **تست‌های ضد تأخیر (live) نیستند.**
- **جزئیات عملیاتی اتصال MTProto تأیید نمی‌شوند.**
- **دستورات کاتالوگ نباید به‌عنوان تست‌شده ثبت شوند — آنها DOCUMENTED هستند.**
