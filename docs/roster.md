# Choose participants

Every one of the 222 bundled roles is enabled and **planned by default** for a native Roundtable. Planned does not mean dispatched, available, or responded. Native host capability, runtime limits, user approval and actual agent responses still determine execution. The planner is offline Python 3.11+ standard library, makes **zero model requests**, does not scan a project, and does not change settings.

## Quick commands

From a kit checkout:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py
```

All-mode without a cap plans 222 initial specialist calls. Confirm this substantial budget and verified host availability before dispatch. One independent opinion per participating role, concise output, then challenge rounds only when useful; the maximum specialist-call count excludes moderator or host overhead. Full-team participation and low token use are a trade-off. Never claim all roles participated if they did not.

Disable specific roles, then re-enable one in a future plan by using a reviewed policy:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --disable roundtable_brand_strategist
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --policy examples/roster-all.example.json --enable roundtable_brand_strategist
```

Manual mode includes only explicitly named roles (plus explicit enables); repeat flags:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --only roundtable_backend --only roundtable_api_tester
```

Smart mode uses an explicitly supplied ordered shortlist, not a model or keyword guess. Nonshortlisted roles remain enabled but not applicable to that plan.

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --policy examples/roster-smart.example.json
```

Pass `--max-participants 12` to cap all-mode (or any mode). Excess enabled candidates become budget-deferred, not automatically represented by a moderator. Use smart/manual mode to prioritize candidates deliberately. Default all-mode order follows the bundled catalog.

A project's installed equivalent is `.agents/skills/roundtable/scripts/roster.py`. Use the same flags and an explicit private path to a user-maintained policy; the installer does not create, discover, or overwrite private policies.

## Policy keys and previews

| Key | Meaning |
|---|---|
| `mode` | `all` (default), `manual`, or `smart`. |
| `enable`, `disable` | Exact role-ID arrays; no contradictory toggles in one policy. CLI toggles may reverse a policy choice. |
| `only` | Ordered manual allowlist, required in manual mode. |
| `shortlist` | Ordered explicitly chosen candidates, required in smart mode. |
| `available` | Optional host-verified role list; omit if unknown. An empty list means no verified roles. |
| `max_participants` | Optional participant ceiling; default all catalog roles. |
| `max_opinion_words` | Initial opinion length guidance, 25–1000; default 120. Not a token estimate or enforced API limit. |
| `challenge_rounds` | 0–2 ceiling (default 1), not mandatory. Only challenge actual substantive disagreements. |

See the [full role directory](../plugins/agent-roundtable/skills/roundtable/references/roles.md) for role IDs. Any unsupported keys, unknown IDs, invalid/duplicate values or contradictory selections are rejected. The supplied availability list is a user/host assertion; the planner does not verify it against runtime internals. Verify native host role availability before dispatch. Keep policies and actual reports private. Config input is capped at 64 KiB.

Output defaults to stdout, and contains only bundled role IDs, derived state/reason, planned order, counts, budget guidance and plan metadata. For a new private report file use `--output /path/to/roster-plan.json` (exclusive new-file write, 0600 permissions on POSIX); no overwrite. A local visualization can consume the roster. A roster alone has no actual responses, vote or token-usage data.

| State | Meaning |
|---|---|
| planned | Intended specialist; no execution yet. |
| disabled | User excluded it. |
| not_applicable | Enabled but not shortlisted for smart review. |
| unavailable | Not in supplied host-verified availability. |
| budget_deferred | Exceeds explicitly authorized participant cap. |

After actual native execution, report individual responses and failures with actual host evidence, and preserve disabled/unavailable/deferred roles as missing coverage. Don't substitute a guessed opinion or fabricated usage. The optional API council has its own explicitly authorized panel configuration and budgets, not a 222-provider automatic dispatch. See the [API panel guide](multi-model.md).
