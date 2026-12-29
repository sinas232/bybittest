# 📜 کاتالوگ دستورات (۶۶ دستور)

> مبنای این کاتالوگ: مستندات عمومی کانال `@AroxSelf` (پست 696) — فقط دستورات شناسایی‌شده از آنجا ثبت شده‌اند. هیچ **دستوری به‌صورت تست‌شده ثبت نمی‌شود** مگر که واقعاً اجرا شده و گزارش شده باشد.

| سطح خطر | توضیح |
|---|---|
| SAFE | خواندنی/اطلاع‌رسانی — فقط با یک تأیید صریح |
| REQUIRES_APPROVAL | تغییردهنده حساب — فقط با تأیید آگاهانه |
| DESTRUCTIVE | حذف/بازنویسی داده — **هیچ‌گاه اجرا نمی‌شود** بدون تأیید ویژه |
| SPAM | عملیات گسترده/همگانی — **هرگز اجرا نمی‌شود** |
| UNSUPPORTED | غیرقابل خودکارسازی |

وضعیت تست فعلی: **DOCUMENTED** برای همه. این `DOCUMENTED` یعنی دستور در مستندات عمومی دیده شده است — نه اینکه اجرا شده باشد.

| # | دستور | دسته | سطح خطر | وضعیت | توضیح فارسی |
|---|---|---|---|---|---|
| 1 | `set antilogin realm` | Account | REQUIRES_APPROVAL | DOCUMENTED | تنظیم انتی لاگین ریلم |
| 2 | `set tsave realm` | Automation | REQUIRES_APPROVAL | DOCUMENTED | تنظیم ذخیره زمان‌دار ریلم |
| 3 | `set saveprofile realm` | Automation | REQUIRES_APPROVAL | DOCUMENTED | تنظیم ذخیره پروفایل ریلم |
| 4 | `set save realm` | Automation | REQUIRES_APPROVAL | DOCUMENTED | تنظیم ذخیره ریلم |
| 5 | `set savepv realm` | Automation | REQUIRES_APPROVAL | DOCUMENTED | تنظیم ذخیره پیوی ریلم |
| 6 | `set savedelete realm` | Automation | DESTRUCTIVE | DOCUMENTED | تنظیم ذخیره حذف ریلم |
| 7 | `set saveedit realm` | Automation | REQUIRES_APPROVAL | DOCUMENTED | تنظیم ذخیره ویرایش ریلم |
| 8 | `set trmode realm` | Automation | REQUIRES_APPROVAL | DOCUMENTED | تنظیم حالت ترجمه ریلم |
| 9 | `attack` | Automation | REQUIRES_APPROVAL | DOCUMENTED | شمارش |
| 10 | `set forcejoinsave realm` | Group | REQUIRES_APPROVAL | DOCUMENTED | تنظیم ذخیره عضویت اجباری |
| 11 | `setforcejoin` | Group | REQUIRES_APPROVAL | DOCUMENTED | تنظیم عضویت اجباری |
| 12 | `forcejoin On-Off` | Group | REQUIRES_APPROVAL | DOCUMENTED | عضویت اجباری روشن-خاموش |
| 13 | `setforcejoinchat` | Group | REQUIRES_APPROVAL | DOCUMENTED | تنظیم چت عضویت اجباری |
| 14 | `setforcejointimer` | Group | REQUIRES_APPROVAL | DOCUMENTED | تنظیم زمان عضویت اجباری |
| 15 | `setforcejoinsleep` | Group | REQUIRES_APPROVAL | DOCUMENTED | تنظیم عضویت اجباری آرام |
| 16 | `forcejoinsave On-Off` | Group | REQUIRES_APPROVAL | DOCUMENTED | ذخیره عضویت اجباری روشن-خاموش |
| 17 | `forcejoinsleep On-Off` | Group | REQUIRES_APPROVAL | DOCUMENTED | عضویت اجباری آرام روشن-خاموش |
| 18 | `Getjoins` | Information | SAFE | DOCUMENTED | دریافت عضویت ها |
| 19 | `Getlefts` | Information | SAFE | DOCUMENTED | دریافت خروج ها |
| 20 | `RANDNUM<min>-<max>` | Information | SAFE | DOCUMENTED | عدد تصادفی |
| 21 | `ENSTRDAY` | Information | SAFE | DOCUMENTED | هفته جاری (انگلیسی) |
| 22 | `FASTRDAY` | Information | SAFE | DOCUMENTED | هفته جاری (فارسی) |
| 23 | `ENSTRMONTH` | Information | SAFE | DOCUMENTED | ماه جاری (انگلیسی) |
| 24 | `FASTRMONTH` | Information | SAFE | DOCUMENTED | ماه جاری (فارسی) |
| 25 | `ENDAY` | Information | SAFE | DOCUMENTED | روز (انگلیسی) |
| 26 | `FADAY` | Information | SAFE | DOCUMENTED | روز (فارسی) |
| 27 | `ENYEAR` | Information | SAFE | DOCUMENTED | سال (انگلیسی) |
| 28 | `FAYEAR` | Information | SAFE | DOCUMENTED | سال (فارسی) |
| 29 | `ENDATE` | Information | SAFE | DOCUMENTED | تاریخ (انگلیسی) |
| 30 | `FADATE` | Information | SAFE | DOCUMENTED | تاریخ (فارسی) |
| 31 | `ENtime` | Information | SAFE | DOCUMENTED | زمان (انگلیسی) |
| 32 | `FAtime` | Information | SAFE | DOCUMENTED | زمان (فارسی) |
| 33 | `ENTIME` | Information | SAFE | DOCUMENTED | زمان (انگلیسی، فرمت کامل) |
| 34 | `FATIME` | Information | SAFE | DOCUMENTED | زمان (فارسی، فرمت کامل) |
| 35 | `ENSEC` | Information | SAFE | DOCUMENTED | ثانیه (انگلیسی) |
| 36 | `FASEC` | Information | SAFE | DOCUMENTED | ثانیه (فارسی) |
| 37 | `ENMIN` | Information | SAFE | DOCUMENTED | دقیقه (انگلیسی) |
| 38 | `FAMIN` | Information | SAFE | DOCUMENTED | دقیقه (فارسی) |
| 39 | `ENHOUR` | Information | SAFE | DOCUMENTED | ساعت (انگلیسی) |
| 40 | `FAHOUR` | Information | SAFE | DOCUMENTED | ساعت (فارسی) |
| 41 | `set 24h` | Information | REQUIRES_APPROVAL | DOCUMENTED | تنظیم ساعت 24 ساعته |
| 42 | `id` | Information | SAFE | DOCUMENTED | شناسه |
| 43 | `searchmusic <Query>` | Media | SAFE | DOCUMENTED | جست و جو اهنگ |
| 44 | `Gmusic` | Media | REQUIRES_APPROVAL | DOCUMENTED | دریافت اهنگ |
| 45 | `setreaction` | Messages | REQUIRES_APPROVAL | DOCUMENTED | تنظیم واکنش |
| 46 | `delreaction` | Messages | REQUIRES_APPROVAL | DOCUMENTED | حذف واکنش |
| 47 | `setreactionall` | Messages | DESTRUCTIVE | DOCUMENTED | تنظیم واکنش همگانی |
| 48 | `delreactionall` | Messages | DESTRUCTIVE | DOCUMENTED | حذف واکنش همگانی |
| 49 | `Newtitle` | Profile | REQUIRES_APPROVAL | DOCUMENTED | عنوان جدید |
| 50 | `Deltitle` | Profile | DESTRUCTIVE | DOCUMENTED | حذف عنوان |
| 51 | `Titles` | Profile | SAFE | DOCUMENTED | عنوان ها |
| 52 | `Clean Titles` | Profile | DESTRUCTIVE | DOCUMENTED | پاکسازی عنوان ها |
| 53 | `Title On-Off` | Profile | REQUIRES_APPROVAL | DOCUMENTED | عنوان روشن-خاموش |
| 54 | `Emojiall On-Off` | Profile | REQUIRES_APPROVAL | DOCUMENTED | تنظیم همگانی ایموجی |
| 55 | `Boldall On-Off` | Profile | REQUIRES_APPROVAL | DOCUMENTED | تنظیم همگانی بولد |
| 56 | `italicall On-Off` | Profile | REQUIRES_APPROVAL | DOCUMENTED | تنظیم همگانی ایتالیک |
| 57 | `strikeall On-Off` | Profile | REQUIRES_APPROVAL | DOCUMENTED | تنظیم همگانی استرایک |
| 58 | `codeall On-Off` | Profile | REQUIRES_APPROVAL | DOCUMENTED | تنظیم همگانی کد |
| 59 | `underlineall On-Off` | Profile | REQUIRES_APPROVAL | DOCUMENTED | تنظیم همگانی آندرلاین |
| 60 | `mentionall On-Off` | Profile | REQUIRES_APPROVAL | DOCUMENTED | تنظیم همگانی امنشن |
| 61 | `fontenall On-Off` | Profile | REQUIRES_APPROVAL | DOCUMENTED | تنظیم همگانی فونت |
| 62 | `fontfaall On-Off` | Profile | REQUIRES_APPROVAL | DOCUMENTED | تنظیم همگانی فونت فارسی |
| 63 | `tagall On-Off` | Profile | REQUIRES_APPROVAL | DOCUMENTED | تنظیم همگانی تگ |
| 64 | `signall On-Off` | Profile | REQUIRES_APPROVAL | DOCUMENTED | تنظیم همگانی امضا |
| 65 | `spoilerall On-Off` | Profile | REQUIRES_APPROVAL | DOCUMENTED | تنظیم همگانی اسپویلر |
| 66 | `setremoji` | Profile | REQUIRES_APPROVAL | DOCUMENTED | تنظیم واکنش |

تعداد: 66

## نکته

- همه دستورات با `test_status = DOCUMENTED` ذخیره می‌شوند.
- دستورات **DESTRUCTIVE** یا **SPAM** حتی با تأیید صریح از موتور تست اجرا نمی‌شوند (حفاظ ایمنی).
- دستورات **REQUIRES_APPROVAL** فقط پس از تأیید مستقیم administrator قابل اجرا هستند.
- هیچ اسکریپتی برای اجرای واقعی ۶۶ دستور پیش‌ از این وجود ندارد.
