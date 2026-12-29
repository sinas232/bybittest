# راهنمای بررسی زنده Arox

## ۱. تعریف دقیق سیستم

- **Management Bot:** ربات Bot API که فقط مدیر عددی مجاز به آن دسترسی دارد.
- **Probe Account:** حساب تلگرام شما که از قبل سرویس میدلاین روی آن فعال است.
- **Lab Group:** گروهی که حساب عضو آن است و دستورها در آن فرستاده می‌شوند.
- **Arox service:** سرویس خارجیِ تحت بررسی؛ این repository آن را اجرا نمی‌کند.
- **Observation:** مجموعه وضعیت‌های قابل مشاهده پس از ارسال دستور، نه پاسخ حدس‌زده‌شده.

## ۲. آماده‌سازی

```bash
test -e .env || cp .env.example .env   # فایل موجود را هرگز overwrite نکنید
python -m app.cli setup                 # مقادیر موجود را حفظ می‌کند
python -m app.cli doctor
python -m app.cli migrate
python -m app.cli connect
python -m app.cli seed
```

حساب را با برنامه رسمی Telegram از قبل وارد گروه آزمایش کنید. Inspector برای لینک خصوصی join خودکار انجام نمی‌دهد.

## ۳. تعیین گروه

```bash
python -m app.cli target 'https://t.me/+...'
```

یا داخل ربات مدیریت:

```text
/target https://t.me/+...
```

این مرحله با MTProto بررسی می‌کند که link واقعاً برای حساب قابل resolve است، مقصد گروه/سوپرگروه قابل‌نوشتن است و سپس `peer_id/title` را ثبت می‌کند. کانال `@AroxSelf` فقط منبع اسکن است و به‌عنوان target پذیرفته نمی‌شود؛ دستورها را نمی‌توان داخل یک کانال فقط‌خواندنی فرستاد.

## ۴. اسکن واقعی کانال

```bash
python -m app.cli channel-scan --channel AroxSelf --start-year 2016 --end-year 2026
```

اسکن با `iter_messages(..., reverse=True)` کل history قابل‌دسترسی را از قدیم به جدید می‌خواند. هر پست با این موارد ذخیره می‌شود:

- post id و URL منبع؛
- تاریخ ISO واقعی Telegram؛
- متن کامل؛
- نوع رسانه؛
- لینک‌ها و نسخه‌های ذکرشده؛
- نشان `verified=true` برای داده‌ای که واقعاً با MTProto دیده شده؛
- command candidateهای استخراج‌شده.

اگر کانال پستی را حذف کرده باشد یا Telegram آن را به حساب نشان ندهد، پروژه نمی‌تواند آن را جعل یا بازیابی کند؛ این محدودیت در تعداد پست‌های run مشخص می‌ماند.

## ۵. تست یک دستور

```bash
python -m app.cli probe 'panel'
```

فرآیند probe:

1. ساخت `AuditRun` و `AuditProbe`؛
2. ارسال متن دقیق با حساب به Lab Group؛
3. poll کردن message id ارسال‌شده برای کشف edit-in-place؛
4. خواندن پیام‌های جدید و replyهای مرتبط؛
5. fingerprint هر state برای حذف تکرار؛
6. ثبت text/entities/keyboard/media/reactions/reply/edit time؛
7. محاسبه latency و وضعیت `OBSERVED`، `NO_RESPONSE` یا `FAILED`؛
8. نگهداری snapshot خام نرمال‌شده در export.

`NO_RESPONSE` به معنی «هیچ تغییر قابل مشاهده در window تعیین‌شده نبود» است، نه این‌که دستور قطعاً وجود ندارد. برای سرویس کند، `AUDIT_OBSERVE_SECONDS` را افزایش دهید.

## ۶. خزش بازگشتی همه منوها و دکمه‌ها

```bash
python -m app.cli crawl-menus 'پنل' --max-depth 8 --max-states 250
python -m app.cli crawl-menus 'راهنما' --max-depth 10 --max-states 500
```

Crawler ابتدا state را نگه می‌دارد و بعد از بررسی هر شاخه، دکمه واقعی «بازگشت/Back» را پیدا و کلیک می‌کند. برای selectorهای همان صفحه، همان دکمه را دوباره می‌زند تا toggle برگردد؛ فقط اگر هیچ مسیر بازگشتی کار نکند دستور ریشه را بازپخش می‌کند. stateهای ✔️/✖️ جداگانه ثبت می‌شوند اما به‌عنوان layout جدید منفجر نمی‌شوند. هر صفحه یکتا، متن، keyboard، مختصات ردیف/ستون، callback payload، style معنایی، مسیر، اثر کلیک و edge مقصد ذخیره می‌شود. دکمه‌های URL/WebApp و برچسب‌های پرداخت، خرید، حذف، خروج، حمله و سایر عملیات پرخطر مستند می‌شوند اما خودکار کلیک نمی‌شوند. وضعیت آن‌ها در `menu_edges` دقیقاً به‌صورت `EXTERNAL_*` یا `BLOCKED_STATE_CHANGE` باقی می‌ماند.

