# Release notices / اعلان نسخه‌های جدید

Agent Roundtable does not automatically check, download or install updates. A local-first workflow means you decide when to use network access or change your project.

## English

### Subscribe to public releases

Open the [official GitHub repository](https://github.com/amirrezaardebili/agent-roundtable). If you want release-only notifications from GitHub:

1. Sign into your own GitHub account.
2. Choose **Watch → Custom → Releases**, then save. Leave other notification categories unchecked if you want releases only.
3. Review each [published stable release](https://github.com/amirrezaardebili/agent-roundtable/releases) before deciding whether to upgrade.

[GitHub notification settings](https://docs.github.com/en/subscriptions-and-notifications/get-started/configuring-notifications) manage notification preferences and delivery. No registration, email address or account access is requested by Roundtable. You can unsubscribe from GitHub whenever you want.

### Check manually

From a reviewed kit checkout:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/update-check.py
```

Or from a project where the kit is already installed:

```sh
python3 .agents/skills/roundtable/scripts/update-check.py
```

These commands are offline. They report the version embedded in the installed checker (0.13.0 for this candidate), the official release link and subscription instructions, not the latest remote version. A different concurrently installed kit may have a different version.

If you explicitly want to query GitHub, add `--check`:

```sh
python3 .agents/skills/roundtable/scripts/update-check.py --check
```

Use the checkout path instead if running from the kit checkout. On Windows use `py -3` when appropriate. The optional command performs a single unauthenticated HTTPS GET to `api.github.com/repos/amirrezaardebili/agent-roundtable/releases/latest`. It sends no source, project data, keys or authentication; ordinary connection metadata is inherent to HTTPS. TLS verifies the server certificate and hostname using ordinary system trust-store settings (including standard certificate-path settings where supported); it does not enable TLS key logging or look up application credentials. The request has a connection timeout and bounded response, follows no redirects, and verifies a stable tag and canonical link. It does not retry, store state, add telemetry, download code, schedule a check or change files.

The checker says whether the embedded version is older than, matches, or is newer than the stable release returned by GitHub. If a request fails or metadata is malformed, the result is **unknown**, not proof you're on the latest version (exit status 2). A successful check returns 0. Review the release before any [project-specific installation action](quickstart.md); the checker never upgrades automatically.

## فارسی

### اعلان انتشار نسخه جدید

از [مخزن رسمی GitHub](https://github.com/amirrezaardebili/agent-roundtable)، با حساب خودتان وارد شوید و **Watch → Custom → Releases** را فعال کنید. اگر فقط اعلان انتشار نسخه را می‌خواهید، دسته‌های دیگر را انتخاب نکنید. تنظیم و تحویل این اعلان‌ها با GitHub است؛ Roundtable ایمیل یا دسترسی حساب شما را درخواست نمی‌کند. هر زمان می‌توانید اعلان را لغو کنید.

### بررسی دستی و اختیاری

در پوشه پروژه‌ای که Roundtable نصب شده است، فرمان آفلاین زیر نسخه نصب‌شده را نمایش می‌دهد:

```sh
python3 .agents/skills/roundtable/scripts/update-check.py
```

در نسخه دانلودشده مخزن، مسیر فایل `plugins/agent-roundtable/skills/roundtable/scripts/update-check.py` است. برای بررسی اختیاری آخرین نسخه پایدار، فقط در صورت تمایل به اتصال اینترنت، این فرمان را با `--check` اجرا کنید:

```sh
python3 .agents/skills/roundtable/scripts/update-check.py --check
```

فقط یک درخواست عمومی HTTPS به API رسمی GitHub ارسال می‌شود. هیچ کد، کلید، اطلاعات پروژه یا احراز هویتی ارسال نمی‌شود؛ متادیتای معمول اتصال اینترنت طبق سازوکار HTTPS وجود دارد. اعتبار گواهی و نام میزبان با تنظیمات عادی مرجع اعتماد سیستم بررسی می‌شود و ثبت کلیدهای TLS فعال نمی‌شود. هیچ به‌روزرسانی خودکار، دانلود، نصب، ثبت اطلاعات یا اجرای پس‌زمینه انجام نمی‌شود. اگر درخواست با خطا روبرو شود یا پاسخ معتبر نباشد، نتیجه «نامشخص» است؛ به این معنی نیست که حتماً آخرین نسخه را دارید. [نسخه‌های منتشرشده](https://github.com/amirrezaardebili/agent-roundtable/releases) را بررسی کنید و فقط با تصمیم خودتان نصب را به‌روزرسانی کنید.
