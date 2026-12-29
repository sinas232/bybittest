# 📜 کاتالوگ دستورات (خروجی خودکار از `app/selfbot/commands.py`)

> مبنای این کاتالوگ: کانال عمومی `@AroxSelf` — هر دستور از **پست ۶۳** تا **آخرین پست (۹۴۲ — اکتبر ۲۰۲۶)**
> کانال (بلوک‌های ۲۰۱۸–۲۰۱۹، ۲۰۲۰–۲۰۲۲، ۲۰۲۳، ۲۰۲۴، ۲۰۲۵ و ۲۰۲۶) مستند شده است.
> **هیچ دستوری به‌صورت تست‌شده روی گروه زنده ثبت نمی‌شود** — تمام موارد فقط مستند شده‌اند.

**آمار فعلی (از `app/selfbot/commands.py`):** ✅ SAFE = 41 · 🛡 GATED = 303 (واقعی = 12) · ⛔ EXCLUDED = 15 · **جمع = 359**

> مبنای اصلی برای آمار زنده `app/selfbot/commands.py::stats()` است؛ این ظاهر فقط گیف گزارش است.
> فهرست دستورات ۲۰۲۳–۲۰۲۶ در پایین این فایل هم در جدول "بخش ۲۰۲۳–۲۰۲۶" آمده‌است.

> **GATED** فقط پس از تأیید صریح کاربر در گروه؛ دستورات واقعی بلافاصله اجرا می‌شوند.
> **EXCLUDED** هرگز اجرا نمی‌شود — نام و دلیل حذف در پاسخ ذکر می‌شود.