رنگ RGB و اندازه پیکسلی را Telegram MTProto اعلام نمی‌کند و کلاینت آن را render می‌کند؛ پروژه به‌جای حدس، style معنایی موجود، ترتیب row/column، طول متن و نوع دکمه را ثبت می‌کند. رسانه‌های پاسخ دانلود می‌شوند و در پوشه `media/` بسته خروجی قرار می‌گیرند. فایل `AGENT_REPLICATION_SPEC.md` یک مشخصات آماده پیاده‌سازی از commandها، صفحه‌ها، layoutها و transitionها تولید می‌کند.

Crawler از polling سریع و تطبیقی استفاده می‌کند: edit همان message هر ۰٫۰۵ ثانیه بررسی می‌شود، recent messages فقط دوره‌ای خوانده می‌شوند، state کامل در اولین fetch پذیرفته می‌شود و callback بدون تغییر ظاهری پس از ۰٫۴ ثانیه به‌عنوان `no_visible_change` ثبت می‌شود. پاسخ toast/alert حتی بدون انتظار ثبت می‌شود. toggleهای هم‌صفحه بدون revert اضافی ادامه پیدا می‌کنند. تنظیمات قابل تغییر در `.env`: `MENU_POLL_INTERVAL`، `MENU_ACTION_TIMEOUT`، `MENU_ACTION_DELAY` و `MENU_ROOT_TIMEOUT`.

از داخل Bot API نیز:

```text
/crawl_menus پنل
/crawl_menus راهنما
```

## ۷. تست کاتالوگ

```bash
python -m app.cli audit-safe
```

فقط دستورهایی اجرا می‌شوند که:

- `safety_class == SAFE`؛
- required argument ندارند؛
- syntax شامل placeholder یا چند alternative نیست.

بقیه با شمارنده `skipped_items` ثبت می‌شوند. هیچ مقدار user id، لینک، متن یا permission توسط سیستم حدس زده نمی‌شود.

برای اجرای یکپارچهٔ کل پروژه (اسکن همه بخش‌های کانال، حسابرسی تمام دستورات، تشخیص خودکار هر پاسخ دارای keyboard، خزش تمام آن منوها و ساخت ZIP نهایی):

```bash
python -m app.cli full-audit \
  --include-unknown \
  --approve-state-changing \
  --max-depth 20 \
  --max-states-per-root 2000
```

اگر اسکن کانال قبلاً کامل شده است، برای سرعت بیشتر `--skip-channel-scan` اضافه کنید. ریشه‌های `پنل` و `راهنما` پیش‌فرض‌اند و هر command که هنگام audit یک keyboard واقعی نشان دهد نیز خودکار به فهرست rootها افزوده می‌شود.

برای حسابرسی ردیف‌به‌ردیف کل کاتالوگ به‌صورت جداگانه:

```bash
python -m app.cli audit-catalogue --include-unknown --approve-state-changing
```

این دو switch تأیید صریح می‌کنند که حساب، دستورات `UNKNOWN` و `REQUIRES_APPROVAL` را نیز بفرستد. Seed علاوه بر راهنمای فشرده، inventory تاریخی ۳۵۹ فرمان را وارد می‌کند (پس از merge با موارد مستقل راهنما، دیتابیس فعلی ۳۷۸ ردیف مستند دارد). Scenario planner placeholderهایی مانند range/query/text/NUM/emoji و On-Off را به نمونه‌های قطعی تبدیل می‌کند. دستورهای reply-based به‌صورت خودکار روی fixture مناسب اجرا می‌شوند: متن، عکس OCR، voice/audio، PDF/document و رسانه واقعی اخیر گروه. برای Video و Sticker اگر نمونه اخیر گروه وجود نداشته باشد مسیرهای `AUDIT_FIXTURE_VIDEO` و `AUDIT_FIXTURE_STICKER` در `.env` قابل تعیین‌اند. برای هر سناریو یک `AuditProbe` ساخته می‌شود؛ موارد مخرب/اسپم با دلیل `BLOCKED_*` و fixtureهای واقعاً ناموجود با `MISSING_*_FIXTURE` مستند می‌شوند.

Entity گروه خصوصی در طول کل audit cache می‌شود؛ بنابراین `CheckChatInviteRequest` برای هر دستور تکرار نمی‌شود. اگر Telegram از اجرای قبلی FloodWait فعال داشته باشد، برنامه مدت اعلام‌شده را رعایت و سپس خودکار retry می‌کند، نه اینکه کل audit را crash کند.

### آزمون رفتار واقعی قابلیت‌های منو

