# How a Roundtable meeting works

The moderator coordinates a decision, not an unrestricted swarm. A user chooses participants, reviews the budget and approves actual dispatch. A meeting remains read-only until separate authorization of another action.

```mermaid
flowchart TD
    A["User: decision, boundaries"] --> B["Roster preview · all enabled by default"]
    B --> C["Owner: toggle roles, approve budget"]
    C --> D["Independent opinions · concise batches"]
    D --> E{"Material disagreement?"}
    E -->|"Yes · approved round cap"| F["Only relevant peers challenge"]
    E -->|"No"| G["Moderator synthesis"]
    F --> G
    G --> H["Private JSON / Markdown report"]
    H --> I["Local HTML viewer · zero extra model calls"]
    G --> J["Separate approval before implementation or testing"]
```

1. **User:** supplies the goal and allowed evidence. All 250 roles are enabled and planned by default; disable, manually select or opt into focused smart shortlist with [the roster planner](roster.md).
2. **Moderator:** verifies real host availability and capacity, previews initial calls and round/word caps, confirms substantial budget. A role marked planned is not a response.
3. **Specialists:** each available authorized participant contributes independently. Short evidence, recommendation, concrete counterclaim and test that could falsify its position; a legitimate abstention is a response only if actually returned.
4. **Critique:** a bounded round only for conflicting views; use compact excerpts, not broadcasts of the whole transcript. Keep each material objection attributed, with the evidence/test needed to close it. Agreement alone never closes it; preserve open objections at the round or budget cap. Avoid duplicating work.
5. **Moderator:** compares evidence, risks, options, acceptance tests and unknowns. Disclose declined, unavailable, deferred and unsuccessful participation. Show actual token metadata if available. Separate delivery coverage and decision readiness: HOLD for missing evidence or unresolved issues, UNKNOWN if not assessable, REVIEW_REQUIRED for adequately structured but unverified advice. Agreement is not truth or closure. No extra round without separate owner approval.
6. **Viewer:** render the real report or planned roster locally using the [visual meeting report](visual-report.md). The offline graphic costs no further inference tokens and is a snapshot, not live monitoring.
7. **Next action:** separately approve exact scope and execution. [Safe workflows](safe-workflows.md) and [load readiness](load-testing.md) check evidence without starting any operation.

The optional externally billed API council is separately configured and limited to eight enabled participants plus a moderator. It cannot automatically convene 250 providers and has no access to the private repository.

## Optional local review controls

Use the [project profile](project-profile.md) to suggest a capped team from an explicit trusted project root, without disabling the full roster. For an optional API panel, [blind critique, structured evidence and reported-token stopping](multi-model.md) change only the reviewed request policy. After a session, [private history](session-history.md) records selected metadata and generates a manual continuation plan; it never initiates or retries a model call. The visual timeline displays supplied record order, not live processing.
