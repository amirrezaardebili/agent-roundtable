# Database design and evidence review

Use Agent Roundtable for a decision before changing schema or data. Example:

> $roundtable -- topic: Model a fictional library's loans in PostgreSQL. Read-only. Compare constraints and indexes, concurrency, tenant boundaries, migration and recovery. Include independent database specialists and QA.

Select the database architect for ERD, data ownership and invariants; PostgreSQL or MySQL specialist for exact-version plans and locks; migration reviewer for rollout/backfill/recovery; reliability for capacity, RPO/RTO and restore tests; security reviewer for tenant isolation, binding, audit and least privilege. Reuse data integrity and QA roles. These are review briefs, not autonomous database connections.

## Offline checklist

From the kit checkout:

```sh
python3 plugins/agent-roundtable/skills/database-gate/scripts/check-review.py < plugins/agent-roundtable/skills/database-gate/example.json
```

From an installed project use `.agents/skills/database-gate/scripts/check-review.py`. Supply a JSON review with engine/version/scope, one or more kinds (design, query, migration, reliability, security), and the applicable independent checks and evidence descriptions. The bundled example is entirely fictional, not proof of a deployment. See the [skill](../plugins/agent-roundtable/skills/database-gate/SKILL.md) and [example](../plugins/agent-roundtable/skills/database-gate/example.json).

Exit 0: checklist complete; 10: hold; 2: missing or invalid evidence. The harness evaluates declared statuses, not SQL or truth of evidence. It uses stdin only, does not connect to databases, write files, scan projects, send data or authorize changes. Do not paste credentials or real customer data. Keep actual review evidence private. Run actual version-matched tests only in a separately authorized environment and keep normal CI and human release approval.

Engine references: [PostgreSQL docs](https://www.postgresql.org/docs/), [MySQL docs](https://dev.mysql.com/doc/refman/), [Laravel docs](https://laravel.com/docs), [Go database docs](https://go.dev/doc/database/).

## Optional tools

Install only after separate review using trusted distribution packages. For example, macOS Homebrew provides [SQLFluff](https://formulae.brew.sh/formula/sqlfluff), [pgFormatter](https://formulae.brew.sh/formula/pgformatter), and [tbls](https://formulae.brew.sh/formula/tbls). No binaries are bundled or automatically installed. SQLFluff checks syntax/style with a selected dialect; raw templater and explicit configuration reduce unsafe templating. pgFormatter formats PostgreSQL SQL to stdout; no in-place edits without approval. tbls generates schema documentation and diagrams from a database, so use an explicit synthetic disposable local SQLite file unless a separate approved test environment exists. Never use production DSNs, credentials, or upload generated schema. The tools do not establish correctness, migration safety, security or measured performance.
