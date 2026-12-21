# Example meeting prompts

Copy one of these prompts into a fresh trusted Codex session with Agent Roundtable installed. Replace the fictional details with your actual decision and describe the allowed evidence. Each prompt requests a **read-only** meeting: do not modify files, deploy, publish, spend, contact services or access sensitive data. Any implementation needs separately approved scope.

All examples are prompts, not reports from real agents. The suggested specialists are candidate roles; the moderator must confirm actual availability and report missing voices instead of manufacturing opinions.

## Mobile — Android, iOS or cross-platform

```text
$roundtable
Decision: Our fictional Android and iOS app needs reliable offline
draft editing. Compare native Kotlin/Swift with React Native or Flutter
only if those are actually feasible for our stated team and stack.
Discuss sync conflicts, accessibility, lifecycle, local storage privacy,
device coverage, and the simplest acceptance tests.
Focused mode. Invite the applicable mobile specialists, UX/accessibility,
data integrity, QA and a moderator within runtime capacity.
Report each real opinion, dissent and the moderator separately.
Use synthetic examples only. No code changes, device enrollment or uploads.
```

Possible specialists: Android/Kotlin, iOS/Swift, React Native, Flutter/Dart, accessibility and data integrity reviewers.

## Backend — Java and .NET services

```text
$roundtable
Decision: A fictional API currently runs in Java/Spring. Should the new
billing integration use the same runtime or a C#/.NET service?
Compare API contracts, transaction boundaries, compatibility, security,
operations, migration path, and team maintenance effort.
Focus on Java/Spring, C#/.NET, API/backend, database and reliability reviewers
if available. Identify unknown workload and skills rather than inventing them.
Provide separate recommendations, strongest opposing arguments and concrete
synthetic contract/transaction tests. Read-only; no service creation or deploy.
```

Possible specialists: Java/Spring, C#/.NET, API contract, database, SRE/reliability and security. If only one language is in scope, select the relevant language reviewer instead of comparing frameworks by default.

## Data engineering and database design

```text
$roundtable
Decision: Should a fictional reporting pipeline build a nightly snapshot,
consume events continuously, or query the transactional database directly?
Compare data ownership, freshness targets, reconciliation, backfill, failure
recovery, access control, and costs. Do not claim performance without measurements.
Use the data engineer, relevant database engine, event streaming, integrity,
security and reliability roles as applicable. Provide the expected output
of a replay/idempotency test with invented records and missing-evidence flags.
Read-only. No production query, SQL execution, migrations or actual data.
```

Possible specialists: data engineer, event streaming, PostgreSQL/MySQL/SQL Server as relevant, database reliability and data integrity. Use the [database guide](../docs/database.md) for deeper review.

## Architecture and infrastructure

```text
$roundtable
Full mode. Decision: For a fictional growing product, compare keeping
a modular monolith, extracting one service, or adopting event-driven
boundaries. Constraints: small team, uncertain growth, existing relational DB.
Consider API/service contracts, failure isolation, observability, deployment
complexity, queue behavior, cloud cost, security and rollback.
Each available specialist must independently state an evidence-backed
recommendation, uncertainty, failure scenarios and acceptance tests before
challenge rounds. Preserve opposing views and offer the smallest reversible
next step. No changes, provisioning, live benchmarks or production access.
```

Possible specialists: CTO, software architect, stack-specific backend, API, database, queue, platform, reliability, observability, performance, FinOps and security reviewers. Full mode plans all enabled roles; approve budget or choose an explicit shortlist. A called but irrelevant role can abstain.

## Product, design and growth

```text
$roundtable
Decision: Our fictional subscription product loses users halfway through
onboarding. Choose between shortening the flow, explaining its value better,
or allowing a skip. Treat the cause as unknown until measured.
Compare usability, accessibility, copy, activation metrics, privacy,
implementation cost, experiment design and guardrail metrics.
Consider product owner/manager, product designer, UX writer, researcher,
growth, analytics and accessibility specialists as available. Give each
independent view, assumptions and proposed tests in separate sections.
Read-only. No interface edits, campaign actions, publishing or spending.
```

