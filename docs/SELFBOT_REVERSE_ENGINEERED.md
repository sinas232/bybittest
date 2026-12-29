# 🔍 مهندسی معکوس AroxSelf — پانل خود‌کار در گروه مجاز

> این سند، `aro x self` (کانال `@AroxSelf`) را از مستندات عمومی کانال (پست‌ها 616–623 و 681–698) بازطراحی می‌کند.
> **هیچ دستور پیش از این روی حساب زنده اجرا نشده است** — همهٔ دستورات مستند شده (`DOCUMENTED`) و هرگز اجرا واقعی نشده‌اند.
> این پروژه یک **سرویس کاربردی** است: رباتی که روی تأیید حساب خودم (نه Bot Token) اجرا می‌شود و فقط در گروه مجاز (گروه مجازی الذي يمتلك الأدمن = همین حساب) پاسخ می‌دهد.

---

## ۱. چیست AroxSelf؟

اطلاعات بازطراحی شده از کانال `@AroxSelf` (December 2022):

| مورد | توضیح |
|---|---|
| نوع | **سلف‌بات** — رباتی که روی **حساب خودت** (MTProto) اجرا می‌شود |
| هدف | تنظیم و کنترل حساب در گروه خودت (پروفایل، عنوان، واکنش، عضویت اجباری، قالب‌بندی) |
| مدل کسب‌وکار | سرویس پولی — با تاریخ انقضا + لینک هدایت افیلییت |
| چگالی | ۱۱–۱۳ دسته دستور + پنل فارسی |
| زمان‌بندی | وضعیت پروفایل و تاریخ/زمان با مود EN/FA |

**استنباط نهایی:** این یک سرویس سوم شخص نیست — یک **سلف‌بات** است که مستقیماً روی حساب مالک اجرا می‌شود. ربات نباید در واقعیت به عنوان یک ربات BotFather نمایش دهد؛ باید از همان حساب اختصاصی فارسی/Telegram کاربر استفاده شود.

---

## ۲. ساختار دستورات (به تفکیک)

### ۲.۱ دستورات ایمن (SAFE) — ۱۹ دستور — خودکار اجرا می‌شوند

| # | دستور | قالب | دسته | توضیح فارسی |
|---|---|---|---|---|
| 1 | `ping` | `ping` | Basic | 🏓 pong + زمان رفت و برگشت |
| 2 | `panel` / `پنل` | `panel` / `پنل` | Basic | نمایش پانل دستورات |
| 3 | `help` | `help` / `راهنما` | Basic | نمایش فهرست کامل دستورات |
| 4 | `id` | `id` | Info | نمایش شناسه کاربر |
| 5 | `RANDNUM<min>-<max>` | `RANDNUM100-200` | Info | `عدد تصادفی شما <num> است` |
| 6 | `Getjoins` | `getjoins` | Info | آخرین عضویت‌ها (فقط پس از شروع سرویس) |
| 7 | `Getlefts` | `getlefts` | Info | آخرین خروج‌ها (فقط پس از شروع سرویس) |
| 8 | `ENtime` | `ENtime` | Time | زمان (انگلیسی) |
| 9 | `FAtime` | `FAtime` | Time | زمان (فارسی) |
| 10 | `ENTIME / FATIME` | `ENTIME`/`FATIME` | Time | تاریخ و زمان کامل |
| 11 | `ENSEC / FASEC` | `ENSEC`/`FASEC` | Time | ثانیه |
| 12 | `ENMIN / FAMIN` | `ENMIN`/`FAMIN` | Time | دقیقه |
| 13 | `ENHOUR / FAHOUR` | `ENHOUR`/`FAHOUR` | Time | ساعت |
| 14 | `ENSTRDAY / FASTRDAY` | `ENSTRDAY`/`FASTRDAY` | Time | هفته جاری |
| 15 | `ENSTRMONTH / FASTRMONTH` | `ENSTRMONTH`/`FASTRMONTH` | Time | ماه جاری |
| 16 | `ENYEAR / FAYEAR` | `ENYEAR`/`FAYEAR` | Time | سال جاری |
| 17 | `ENDATE / FADATE` | `ENDATE`/`FADATE` | Time | تاریخ جاری |
| 18 | `ENDAY / FADAY` | `ENDAY`/`FADAY` | Time | روز (نام و شماره) |
| 19 | `set 24h` | `set 24h` | Time | تغییر میان ساعت ۲۴/۱۲ ساعته |

### ۲.۲ دستورات پوینده (GATED) — ۳۸ دستور — تأیید دستی لازم

| دسته | دستورات |
|---|---|
| عنوان پروفایل | `Newtitle`, `Deltitle`, `Titles`, `Clean Titles`, `Title On-Off` |
| قالب‌بندی پروفایل | `Emojiall On-Off`, `Boldall On-Off`, `italicall On-Off`, `strikeall On-Off`, `codeall On-Off`, `underlineall On-Off`, `mentionall On-Off`, `fontenall On-Off`, `fontfaall On-Off`, `tagall On-Off`, `signall On-Off`, `spoilerall On-Off` |
| واکنش | `setreaction`, `delreaction`, `setreactionall`, `delreactionall`, `setremoji` |
| عضویت اجباری | `setforcejoin`, `forcejoin On-Off`, `setforcejoinchat`, `setforcejointimer`, `setforcejoinsleep`, `forcejoinsave On-Off`, `forcejoinsleep On-Off` |
| ریلم | `set tsave realm`, `set saveprofile realm`, `set save realm`, `set savepv realm`, `set savedelete realm`, `set saveedit realm`, `set antilogin realm`, `set forcejoinsave realm`, `set trmode realm` |
| حساب/automation | `Clean Profile`, `antireakem`, `antilogin On-Off`, `forcejoin On-Off`, `Search affinity` |

