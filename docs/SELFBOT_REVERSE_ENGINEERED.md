# 🔍 مهندسی معکوس AroxSelf — پانل خود‌کار در گروه مجاز

> این سند، `aro x self` (کانال `@AroxSelf`) را از مستندات عمومی کانال بازطراحی می‌کند.
> پوشش فعلی: **پست ۶۳** تا آخرین پست (بلوک دسامبر ۲۰۱۸ + بلوک‌های ۲۰۲۳) — با استفاده مستقیم از کانال و ترجمه متن‌ها به زبان فارسی.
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

## ۷. پنل Linear + Inline (Glass Buttons)

معمار (نقشه الهام‌گرفته از `judgmeent`/TelegramSelf):

- **خطی (Linear)** — دستورات با `events.NewMessage` در گروه مجاز ثبت می‌شوند (همین همان selfbot).
- **Inline** — همان حساب همان پیام را **ویرایش می‌کند یا یک پیام نو با دکمه‌های شیشه‌ای** ارسال می‌کند:
  - `panel` / `پنل` → دکمه‌های شیشه‌ای حاوی نمای پنل (راهنما، پروفایل، قفل، زمان، آمار، 🧪 آزمایش، بستن)
  - `help` / `راهنما` → راهنمای صفحه‌ای ۴ صفحه (صفحات ۱–۴) با دکمه‌های `صفحهٔ Ⅰ/Ⅱ/Ⅲ/Ⅳ` و دکمهٔ بازگشت
  - دستور پوینده (GATED) → همان پیام دستور به پنل تأیید با دکمه‌های `✅ تأیید و اجرا` (سبز) و `⛔ لغو` (قرمز) ویرایش می‌شود
  - `hub:test` → اجرایی همهٔ SAFE و گزارش وضعیت هر دستور (سبز/زرد/قرمز) — هیچ «تأیید صریح» را شامل نمی‌شوند
  - همهٔ دستورات یک‌سان در گروه مجاز پاسخ داده می‌شوند؛ هیچ دستوری خارج از گروه اجرا نمی‌شود

**نحوهٔ قفل گروه (واقعا):**
`lockgroup` → `client.edit_permissions(group, None, view_messages=True, send_messages=False, send_media=False, send_stickers=False, send_gifs=False, send_games=False, send_inline=False, embed_link_previews=False, send_polls=False, change_info=False, invite_users=False, pin_messages=False)` سپس `get_permissions(group)` خوانده می‌شود تا وضعیت قفل تأیید شود.

**محدودیت صادقانه (Telethon) — دکمه‌های Inline/Glass برای حساب کاربری یا ربات**:
Telethon مستنداً دکمه‌های inline را برای حساب‌هایی از نوع ربات (bot token) توصیه می‌کند. برای حساب MTProto کاربر، `buttons=` ممکن است توسط سرور رد یا نادیده گرفته شود؛ در این صورت، متن رأی با پاسمعاد plain-text و بدون دکمه ارسال می‌شود (مشاهدهٔ `_send_to_group` / `_reply` در runner). این رفتار هر دو مورد به‌طور واقعی تأیید نشده است — لطفاً روی گروه واقعی تست کنید و گزارش دهید.

**نسخهٔ متنی پنل (بازگشت پایدار):** اگر ویرایش/ارسال با دکمه رد شود، همان متن بدون دکمه به گروه ارسال می‌شود تا هیچ دستوری «گم‌شده» باقی نماند.

## ۸. وضعیت استقرار

✅ **کد کامل است و طراحی‌شده** — هرگز روی حساب زنده تست نشده است.
✅ **tests mocked** — پس از `.venv` ساخته‌شده و ۷۵ تست عبور کردند.
⛔ **هیچ دستور زنده‌ای اجرا نشده است** — گروه مجاز توسط کاربر خودش اجرا می‌شود.

## ۹. رابط مدیریت (ربات مدیریتی)

ربات مدیریتی (Bot API / aiogram، همان `app/bot/` موجود) با دریافت دستور از مدیر، دستور را در گروه مجاز اجرا می‌کند:

| دستور | کار |
|---|---|
| `/run <دستور>` | اجرای دستور در گروه مجاز (SAFE خودکار؛ GATED با تأیید در گروه؛ EXCLUDED رد) |
| `/selfbot_panel` | ارسال کامل پنل (با دکمهٔ Inline) به گروه |
| `/selfbot_status` | وضعیت خودبات + آمار کاتالوگ (safe/gated/excluded) |
| `/start` | منوی اصلی (بخش «خودبات») |

### نحوه اجرا

۱. نشست را یک بار احراز کنید: `python -m app.selfbot` (کد ورود را وارد می‌کنید — نشست با Fernet رمز و در DB ذخیره می‌شود).
۲. مدیریت‌بات را اجرا کنید: `python -m app.cli run` (یا همان systemd unit موجود — `python -m app.cli run`).
۳. مدیریت‌بات به‌صورت پس‌زمینه `SelfbotRunner` را راه می‌اندازد — نفس حساب MTProto که در `.env` دارید.
۴. از ربات مدیریت بپرسید: `/run ping`، `/run RANDNUM100-200`، `/run convertdate 1401/9/11` و غیره.

### اصول ایمنی

- مدیریت‌بات **هیچ دستوری روی حساب اجرا نمی‌کند** که مخصوص گروه مجاز نیست.
- SAFE خودکار؛ **GATED فقط با تأیید صریح مدیر در گروه**؛ EXCLUDED هرگز.
- هرگز FloodWait را نادیده نمی‌گیرد؛ هرگز داده حساب را در لاگ‌ها قرار نمی‌دهد.
- رابط مدیریت و خودبات در **یک فرایند** اجرا می‌شوند (یا با systemd یک سرویس)، نشست دقیقاً یکی است — هیچ دو اتصال مستقل به Telegram نمی‌شوند.