Possible specialists: product owner/manager, product designer, UX writer, market researcher, growth marketer, marketing analytics and accessibility reviewer.

## Defensive security release review

```text
$roundtable
Decision: A hypothetical dependency in a fictional application has a security
advisory. Discuss how to determine whether the installed version is affected,
what preconditions matter and how to verify an approved upgrade safely.
Consider dependency security, security architecture, security review,
the relevant stack specialist, QA, release and reliability reviewers.
Use vendor references and synthetic examples only. Explain confidence limits,
missing runtime evidence, patch prioritization, normal regression checks and
rollback criteria. No exploit recreation, scanning real systems, access to
secrets, live requests, patching or deployment.
```

Possible specialists: security architect, security reviewer, dependency security, DevSecOps, QA and release manager. Do not infer exposure from a version string alone.

## A stack that has no dedicated specialist

```text
$roundtable
Decision: We have a service in a less common language. Compare a bounded
refactor with keeping the current implementation.
Select a language generalist and only relevant available architecture,
security and test roles. Confirm the actual language/toolchain version from
authorized evidence and state limitations. List missing specialist coverage
and tests that could change the decision.
No simulated specialists, file changes or external calls.
```

## فارسی — بررسی معماری

اگر راهنمای فرمان ساده در پروژه فعال نیست، به‌جای پیشوند فارسی از `$roundtable` استفاده کنید.

```text
میزگرد کامل: برای یک پروژه فرضی با تیم کوچک، معماری ماژولار یکپارچه
را با جدا کردن یک سرویس و معماری رویدادمحور مقایسه کن.
ایجنت‌های مرتبط با استک پروژه، معماری، دیتابیس، امنیت، پایداری،
هزینه و تست را براساس دسترسی واقعی انتخاب کن.
ابتدا نظر مستقل هر ایجنت، شواهد، ریسک‌ها و ابهام‌ها را جدا بنویس.
سپس اختلاف‌نظرها و پیشنهاد مدیر میزگرد را همراه با معیار پذیرش ارائه کن.
فقط بررسی کن؛ هیچ فایل یا سامانه‌ای را تغییر نده.
```

## فارسی — بررسی محصول و تجربه کاربری

```text
میزگرد: برای یک محصول فرضی بررسی کن چرا کاربران مرحله ثبت‌نام را
ناتمام می‌گذارند. کوتاه کردن فرم، بهتر کردن متن و امکان رد کردن مرحله
را مقایسه کن. علت را بدون داده قطعی فرض نکن.
متخصص‌های محصول، طراحی، UX Writing، دسترس‌پذیری و تحلیل رشد را
براساس نیاز و دسترسی واقعی انتخاب کن. نظر هرکدام، ابهام‌ها، معیار موفقیت،
ریسک و اختلاف‌نظر را جدا بنویس و در پایان پیشنهاد بده.
فقط بررسی؛ بدون تغییر کد، انتشار یا هزینه.
```

## What to do next

Compare the results with the [example report](report.example.md). If a suggested action seems useful, approve a precise implementation scope and test separately. For installation, prefix activation and troubleshooting, return to the [quick start](../docs/quickstart.md).

## QA strategy and release readiness

```text
$roundtable
Review a fictional mobile checkout release. Choose QA specialists by the
actual risks: unit logic, API and consumer contracts, integration, E2E,
mobile/browser compatibility, accessibility, concurrent updates, error
recovery and regression. Identify any missing evidence and user acceptance
criteria. Separate each real opinion from moderator conclusions; output a
prioritized test matrix with fixtures, expected outcomes and status
(proposed/not run unless verified from authorized evidence).
Read-only; do not execute tests, use real customer data or modify files.
```

See the [quality engineering guide](../docs/quality.md).