Crawler فقط دکمه و متن راهنما را ثبت نمی‌کند. وقتی وضعیت یک toggle فعال مشاهده شود، از متن همان صفحه یک سناریوی قطعی و بی‌خطر استخراج می‌کند و ورودی واقعی می‌فرستد؛ برای نمونه صفحه «ماشین حساب/محاسبات» با `2+2*3` آزمایش می‌شود و پاسخ واقعی، latency و snapshotها در یک `AuditProbe` مستقل ذخیره می‌شوند. سناریوهای قیمت ارز/کریپتو، هوا، ترجمه، لغت، ویکی، ساعت/تاریخ، قالب متن، واکنش خودکار، پاسخ خودکار، جستجو، QR، تبدیل متن و ping نیز پوشش دارند. نتیجه هر transition در `feature_verification` شامل input، انتظار، probe ID، پاسخ و وضعیت `OBSERVED` یا `NO_RESPONSE` است.

قابلیت‌هایی که آزمون واقعی‌شان نیازمند حساب دوم، ورود عضو، Flood/Spam، تغییر دسترسی کاربر، تغییر پروفایل، پرداخت یا عملیات خطرناک است اجرا نمی‌شوند؛ علت دقیق `SKIPPED_NO_SAFE_SCENARIO` ثبت می‌شود. این تفکیک مانع از آن است که صرف دیدن متن راهنما به‌عنوان اثبات عملکرد گزارش شود. با `MENU_FEATURE_TESTS_ENABLED=true` فعال است و زمان مشاهده با `MENU_FEATURE_OBSERVE_SECONDS=2` تنظیم می‌شود.

### تحلیل معنایی Deep Learning محلی

برای قابلیت‌های ناشناخته می‌توان یک مدل instruction چندزبانه را از طریق Ollama محلی فعال کرد. متن مشاهده‌شده، metadata دکمه و transition به مدل داده می‌شود و خروجی strict JSON شامل feature/purpose/page type/activation/risk/context/evidence و سناریوی آزمون است. مدل صرفاً adviser است: endpoint به‌صورت پیش‌فرض فقط loopback است، evidence quote باید عیناً در متن مشاهده‌شده وجود داشته باشد، confidence باید از threshold عبور کند و policy قطعی Python هر URL/username/join/invite/payment/spam/report/attack/permission change را حتی اگر مدل پیشنهاد کند رد می‌کند. در صورت خاموش یا unavailable بودن مدل، rule engine قطعی بدون توقف Audit ادامه می‌دهد.

```env
SEMANTIC_ANALYSIS_ENABLED=true
SEMANTIC_MODEL_PROVIDER=ollama
SEMANTIC_MODEL_URL=http://127.0.0.1:11434
SEMANTIC_MODEL_NAME=<installed-multilingual-instruct-model>
SEMANTIC_MODEL_TIMEOUT=90
SEMANTIC_CONFIDENCE_THRESHOLD=0.70
SEMANTIC_ALLOW_REMOTE_ENDPOINT=false
```

گزارش replication اکنون exact entities/media/reactions، تعداد row/button، بازسازی منطقی هر ردیف، style معنایی، callback reference، feature test input/result/probe و intelligence JSON را دارد. Pixel geometry و RGB از MTProto قابل دریافت نیست و هرگز حدس زده نمی‌شود.

برای دستور آرگومان‌دار، دستور کامل را خودتان با `/run` یا `probe` بنویسید. دستورهای تغییردهنده در منوی تست نیازمند تأیید همان دستور هستند. `DESTRUCTIVE/SPAM/UNSUPPORTED` در موتور batch اجرا نمی‌شوند.

## ۸. منوهای شیشه‌ای

اگر پاسخ یا edit دارای inline keyboard باشد، ساختار ردیف/ستون، متن، نوع دکمه و callback payload ذخیره می‌شود. Inspector callback را خودکار کلیک نمی‌کند، چون callback ناشناخته می‌تواند خرید، حذف، تغییر تنظیمات یا عملیات غیرقابل‌بازگشت انجام دهد.

برای بررسی یک مسیر menu، مدیر می‌تواند command یا callback متناظر را مرحله‌به‌مرحله و آگاهانه اجرا کند؛ هر state جداگانه در evidence باقی می‌ماند.

## ۹. گزارش نهایی

```bash
python -m app.cli export zip
```

مسیر پیش‌فرض: `data/exports/export_package.zip`.

وضعیت‌ها را دقیق بخوانید:

- `DOCUMENTED`: فقط در کانال/کاتالوگ دیده شده؛
- `TESTED_OK`: پاسخ در تست زنده مشاهده شده؛
- `TESTED_NO_RESPONSE`: ارسال شد ولی پاسخ observable نبود؛
- `FAILED`: خطای RPC، دسترسی، FloodWait یا خطای دیگر؛
- `REQUIRES_MANUAL_APPROVAL`: خودکار اجرا نشده است.

## ۱۰. راه‌اندازی Bot API

```bash
python -m app.cli run
```

فرمان‌های عملیاتی:

```text
/target <group>
/scan_channel
/run <exact command>
/audit_safe
/audit_status
/selfbot_panel
/stats
```

Bot API هرگز code login یا 2FA password درخواست نمی‌کند. احراز حساب تنها در ترمینال انجام می‌شود.
