# 📜 کاتالوگ دستورات (خروجی خودکار از `app/selfbot/commands.py`)

> مبنای این کاتالوگ: کانال عمومی `@AroxSelf` — فقط دستورات شناسایی‌شده از آنجا ثبت شده‌اند.
> **هیچ دستوری به‌صورت تست‌شده روی گروه زنده ثبت نمی‌شود** — تمام موارد `DOCUMENTED` فقط مستند شده‌اند.

**آمار فعلی:** ✅ SAFE = 21 · 🛡 GATED = 42 (واقعی = 5) · ⛔ EXCLUDED = 11 · **جمع = 74**

> **GATED** فقط با دکمهٔ «تأیید و اجرا» اجرا می‌شوند و هرگز خودکار نیستند.
> **EXCLUDED** هرگز اجرا نمی‌شود — نام و دلیل حذف در پاسخ ذکر می‌شود.

| # | دستور | قالب | دسته | وضعیت |
|---|---|---|---|---|
| 1 | `ping` | ping | Basic | ✅ اجرا (SAFE) |
| 2 | `panel` / `پنل` | panel / پنل | Basic | ✅ اجرا (SAFE) |
| 3 | `help` / `راهنما` | help / راهنما | Basic | ✅ اجرا (SAFE) |
| 4 | `id` | id | Info | ✅ اجرا (SAFE) |
| 5 | `randnum` | RANDNUM<min>-<max> | Info | ✅ اجرا (SAFE) |
| 6 | `getjoins` | getjoins | Info | ✅ اجرا (SAFE) |
| 7 | `getlefts` | getlefts | Info | ✅ اجرا (SAFE) |
| 8 | `ENtime` | ENtime | Time | ✅ اجرا (SAFE) |
| 9 | `FAtime` | FAtime | Time | ✅ اجرا (SAFE) |
| 10 | `ENTIME` / `FATIME` | ENTIME / FATIME | Time | ✅ اجرا (SAFE) |
| 11 | `ENSEC` / `FASEC` | ENSEC / FASEC | Time | ✅ اجرا (SAFE) |
| 12 | `ENMIN` / `FAMIN` | ENMIN / FAMIN | Time | ✅ اجرا (SAFE) |
| 13 | `ENHOUR` / `FAHOUR` | ENHOUR / FAHOUR | Time | ✅ اجرا (SAFE) |
| 14 | `ENSTRDAY` / `FASTRDAY` | ENSTRDAY / FASTRDAY | Time | ✅ اجرا (SAFE) |
| 15 | `ENSTRMONTH` / `FASTRMONTH` | ENSTRMONTH / FASTRMONTH | Time | ✅ اجرا (SAFE) |
| 16 | `ENYEAR` / `FAYEAR` | ENYEAR / FAYEAR | Time | ✅ اجرا (SAFE) |
| 17 | `ENDATE` / `FADATE` | ENDATE / FADATE | Time | ✅ اجرا (SAFE) |
| 18 | `ENDAY` / `FADAY` | ENDAY / FADAY | Time | ✅ اجرا (SAFE) |
| 19 | `set 24h` | set 24h | Time | ✅ اجرا (SAFE) |
| 20 | `convertdate` | convertdate | Info | ✅ اجرا (SAFE) |
| 21 | `MyProfile` | MyProfile | Info | ✅ اجرا (SAFE) |
| 22 | `Newtitle` | Newtitle | Profile | ✅ اجرا (real — تأیید دستی) |
| 23 | `Clean Profile` | Clean Profile | Profile | ✅ اجرا (real — تأیید دستی) |
| 24 | `wsay` | wsay | Messages | ✅ اجرا (real — تأیید دستی) |
| 25 | `lockgroup` | lockgroup | Group | ✅ اجرا (real — تأیید دستی) |
| 26 | `unlockgroup` | unlockgroup | Group | ✅ اجرا (real — تأیید دستی) |
| 27 | `Deltitle` | Deltitle | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 28 | `Titles` | Titles | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 29 | `Clean Titles` | Clean Titles | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 30 | `Title On-Off` | Title On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 31 | `Emojiall On-Off` | Emojiall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 32 | `Boldall On-Off` | Boldall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 33 | `italicall On-Off` | italicall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 34 | `strikeall On-Off` | strikeall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 35 | `codeall On-Off` | codeall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 36 | `underlineall On-Off` | underlineall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 37 | `mentionall On-Off` | mentionall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 38 | `fontenall On-Off` | fontenall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 39 | `fontfaall On-Off` | fontfaall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 40 | `tagall On-Off` | tagall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 41 | `signall On-Off` | signall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 42 | `spoilerall On-Off` | spoilerall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 43 | `setreaction` | setreaction | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 44 | `delreaction` | delreaction | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 45 | `setreactionall` | setreactionall | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 46 | `delreactionall` | delreactionall | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 47 | `setremoji` | setremoji | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 48 | `setforcejoin` | setforcejoin | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 49 | `forcejoin On-Off` | forcejoin On-Off | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 50 | `setforcejoinchat` | setforcejoinchat | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 51 | `setforcejointimer` | setforcejointimer | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 52 | `setforcejoinsleep` | setforcejoinsleep | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 53 | `forcejoinsave On-Off` | forcejoinsave On-Off | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 54 | `forcejoinsleep On-Off` | forcejoinsleep On-Off | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 55 | `set tsave realm` | set tsave realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 56 | `set saveprofile realm` | set saveprofile realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 57 | `set save realm` | set save realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 58 | `set savepv realm` | set savepv realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 59 | `set savedelete realm` | set savedelete realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 60 | `set saveedit realm` | set saveedit realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 61 | `set antilogin realm` | set antilogin realm | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 62 | `set forcejoinsave realm` | set forcejoinsave realm | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 63 | `set trmode realm` | set trmode realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 64 | `attack` | attack | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 65 | `Autoaccept on-off` | Autoaccept on-off | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 66 | `getreport` | getreport | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 67 | `getjoinrequests` | getjoinrequests | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 68 | `Pmeme` | Pmeme | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 69 | `sedit` | sedit | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 70 | `sreplace` | sreplace | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 71 | `delprofile` | delprofile | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 72 | `Gtweet` | Gtweet | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 73 | `Gmusic` | Gmusic | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 74 | `searchmusic` | searchmusic | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |

## قوانین

- **SAFE** خودکار اجرا می‌شود (خواندنی/اطلاع‌رسانی، بدون نوشتن روی حساب).
- **GATED** فقط پس از تأیید صریح مدیر در گروه؛ دستور‌های واقعی بلافاصله اجرا می‌شوند (newtitle، clean_profile، wsay، lockgroup، unlockgroup)؛ بقیه صادقانه با «در این نسخه پیاده‌سازی نشده» پاسخ می‌دهند.
- **EXCLUDED** هرگز اجرا نمی‌شود (حمله/تأیید خودکار/سرویس خارجی) و دلیل رد در پاسخ درج می‌شود.
- هیچ شبکه/سرویس خارجی برای این دستورات فراخوانی نمی‌شود.

> خروجی این سند از کاتالوگ زندهٔ کد تولید می‌شود. هنگام تغییر دستورات، دوباره تولید شود.