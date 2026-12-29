# 🗄 طرح دیتابیس

نسخه طرح: **۱** (نسخهٔ Alembic فعلی)

تعداد جداول: **۱۸**

## جداول

| جدول | کاربرد | کلید |
|---|---|---|
| `administrators` | مدیران مجاز | id (PK) |
| `telegram_accounts` | حساب مجاز MTProto | id (PK) |
| `connected_bots` | ربات‌های متصل | id (PK) |
| `commands` | کاتالوگ دستورات | id (PK) |
| `command_arguments` | آرگومان‌های هر دستور | id (PK) |
| `command_tests` | نتیجهٔ تست هر دستور | id (PK) |
| `interaction_sessions` | جلسات تعامل | id (PK) |
| `interaction_events` | رویدادهای نشست | id (PK) |
| `messages` | پیام‌ها آرشیو شده | id (PK) |
| `keyboards` | کیبوردهای پیام | id (PK) |
| `keyboard_rows` | ردیف‌های کیبورد | id (PK) |
| `keyboard_buttons` | دکمه‌های کیبورد | id (PK) |
| `menus` | درخت منو | id (PK) |
| `menu_relationships` | روابط منوها | id (PK) |
| `media_files` | فایل‌های رسانه‌ای | id (PK) |
| `system_logs` | لاگ‌های سیستم | id (PK) |
| `exports` | تاریخچهٔ خروجی‌ها | id (PK) |
| `database_versions` | نسخه طرح | id (PK) |

## جدول `administrators`

| ستون | نوع | توضیح |
|---|---|---|
| `id` | INTEGER PK | کلید |
| `telegram_id` | INTEGER UNIQUE | شناسه عددی تلگرام |
| `label` | VARCHAR(128) | نام‌بردن |
| `role` | VARCHAR(32) | primary/secondary/viewer |
| `is_active` | BOOLEAN | وضعیت فعّال |
| `added_by` | INTEGER | شناسهٔ افزودن‌کننده |
| `created_at` | DATETIME | زمان ساخت |
| `last_seen_at` | DATETIME | آخرین دیده شدن |

## جدول `telegram_accounts`

| ستون | نوع | توضیح |
|---|---|---|
| `id` | INTEGER PK | |
| `name` | VARCHAR(128) | نام |
| `phone_masked` | VARCHAR(64) | آخرین ۴ رقم |
| `api_id` | INTEGER | API ID |
| `encrypted_session` | TEXT | رمزنگاری شده (Fernet) |
| `encryption_version` | INTEGER | نسخه رمزنگاری |
| `status` | VARCHAR(32) | متصل/قطع/غیرفعال |
| `last_seen_at` | DATETIME | آخرین مشاهده |
| `two_step_enabled` | BOOLEAN | ✅فقط وضعیت، نه رمز |
| `created_at` | DATETIME | |
| `revoked_at` | DATETIME | زمان لغو |

## جدول `commands`

| ستون | نوع | توضیح |
|---|---|---|
| `id` | INTEGER PK | |
| `bot_id` | INTEGER FK → connected_bots.id | |
| `command_key` | VARCHAR(64) UNIQUE(bot_id, command_key) | کلید منحصر به فرد |
| `name` | VARCHAR(128) | نام |
| `original_syntax` | VARCHAR(256) | نحو اصلی |
| `persian_description` | TEXT | توضیح فارسی |
| `english_description` | TEXT | توضیح انگلیسی |
| `arguments_json` | TEXT | JSON آرگومان‌ها |
| `category` | VARCHAR(64) | دسته |
| `expected_behavior` | TEXT | رفتار انتظار |
| `actual_behavior` | TEXT | رفتار واقعی |
| `expected_response` | TEXT | پاسخ انتظار |
| `actual_response` | TEXT | پاسخ واقعی |
| `required_permissions` | TEXT | مجوزها |
| `safety_class` | VARCHAR(32) | SAFE/... |
| `test_status` | VARCHAR(32) | DOCUMENTED/... |
| `last_tested_at` | DATETIME | آخرین تست |
| `error_info` | TEXT | جزئیات خطا |
| `evidence` | TEXT | مستندات |
| `source_post_id` | VARCHAR(64) | پست منبع |
| `notes` | TEXT | |
| `created_at` | DATETIME | |
| `updated_at` | DATETIME | |