**هر دستور پوینده با دکمهٔ «تأیید و اجرا» اجرا می‌شود؛ خودبه‌خود اجرا نمی‌شود.**

### ۲.۳ دستورات حذف‌شده (EXCLUDED) — ۱۳ دستور — هرگز اجرا نمی‌شوند

| دستور | دلیل حذف |
|---|---|
| `attack` | فرمان حمله/تحریک — حذف |
| `Autoaccept` | تأیید خودکار ناشناس — حذف |
| `wsay` | انتشار پیام همگانی — حذف |
| `getreport` | دریافت گزارش کاربر — حذف |
| `getjoinrequests` | تأیید ناشناس — حذف |
| `Pmeme` | سرویس خارجی — حذف |
| `searchmusic` | سرویس خارجی — حذف |
| `Gmusic` | سرویس خارجی — حذف |
| `Gtweet` | سرویس خارجی — حذف |
| `sedit`, `sreplace` | ویرایش پروفایل — حذف |
| `delprofile` | حذف پروفایل — حذف |
| `convertdate` | نیازمند کتابخانه جلالی — حذف |
| `Clean Profile` | حذف ناشناس — حذف |

---

## ۳. معماری اجرایی

```
┌───────────────────────────────────────────────────────────┐
│                    حساب MTProto (مجاز)                      │
│                                                           │
│   .env                ┌──────────────────┐                │
│   ├─ TELEGRAM_API_ID  │  Telethon client │                │
│   ├─ TELEGRAM_API_HASH│  (StringSession)  │                │
│   ├─ TELEGRAM_PHONE   │  ────────────────│                │
│   ├─ TARGET_GROUP     │  احراز هویت         │                │
│   └─ SESSION_SECRET   └────────┬────────┘                │
│                               │                           │
│   Group: 🟢 عضویت (مجاز فقط)  │                           │
│   ┌───────────────────────────▼───────────┐               │
│   │  SelfbotRunner (app/selfbot/runner.py) │               │
│   │  • دریافت پیام (گروه مجاز)              │               │
│   │  • match دستور + safety                │               │
│   │  • SAFE → اجرا خودکار                 │               │
│   │  • GATED → پرامپت تأیید → اجرا         │               │
│   │  • EXCLUDED → رد + دلیل               │               │
│   │  • پاسخ به پیام‌های آخری (لاگ ارشیو)  │               │
│   └───────────────────────────────────────┘               │
└───────────────────────────────────────────────────────────┘
```

### ۳.۱ جریان اجرا

1. `python -m app.selfbot` اجرا می‌شود.
2. `.env` خوانده می‌شود (API ID/HASH، تلفن، گروه).
3. نشست رمزنگاری‌شده در DB بازیابی می‌شود یا کد ورود از ترمینال گرفته می‌شود.
4. اتصال MTProto برقرار می‌شود.
5. پیام‌های گروه مجاز (با همین حساب) دریافت می‌شوند.
6. دستور پرداخته می‌شود: SAFE اجرا، GATED پرامپت تأیید، EXCLUDED رد.
7. پاسخ در همین گروه ارسال می‌شود.

---

## ۴. امنیت

- **هیچ secret در Git نیست** — همه در `.env` است (gitignored).
- نشست MTProto رمزنگاری‌شده در DB (Fernet) — نه در logs.
- پیام‌های ناشناس هرگز تأیید نمی‌شوند (`getjoinrequests` و `Autoaccept` حذف شدند).
- دستورات پوینده **فقط با تأیید صریح** اجرا می‌شوند.
- **هیچ‌وقت** نرخ FloodWait نادیده نمی‌شود.
- **هیچ اسم مستعار/حساب دیگری** به هر دلیلی شناسایی نمی‌شود.

---

## ۵. محدودیت‌ها و موارد ناشناخته

| مورد | دلیل |
|---|---|
| تاریخچهٔ Getjoins قدیمی | Telegram API از گذشتهٔ حساب را نمایش نمی‌دهد — فقط رویدادهای پس از شروع |
| رفتار دقیق `attack` | مستندات روشن است («شمارش») اما مشخص نیست. **هیچ‌گاه اجرا نمی‌شود** |
| `Gmusic`/`Gtweet`/`searchmusic` | نیاز به سرویس شخص ثالث دارند. **حذف شدند** |
| تاریخ جلالی | تبدیل تاریخ جلالی نیازمند کتابخانهٔ جلالی است. **حذف شد** |

---

## ۶. چگونه اجرا کنیم

```bash
# 1. .env را آماده کنید (ADMIN_ID، TELEGRAM_API_ID/HASH/PHONE، TARGET_GROUP)
cp .env.example .env
#    → TARGET_GROUP=https://t.me/+U8kNewgHdnAxMWE1

# 2. نشست را برقرار کنید (در نخستین اجرا: کد ورود از کانال تلگرام)
python -m app.selfbot

# 3. در گروه:
#    panel  → نمایش پانل
#    ping   → بررسی ارتباط
#    RANDNUM100-200  → عدد تصادفی
#    ENtime → زمان انگلیسی
#    set 24h → تغییر قالب زمان
```

---

## ۷. وضعیت استقرار

✅ **کد کامل است و طراحی‌شده** — هرگز روی حساب زنده تست نشده است.
✅ **tests mocked** — پس از `.venv` ساخته‌شده و ۷۵ تست عبور کردند.
⛔ **هیچ دستور زنده‌ای اجرا نشده است** — گروه مجاز توسط کاربر خودش اجرا می‌شود.

---

**نسخه سند:** 1.0 — تاریخ: 2026-12-29