---

---

**نسخه سند:** 2.0 — تاریخ: 2026-12-29

---

## ۱۰. نسخه دوم از مهندسی معکوس (2026-12-29)

### اصلاحات پویندة‌ی واقعی

- `Newtitle` / `Clean Profile` / `wsay` اکنون **الگوریتم واقعی** دارند:
  - `Newtitle <متن>` → تنظیم بیو (عنوان پروفایل خود) با `UpdateProfileRequest(about=<متن>)`
  - `Clean Profile` → پاکسازی بیو (`UpdateProfileRequest(about="")`)
  - `wsay <متن>` → ارسال متن در همین گروه (با تأیید دستی)
- `lockgroup` / `unlockgroup` / `leave` / `setusername` / `status off` — **الگوریتم واقعی**:
  - `lockgroup` → `client.edit_permissions(group, None, …)` با **همهٔ ارسال‌ها غیرفعال** (send_messages/media/stickers/gifs/games/inline/polls/invite/pin غیرفعال؛ view_messages فعال) — فقط ادمین‌ها می‌توانند در گروه ارسال کنند؛ سپس `get_permissions(group)` خوانده می‌شود تا وضعیت قفل گزارش شود.
  - `unlockgroup` → بازگرداندن همهٔ مجوزها به پیش‌فرض (`send_*` فعال).
- `convertdate <تاریخ>` — تبدیل تاریخ جلالی به میلادی در-استریم (با jdatetime 6.1.1).
  مثال: `convertdate 1401/9/11` → `۱۴۰۱/۰۹/۱۱ = ۲۰۲۲-۱۲-۰۲`
- `MyProfile` — نمایش پروفایل حساب مجاز (نام، نام کاربری، شناسه، بیو) — SAFE.

### آمار فعلی کاتالوگ (نسخه ۲.۰)

| طبقه | تعداد |
|---|---|
| ✅ SAFE (خودکار) | 41 (ping/panel/help/id/randnum/getjoins/getlefts/time-series/set 24h/convertdate/MyProfile/calc/mychats/age/sinfo/typing/untyping/getip/newtimer/deltimer/timers/clean_timers/msgid/crypto_on/crypto_off/checksavedelete/serror/checktron/sdigi/sdigip/sdigicomments) |
| 🛡 GATED (تأیید دستی) | 303 (از این تعداد، ۱۲ دستور پیاده‌سازی واقعی دارند: newtitle/clean_profile/wsay/lockgroup/unlockgroup/leave/setusername/status_off/unmuteall/repin/delmychat/cleanbots) |
| ⛔ EXCLUDED (حذف‌شده) | 15 |
| **جمع** | **359** |

> تاریخ کشف (۱۰ سال خط زمانی): **62 نشریهٔ ثبت‌شده** از کانال رسمی (پست ۱ — June 18, 2016 تا پست ۹۴۰ — June 7, 2026) در `app/discovery/history.py` + جداول `channel_publications` / `publication_commands` / `historical_versions` — فقط پست‌هایی که در این پروژِکت واقعی fetch شده‌اند؛ پست‌های دیگر هنوز مستند نیستند («honest gap»).
> تاریخ لاگ‌ها: SAFE 41 · GATED 303 · EXCLUDED 15 — هیچ‌کدام تست نشده نیستند.

### دستورات واقعی AroxSelf اضافه‌شده (اسمتادیق‌ها دیگر در خروج)

- `calc <عبارت>` — 🧮 محاسبهٔ عبارت ریاضی (فقط اعداد و عملیات + - * / ** %) — SAFE
- `mychats` — 💬 لیست چت‌های حساب (خواندن دادهٔ خود حساب مجاز) — SAFE
- `leave` — 🚪 خروج از گروه مجاز — GATED واقعی
- `setusername <نام>` — 🏷️ تنظیم نام کاربری حساب — GATED واقعی
- `status off` — 🔕/🧱 پاکسازی emoji statuses — GATED واقعی

### دستورات مستند فقط ۲۰۲۳ (فقط مستند — با تأیید «در این نسخه پیاده‌سازی نشده»)
`status on` · `newstatus` · `delstatus` · `statuses` · `clean statuses` · `setstatus` · `sfootball` (سرویس خارجی) · `OcrFa` (OCR) · `buser` · `sgif` · `امار`

### دستورات حذف‌شده (نهایی)
- `copycontent` — 📋 کپی محتوای کانال بسته — حذف‌شده (نقض حریم محتوای دیگران)

### دستورات GATED که پیاده‌سازی نشده‌اند (صادقانه)

همهٔ دستورات GATED با `implemented=False` برچسب‌گذاری شده‌اند و هنگام تأیید، ربات جواب می‌دهد:
«⏳ تأیید شد — این دستور در این نسخه پیاده‌سازی نشده است» — هیچ عمل غیرمجاز اجرا نمی‌شود.

### وضعیت اجرا

- ✅ SAFE: اجرا در گروه؛ خروجی همان چیزی است که AroxSelf برای همین بخش‌ها نمایش می‌دهد.
- ✅ GATED (پیاده‌سازی‌شده): واقعی، با تأیید؛ به حساب زنده نوشته می‌شود.
- ⛔ GATED (مستند فقط): تأیید انجام می‌شود؛ عمل واقعی انجام نمی‌شود (اشاره شفاف به مستند).
- ⛔ EXCLUDED: هرگز اجرا نمی‌شود؛ نام دستور و دلیل حذف در پاسخ ذکر می‌شود.
- 📝 **هیچ دستور زنده‌ای روی حساب واقعی تست نشده است** — این سند و کاتالوگ همگی داوریافته از کانال عمومی هستند.