## جدول `command_tests`

| ستون | نوع | توضیح |
|---|---|---|
| `id` | INTEGER PK | |
| `command_id` | INTEGER FK | |
| `result` | VARCHAR(32) | TESTED_OK/ERRORS/... |
| `details_json` | TEXT | JSON جزئیات |
| `error_info` | TEXT | جزئیات خطا |
| `executed_by` | INTEGER | شناسهٔ اجرا کننده |
| `created_at` | DATETIME | |

## جدول `messages`

| ستون | نوع | توضیح |
|---|---|---|
| `id` | INTEGER PK | |
| `session_id` | INTEGER FK | جلسهٔ تعامل |
| `source` | VARCHAR(16) | bot/user/admin |
| `telegram_message_id` | INTEGER | شناسهٔ تلگرام |
| `chat_id` | INTEGER | |
| `text` | TEXT | |
| `entities_json` | TEXT | |
| `media_type` | VARCHAR(32) | |
| `media_caption` | TEXT | |
| `raw_json` | TEXT | دادهٔ خام |
| `created_at` | DATETIME | |

## جدول `keyboards` / `keyboard_rows` / `keyboard_buttons`

سلسله‌مراتب: messages → keyboards → keyboard_rows → keyboard_buttons.

## جدول `menus` / `menu_relationships`

- `menus.parent_id` → شاخه‌های درخت منو
- `menu_relationships.from_menu_id` / `to_menu_id` — روابط

## جدول `media_files`

| ستون | نوع |
|---|---|
| `id` PK | |
| `message_id` FK → messages.id | |
| `media_type` | VARCHAR(32) |
| `file_id` | VARCHAR(256) |
| `size_bytes` | INTEGER |
| `dimensions` | VARCHAR(64) |
| `caption` | TEXT |
| `stored_path` | VARCHAR(512) |
| `created_at` | DATETIME |

## جدول `system_logs`

| ستون | نوع |
|---|---|
| `id` PK | |
| `level` | VARCHAR(16) |
| `message` | TEXT |
| `source` | VARCHAR(64) |
| `context_json` | TEXT |
| `created_at` | DATETIME |

## جدول `exports`

| ستون | نوع |
|---|---|
| `id` PK | |
| `export_type` | VARCHAR(32) |
| `format` | VARCHAR(16) |
| `file_path` | VARCHAR(512) |
| `size_bytes` | INTEGER |
| `created_by` | INTEGER |
| `created_at` | DATETIME |

## جدول `database_versions`

| ستون | نوع |
|---|---|
| `id` PK | |
| `schema_version` | VARCHAR(32) |
| `applied_at` | DATETIME |

## ارجاعات (FK)

```
commands ─ bot_id → connected_bots.id
command_arguments ─ command_id → commands.id
command_tests ─ command_id → commands.id
interaction_sessions ─ telegram_account_id → telegram_accounts.id
interaction_events ─ session_id → interaction_sessions.id
messages ─ session_id → interaction_sessions.id
keyboards ─ message_id → messages.id
keyboard_rows ─ keyboard_id → keyboards.id
keyboard_buttons ─ row_id → keyboard_rows.id
menus ─ parent_id → menus.id (self-referencing)
menus ─ keyboard_id → keyboards.id
menu_relationships ─ from_menu_id → menus.id
menu_relationships ─ to_menu_id → menus.id
media_files ─ message_id → messages.id
```

## ایندکس‌ها

- `administrators.telegram_id` UNIQUE
- `commands(bot_id, command_key)` UNIQUE
- `commands.category`, `commands.test_status` (indexes)
- `command_tests.command_id`
- `interaction_sessions.telegram_account_id`
- `interaction_events.session_id`
- `messages.session_id`, `messages.source`
- `menus.parent_id`
- `menu_relationships.from_menu_id`
- `system_logs.created_at`
