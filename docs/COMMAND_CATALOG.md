# 📜 کاتالوگ دستورات (خروجی خودکار از `app/selfbot/commands.py`)

> مبنای این کاتالوگ: کانال عمومی `@AroxSelf` — فقط دستورات شناسایی‌شده از آنجا ثبت شده‌اند.
> **هیچ دستوری به‌صورت تست‌شده روی گروه زنده ثبت نمی‌شود** — تمام موارد فقط مستند شده‌اند.

**آمار فعلی:** ✅ SAFE = 23 · 🛡 GATED = 56 (واقعی = 8) · ⛔ EXCLUDED = 12 · **جمع = 91**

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
| 22 | `calc` | calc | Info | ✅ اجرا (SAFE) |
| 23 | `mychats` | mychats | Info | ✅ اجرا (SAFE) |
| 24 | `Newtitle` | Newtitle | Profile | ✅ اجرا (real — تأیید دستی) |
| 25 | `Clean Profile` | Clean Profile | Profile | ✅ اجرا (real — تأیید دستی) |
| 26 | `wsay` | wsay | Messages | ✅ اجرا (real — تأیید دستی) |
| 27 | `lockgroup` | lockgroup | Group | ✅ اجرا (real — تأیید دستی) |
| 28 | `unlockgroup` | unlockgroup | Group | ✅ اجرا (real — تأیید دستی) |
| 29 | `leave` | leave | Group | ✅ اجرا (real — تأیید دستی) |
| 30 | `setusername` | setusername | Account | ✅ اجرا (real — تأیید دستی) |
| 31 | `status off` | status off | Account | ✅ اجرا (real — تأیید دستی) |
| 32 | `status on` | status on | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 33 | `newstatus` | newstatus | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 34 | `delstatus` | delstatus | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 35 | `statuses` | statuses | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 36 | `clean statuses` | clean statuses | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 37 | `setstatus` | setstatus | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 38 | `sfootball` | sfootball | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 39 | `OcrFa` | OcrFa | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 40 | `buser` | buser | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 41 | `sgif` | sgif | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 42 | `امار` | امار | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 43 | `Deltitle` | Deltitle | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 44 | `Titles` | Titles | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 45 | `Clean Titles` | Clean Titles | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 46 | `Title On-Off` | Title On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 47 | `Emojiall On-Off` | Emojiall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 48 | `Boldall On-Off` | Boldall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 49 | `italicall On-Off` | italicall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 50 | `strikeall On-Off` | strikeall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 51 | `codeall On-Off` | codeall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 52 | `underlineall On-Off` | underlineall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 53 | `mentionall On-Off` | mentionall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 54 | `fontenall On-Off` | fontenall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 55 | `fontfaall On-Off` | fontfaall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 56 | `tagall On-Off` | tagall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 57 | `signall On-Off` | signall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 58 | `spoilerall On-Off` | spoilerall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 59 | `setreaction` | setreaction | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 60 | `delreaction` | delreaction | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 61 | `setreactionall` | setreactionall | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 62 | `delreactionall` | delreactionall | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 63 | `setremoji` | setremoji | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 64 | `setforcejoin` | setforcejoin | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 65 | `forcejoin On-Off` | forcejoin On-Off | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 66 | `setforcejoinchat` | setforcejoinchat | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 67 | `setforcejointimer` | setforcejointimer | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 68 | `setforcejoinsleep` | setforcejoinsleep | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 69 | `forcejoinsave On-Off` | forcejoinsave On-Off | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 70 | `forcejoinsleep On-Off` | forcejoinsleep On-Off | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 71 | `set tsave realm` | set tsave realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 72 | `set saveprofile realm` | set saveprofile realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 73 | `set save realm` | set save realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 74 | `set savepv realm` | set savepv realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 75 | `set savedelete realm` | set savedelete realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 76 | `set saveedit realm` | set saveedit realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 77 | `set antilogin realm` | set antilogin realm | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 78 | `set forcejoinsave realm` | set forcejoinsave realm | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 79 | `set trmode realm` | set trmode realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 80 | `copycontent` | copycontent | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 81 | `attack` | attack | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 82 | `Autoaccept on-off` | Autoaccept on-off | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 83 | `getreport` | getreport | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 84 | `getjoinrequests` | getjoinrequests | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 85 | `Pmeme` | Pmeme | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 86 | `sedit` | sedit | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 87 | `sreplace` | sreplace | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 88 | `delprofile` | delprofile | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 89 | `Gtweet` | Gtweet | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 90 | `Gmusic` | Gmusic | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 91 | `searchmusic` | searchmusic | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |

## قوانین

- **SAFE** خودکار اجرا می‌شود (خواندنی/اطلاع‌رسانی، بدون نوشتن روی حساب).
- **GATED** فقط پس از تأیید صریح مدیر در گروه؛ دستور واقعی بلافاصله اجرا می‌شود.
- **EXCLUDED** هرگز اجرا نمی‌شود (اعمال حمله/محتوای دیگران/سرویس خارجی) و دلیل رد در پاسخ درج می‌شود.
- هیچ شبکه/سرویس خارجی برای این دستورات فراخوانی نمی‌شود.