| # | دستور | قالب | دسته | وضعیت |
|---|---|---|---|---|
| 1 | `ping` | ping | Basic | ✅ اجرا (SAFE) |
| 2 | `panel / پنل` | panel / پنل | Basic | ✅ اجرا (SAFE) |
| 3 | `help / راهنما` | help / راهنما | Basic | ✅ اجرا (SAFE) |
| 4 | `id` | id | Info | ✅ اجرا (SAFE) |
| 5 | `randnum` | RANDNUM<min>-<max> | Info | ✅ اجرا (SAFE) |
| 6 | `getjoins` | getjoins | Info | ✅ اجرا (SAFE) |
| 7 | `getlefts` | getlefts | Info | ✅ اجرا (SAFE) |
| 8 | `ENtime` | ENtime | Time | ✅ اجرا (SAFE) |
| 9 | `FAtime` | FAtime | Time | ✅ اجرا (SAFE) |
| 10 | `ENTIME / FATIME` | ENTIME / FATIME | Time | ✅ اجرا (SAFE) |
| 11 | `ENSEC / FASEC` | ENSEC / FASEC | Time | ✅ اجرا (SAFE) |
| 12 | `ENMIN / FAMIN` | ENMIN / FAMIN | Time | ✅ اجرا (SAFE) |
| 13 | `ENHOUR / FAHOUR` | ENHOUR / FAHOUR | Time | ✅ اجرا (SAFE) |
| 14 | `ENSTRDAY / FASTRDAY` | ENSTRDAY / FASTRDAY | Time | ✅ اجرا (SAFE) |
| 15 | `ENSTRMONTH / FASTRMONTH` | ENSTRMONTH / FASTRMONTH | Time | ✅ اجرا (SAFE) |
| 16 | `ENYEAR / FAYEAR` | ENYEAR / FAYEAR | Time | ✅ اجرا (SAFE) |
| 17 | `ENDATE / FADATE` | ENDATE / FADATE | Time | ✅ اجرا (SAFE) |
| 18 | `ENDAY / FADAY` | ENDAY / FADAY | Time | ✅ اجرا (SAFE) |
| 19 | `set 24h` | set 24h | Time | ✅ اجرا (SAFE) |
| 20 | `convertdate` | convertdate | Info | ✅ اجرا (SAFE) |
| 21 | `MyProfile` | MyProfile | Info | ✅ اجرا (SAFE) |
| 22 | `calc` | calc | Info | ✅ اجرا (SAFE) |
| 23 | `mychats` | mychats | Info | ✅ اجرا (SAFE) |
| 24 | `age` | age | Info | ✅ اجرا (SAFE) |
| 25 | `sinfo` | sinfo | Info | ✅ اجرا (SAFE) |
| 26 | `typing` | typing | Basic | ✅ اجرا (SAFE) |
| 27 | `untyping` | untyping | Basic | ✅ اجرا (SAFE) |
| 28 | `Newtitle` | Newtitle | Profile | ✅ اجرا (real — تأیید دستی) |
| 29 | `Clean Profile` | Clean Profile | Profile | ✅ اجرا (real — تأیید دستی) |
| 30 | `wsay` | wsay | Messages | ✅ اجرا (real — تأیید دستی) |
| 31 | `lockgroup` | lockgroup | Group | ✅ اجرا (real — تأیید دستی) |
| 32 | `unlockgroup` | unlockgroup | Group | ✅ اجرا (real — تأیید دستی) |
| 33 | `leave` | leave | Group | ✅ اجرا (real — تأیید دستی) |
| 34 | `setusername` | setusername | Account | ✅ اجرا (real — تأیید دستی) |
| 35 | `status off` | status off | Account | ✅ اجرا (real — تأیید دستی) |
| 36 | `status on` | status on | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 37 | `newstatus` | newstatus | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 38 | `delstatus` | delstatus | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 39 | `statuses` | statuses | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 40 | `clean statuses` | clean statuses | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 41 | `setstatus` | setstatus | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 42 | `sfootball` | sfootball | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 43 | `OcrFa` | OcrFa | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 44 | `buser` | buser | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 45 | `sgif` | sgif | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 46 | `امار` | امار | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 47 | `Deltitle` | Deltitle | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 48 | `Titles` | Titles | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 49 | `Clean Titles` | Clean Titles | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 50 | `Title On-Off` | Title On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 51 | `Emojiall On-Off` | Emojiall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 52 | `Boldall On-Off` | Boldall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 53 | `italicall On-Off` | italicall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 54 | `strikeall On-Off` | strikeall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 55 | `codeall On-Off` | codeall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 56 | `underlineall On-Off` | underlineall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 57 | `mentionall On-Off` | mentionall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 58 | `fontenall On-Off` | fontenall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 59 | `fontfaall On-Off` | fontfaall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 60 | `tagall On-Off` | tagall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 61 | `signall On-Off` | signall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 62 | `spoilerall On-Off` | spoilerall On-Off | Profile | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 63 | `setreaction` | setreaction | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 64 | `delreaction` | delreaction | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 65 | `setreactionall` | setreactionall | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 66 | `delreactionall` | delreactionall | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 67 | `setremoji` | setremoji | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 68 | `setforcejoin` | setforcejoin | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 69 | `forcejoin On-Off` | forcejoin On-Off | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 70 | `setforcejoinchat` | setforcejoinchat | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 71 | `setforcejointimer` | setforcejointimer | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 72 | `setforcejoinsleep` | setforcejoinsleep | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 73 | `forcejoinsave On-Off` | forcejoinsave On-Off | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 74 | `forcejoinsleep On-Off` | forcejoinsleep On-Off | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 75 | `set tsave realm` | set tsave realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 76 | `set saveprofile realm` | set saveprofile realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 77 | `set save realm` | set save realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 78 | `set savepv realm` | set savepv realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 79 | `set savedelete realm` | set savedelete realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 80 | `set saveedit realm` | set saveedit realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 81 | `set antilogin realm` | set antilogin realm | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 82 | `set forcejoinsave realm` | set forcejoinsave realm | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 83 | `set trmode realm` | set trmode realm | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 84 | `unmute all` | unmute all | Group | ✅ اجرا (real — تأیید دستی) |
| 85 | `repin` | repin | Group | ✅ اجرا (real — تأیید دستی) |
| 86 | `delmychat` | delmychat | Group | ✅ اجرا (real — تأیید دستی) |
| 87 | `clean bots` | clean bots | Group | ✅ اجرا (real — تأیید دستی) |
| 88 | `sfilter` | sfilter | Filters | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 89 | `sdelfilter` | sdelfilter | Filters | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 90 | `sfilterlist` | sfilterlist | Filters | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 91 | `clean sfilterlist` | clean sfilterlist | Filters | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 92 | `clean blocklist` | clean blocklist | Filters | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 93 | `muteall` | muteall | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 94 | `pin` | pin | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 95 | `getm` | getm | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 96 | `setmonshitext` | setmonshitext | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 97 | `proxy` | proxy | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 98 | `mame` | mame | Excluded | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 99 | `setquicksudo` | setquicksudo | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 100 | `delquicksudo` | delquicksudo | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 101 | `quicklistsudo` | quicklistsudo | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 102 | `clean quicklistsudo` | clean quicklistsudo | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 103 | `setquickpvgif` | setquickpvgif | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 104 | `delquickpvgif` | delquickpvgif | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 105 | `quicklistpvgif` | quicklistpvgif | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 106 | `clean quicklistpvgif` | clean quicklistpvgif | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 107 | `setquickgif` | setquickgif | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 108 | `delquickgif` | delquickgif | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 109 | `quicklistgif` | quicklistgif | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 110 | `clean quicklistgif` | clean quicklistgif | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 111 | `setquickpvstic` | setquickpvstic | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 112 | `delquickpvstic` | delquickpvstic | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 113 | `quicklistpvstic` | quicklistpvstic | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 114 | `clean quicklistpvstic` | clean quicklistpvstic | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 115 | `setquickstic` | setquickstic | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 116 | `delquickstic` | delquickstic | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 117 | `quickliststic` | quickliststic | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 118 | `clean quickliststic` | clean quickliststic | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 119 | `setcard` | setcard | Profiling | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 120 | `Crad` | Crad | Profiling | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 121 | `texter` | texter | Profiling | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 122 | `settexter` | settexter | Profiling | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 123 | `gettexter` | gettexter | Profiling | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 124 | `fonten` | fonten | Profiling | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 125 | `setlovtext` | setlovtext | Profiling | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 126 | `clean deleted` | clean deleted | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 127 | `spromote` | spromote | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 128 | `sdemote` | sdemote | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 129 | `managerlist` | managerlist | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 130 | `clean managerlist` | clean managerlist | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 131 | `clean videolist` | clean videolist | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 132 | `clean lovelist` | clean lovelist | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 133 | `clean musiclist` | clean musiclist | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 134 | `srank` | srank | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 135 | `sslink` | sslink | Links | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 136 | `leftallgroups` | leftallgroups | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 137 | `swrite` | swrite | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 138 | `setpm` | setpm | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 139 | `delpm` | delpm | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 140 | `pmlist` | pmlist | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 141 | `clean pmlist` | clean pmlist | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 142 | `Typinglist` | Typinglist | Basic | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 143 | `clean typinglist` | clean typinglist | Basic | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 144 | `savepv` | savepv | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 145 | `requer` | requer | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 146 | `sarz` | sarz | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 147 | `sinsta` | sinsta | Links | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 148 | `ssenem` | ssenem | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 149 | `del senem` | del senem | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 150 | `ssenemyfriend` | ssenemyfriend | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 151 | `del senemfriend` | del senemfriend | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 152 | `Tr` | Tr | Basic | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 153 | `down` | down | Links | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 154 | `sinfo reply` | sinfo reply | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 155 | `addbots` | addbots | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 156 | `checkbots` | checkbots | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 157 | `check` | check | Basic | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 158 | `link` | link | Links | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 159 | `delall` | delall | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 160 | `del` | del NUM | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 161 | `kick` | kick | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 162 | `silent` | silent | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 163 | `unsilent` | unsilent | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 164 | `silentlist` | silentlist | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 165 | `clean silentlist` | clean silentlist | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 166 | `rmsgs` | rmsgs | Messages | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 167 | `cm` | cm | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 168 | `inv` | inv | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 169 | `sos` | sos | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 170 | `setquick` | setquick CMD ANS | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 171 | `delquick` | delquick CMD | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 172 | `quicklist` | quicklist | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 173 | `clean quicklist` | clean quicklist | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 174 | `setquickpv` | setquickpv CMD ANS | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 175 | `delquickpv` | delquickpv CMD | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 176 | `quicklistpv` | quicklistpv | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 177 | `clean quicklistpv` | clean quicklistpv | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 178 | `setenemy` | setenemy | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 179 | `delenemy` | delenemy | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 180 | `enemylist` | enemylist | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 181 | `clean enemylist` | clean enemylist | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 182 | `setenemyfriend` | setenemyfriend | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 183 | `delenemyfriend` | delenemyfriend | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 184 | `enemyfriendlist` | enemyfriendlist | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 185 | `clean enemyfriendlist` | clean enemyfriendlist | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 186 | `setenemypv` | setenemypv | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 187 | `delenemypv` | delenemypv | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 188 | `enemypvlist` | enemypvlist | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 189 | `clean enemypvlist` | clean enemypvlist | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 190 | `setenemygp` | setenemygp | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 191 | `delenemygp` | delenemygp | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 192 | `enemygplist` | enemygplist | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 193 | `clean enemygplist` | clean enemygplist | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 194 | `ssenemy` | ssenemy | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 195 | `del ssenemy` | del ssenemy | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 196 | `del ssenemyfriend` | del ssenemyfriend | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 197 | `Music` | Music TEXT | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 198 | `savemusic` | savemusic NUM | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 199 | `getmusic` | getmusic NUM | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 200 | `musiclist` | musiclist | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 201 | `savevideo` | savevideo NUM | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 202 | `getvideo` | getvideo NUM | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 203 | `videolist` | videolist | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 204 | `setlove` | setlove NUM | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 205 | `dellove` | dellove NUM | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 206 | `love on` | love on | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 207 | `love off` | love off | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 208 | `code on` | code on | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 209 | `code off` | code off | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 210 | `bold on` | bold on | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 211 | `bold off` | bold off | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 212 | `time` | time | Time | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 213 | `setlang` | setlang LANG | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 214 | `Langs` | Langs | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 215 | `tr off` | tr off | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 216 | `tr on` | tr on | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 217 | `Self on` | Self on | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 218 | `Self off` | Self off | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 219 | `selfall on` | selfall on | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 220 | `selfall off` | selfall off | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 221 | `reload` | reload | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 222 | `stats` | stats | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 223 | `reset stats` | reset stats | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 224 | `monshi on` | monshi on | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 225 | `monshi off` | monshi off | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 226 | `texter on` | texter on | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 227 | `texter off` | texter off | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 228 | `autoleave on` | autoleave on | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 229 | `autoleave off` | autoleave off | Group | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 230 | `save` | save | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 231 | `myid` | myid | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 232 | `gpid` | gpid | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 233 | `whois` | whois ID | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 234 | `echo on` | echo on | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 235 | `echo off` | echo off | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 236 | `poker on` | poker on | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 237 | `poker off` | poker off | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 238 | `pokerall on` | pokerall on | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 239 | `pokerall off` | pokerall off | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 240 | `typing on` | typing on | Basic | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 241 | `typing off` | typing off | Basic | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 242 | `typingall on` | typingall on | Basic | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 243 | `typingall off` | typingall off | Basic | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 244 | `action on` | action on | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 245 | `action off` | action off | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 246 | `actionall on` | actionall on | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 247 | `actionall off` | actionall off | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 248 | `markread on` | markread on | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 249 | `markread off` | markread off | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 250 | `markreadall on` | markreadall on | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 251 | `markreadall off` | markreadall off | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 252 | `setalarm` | setalarm | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 253 | `alarm on` | alarm on | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 254 | `alarm off` | alarm off | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 255 | `settext` | settext | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 256 | `text on` | text on | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 257 | `text off` | text off | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 258 | `tag on` | tag on | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 259 | `tag off` | tag off | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 260 | `save on` | save on | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 261 | `save off` | save off | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 262 | `savepv on` | savepv on | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 263 | `savepv off` | savepv off | Automation | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 264 | `savefont` | savefont | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 265 | `setphotoxy` | setphotoxy | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 266 | `newphototext` | newphototext TEXT | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 267 | `delphototext` | delphototext TEXT | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 268 | `Clean PhotoTexts` | Clean PhotoTexts | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 269 | `Photo on` | Photo on | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 270 | `Photo off` | Photo off | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 271 | `quick` | quick CMD Answer | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 272 | `SetQTime` | SetQTime TIME | QuickReplies | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 273 | `Scan` | Scan | Info | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 274 | `stextfa` | stextfa | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 275 | `stexten` | stexten | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 276 | `setfa` | setfa | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 277 | `seten` | seten | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 278 | `enemy` | enemy | Profiles | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 279 | `insta` | insta USERNAME | Links | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 280 | `downs` | downs LINK | Links | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 281 | `downalls` | downalls USERNAME | Links | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 282 | `downp` | downp LINK | Links | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 283 | `stime` | stime | Media | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 284 | `tag` | tag TEXT | Account | ⛔ مستند فقط — با تأیید «در این نسخه پیاده‌سازی نشده» |
| 285 | `copycontent` | copycontent | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 286 | `attack` | attack | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 287 | `Autoaccept on-off` | Autoaccept on-off | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 288 | `getreport` | getreport | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 289 | `getjoinrequests` | getjoinrequests | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 290 | `Pmeme` | Pmeme | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 291 | `sedit` | sedit | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 292 | `sreplace` | sreplace | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 293 | `delprofile` | delprofile | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 294 | `Gtweet` | Gtweet | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 295 | `Gmusic` | Gmusic | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 296 | `searchmusic` | searchmusic | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 297 | `flood / fwdflood / flood reply` | Flood / fwdflood | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 298 | `smusic` | smusic | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |
| 299 | `come on` | come on | Excluded | ⛔ حذف‌شده — هرگز اجرا نمی‌شود |

