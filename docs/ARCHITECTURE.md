# 🏗 معماری

## دید کلی

```
┌──────────────────────────────────────────────────────────────┐
│                  مرکز مدیریت استبیوت / میدلین               │
│                                                              │
│  ┌──────────────────┐          ┌──────────────────────────┐  │
│  │  A. ربات مدیریتی │          │  B. حساب مجاز MTProto    │  │
│  │  (Bot API / aiogram)        │  (Telethon + StringSession) │  │
│  │  • ۱۶ بخش فارسی  │          │  • Fernet (رمزنگاری)     │  │
│  │  • احراز هویت    │          │  • اتصال ایمن            │  │
│  │  • محدودیت نرخ   │          │  • ویزارد ترمینال        │  │
│  │  • خروجی         │          │  • بازرسی فقط خواندنی     │  │
│  └────────┬─────────┘          └──────────────┬───────────┘  │
│           │                                  │              │
│  ┌────────┴───────────────────────────────────┴───────────┐  │
│  │                   دسترسی‌ها (SQLAlchemy)               │  │
│  │  SQLite (dev) / PostgreSQL (production)                │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
│  FastAPI (اختیاری، بدون ورودی از اینترنت)                   │
└──────────────────────────────────────────────────────────────┘
```

## سلسله‌مراتب لایه‌ها

1. **Bot** (`app/bot/`) — لایهٔ بالای رابط: ۱۶ بخش فارسی، دکمه‌ها، صفحه‌بندی، احراز هویت.
2. **Discovery** (`app/discovery/`) — استخراج دستورات از مستندات عمومی (بدون مجاز بیشتر از داده‌ها).
3. **Extraction** (`app/analyzer/`) — استخراج متن/دکمه/رسانه از پیام‌ها.
4. **Testing** (`app/testing/`) — موتور تست با حفاظت ایمنی.
5. **Menus** (`app/menus/`) — بازسازی درخت منو.
6. **Archive** (`app/archive/`) — آرشیو پاسخ‌ها.
7. **Exports** (`app/exports/`) — خروجی‌های JSON/HTML/CSV/ZIP (بدون رمزها).
8. **Monitoring** (`app/monitoring/`) — مانیتور زنده (فقط حساب مجاز).
9. **Database** (`app/database/`) — SQLAlchemy + Alembic.
10. **Security** (`app/security/`) — رمزنگاری، احراز هویت، محدودیت نرخ.
11. **MTProto** (`app/mtproto/`) — اتصال امن به حساب مجاز.
12. **CLI** (`app/cli/`) — خط فرمان.
13. **API** (`app/api/`) — FastAPI اختیاری (سلامت/وضعیت).

## جریان داده

```
مستندات عمومی (کانال @AroxSelf)
        │
        ▼
  discovery/catalogue.py  (فقط داده)
        │
        ▼
  discovery/collector.py  (seed)
        │
        ▼
  Commands (database)  ──▶  bot/command_explorer
                              │
                              ▼
                         testing/engine.py
                              │
                              ▼
                        command_tests (database)
```

## تصمیم‌های کلیدی

| تصمیم | توضیح |
|---|---|
| Bot API برای مدیریت | مستقل از MTProto، تغییرات اندک، ایمن |
| Telethon برای MTProto | اتصال ایمن به حساب مجاز |
| Fernet برای رمزنگاری | ایمن؛ کلید از SESSION_SECRET |
| SQLite default / PostgreSQL production | محیط مدیریت ساده |
| ۳ لایه احراز هویت | env + database + rate limit |
| بدون دستکاریِ محدودیت‌ها | رعایت الزام‌ها |

## نقاط انتزاعی

- `app.security.auth.is_authorized(uid, db)` — کل احراز هویت.
- `app.testing.engine.run_command_test(db, cmd, executor)` — اجرای کنترل‌شده.
- `app.discovery.collector.seed_database()` — پر کردن کاتالوگ.
- `app.exports.exporter.export_zip/json/html/csv(db)` — خروجی‌ها.