## بخش ۲۰۲۳–۲۰۲۶ (مستند‌شده از آخرین پست‌های کانال — پست ۷۵۰ تا ۹۴۲)
تمام این دستورات فقط مستند و اجرا نشده‌اند؛ هیچ‌کدامشان تست‌شده نیستند (هیچ دستوری بدون تأیید و حساب مجاز اجرا نشد).
### 2023 (7 دستور)
| دستور | قالب | دسته | وضعیت |
|---|---|---|---|
| `getip` | getip ADDRESS | Info | ✅ SAFE (فقط مستند) |
| `newtimer` | newtimer NAME | Automation | ✅ SAFE (فقط مستند) |
| `deltimer` | deltimer NAME | Automation | ✅ SAFE (فقط مستند) |
| `timers` | timers | Automation | ✅ SAFE (فقط مستند) |
| `clean_timers` | clean timers | Automation | ✅ SAFE (فقط مستند) |
| `gfile` | Gfile LINK | Media | 🛡 GATED (تأیید دستی) |
| `sunextract` | sunextract NAME | Media | 🛡 GATED (تأیید دستی) |
### 2024 (9 دستور)
| دستور | قالب | دسته | وضعیت |
|---|---|---|---|
| `crypto_on` | crypto on | Automation | ✅ SAFE (فقط مستند) |
| `crypto_off` | crypto off | Automation | ✅ SAFE (فقط مستند) |
| `checktron` | checktron HASH | Links | ✅ SAFE (فقط مستند) |
| `sdigi` | sDigi QUERY | Links | ✅ SAFE (فقط مستند) |
| `sdigip` | sdigip ID | Links | ✅ SAFE (فقط مستند) |
| `sdigicomments` | sdigicomments ID | Links | ✅ SAFE (فقط مستند) |
| `setbot` | setbot TOKEN | Account | 🛡 GATED (تأیید دستی) |
| `checkjoin` | Checkjoin | Group | 🛡 GATED (تأیید دستی) |
| `getpinstories` | getpinstories USER | Media | 🛡 GATED (تأیید دستی) |
### 2025 (20 دستور)
| دستور | قالب | دسته | وضعیت |
|---|---|---|---|
| `msgid` | msgid | Info | ✅ SAFE (فقط مستند) |
| `checksavedelete` | checksavedelete | Account | ✅ SAFE (فقط مستند) |
| `setsupport` | setsupport CHAT | Account | 🛡 GATED (تأیید دستی) |
| `statustime_on` | statustime on | Account | 🛡 GATED (تأیید دستی) |
| `statustime_off` | statustime off | Account | 🛡 GATED (تأیید دستی) |
| `randommusic_on` | randommusic on | Account | 🛡 GATED (تأیید دستی) |
| `randommusic_off` | randommusic off | Account | 🛡 GATED (تأیید دستی) |
| `addprofile` | addprofile | Profile | 🛡 GATED (تأیید دستی) |
| `fwd` | fwd CHAT | Messages | 🛡 GATED (تأیید دستی) |
| `send` | send CHAT | Messages | 🛡 GATED (تأیید دستی) |
| `markread_timed` | markread MINUTES | Messages | 🛡 GATED (تأیید دستی) |
| `delmarkread` | delmarkread | Messages | 🛡 GATED (تأیید دستی) |
| `tagread` | tagread MINUTES | Messages | 🛡 GATED (تأیید دستی) |
| `deltagread` | deltagread | Messages | 🛡 GATED (تأیید دستی) |
| `readreaction_on` | readreaction on | Messages | 🛡 GATED (تأیید دستی) |
| `readreaction_off` | readreaction off | Messages | 🛡 GATED (تأیید دستی) |
| `readreactionall_on` | readreactionall on | Messages | 🛡 GATED (تأیید دستی) |
| `readreactionall_off` | readreactionall off | Messages | 🛡 GATED (تأیید دستی) |
| `creategp` | creategp NAME | Group | 🛡 GATED (تأیید دستی) |
| `createch` | createch NAME | Group | 🛡 GATED (تأیید دستی) |
### 2026 (6 دستور)
| دستور | قالب | دسته | وضعیت |
|---|---|---|---|
| `serror` | serror CODE | Links | ✅ SAFE (فقط مستند) |
| `sphoto` | Sphoto FILE | Media | 🛡 GATED (تأیید دستی) |
| `randomprofile_on` | randomprofile on | Account | 🛡 GATED (تأیید دستی) |
| `randomprofile_off` | randomprofile off | Account | 🛡 GATED (تأیید دستی) |
| `melli_on` | melli net on | Account | 🛡 GATED (تأیید دستی) |
| `melli_off` | melli net off | Account | 🛡 GATED (تأیید دستی) |

## قوانین

- **SAFE** خودکار اجرا می‌شود (خواندنی/اطلاع‌رسانی، بدون نوشتن روی حساب).
- **GATED** فقط پس از تأیید صریح مدیر در گروه؛ دستور واقعی بلافاصله اجرا می‌شود.
- **EXCLUDED** هرگز اجرا نمی‌شود (اعمال آزاردهنده/حمله/سرویس خارجی) و دلیل رد در پاسخ درج می‌شود.
- هیچ شبکه/سرویس خارجی برای این دستورات فراخوانی نمی‌شود.
