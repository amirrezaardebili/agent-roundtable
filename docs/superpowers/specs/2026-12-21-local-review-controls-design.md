# Local review controls and session visibility

## Intent
Make the developer decision-review kit more useful without turning it into an autonomous implementation service. Selected enhancements: blind peer-review option, structured evidence, local history and safe manual continuation, between-call usage stopping, and a lightweight visual meeting timeline.

## Approaches considered
- Keep the existing local-first, Python-standard-library design and add opt-in controls and offline tooling. Selected: preserves the package size, safety boundaries, and existing workflows.
- Adopt a general-purpose agent orchestration framework and server. Not selected: adds dependencies and execution surface, risks unnecessary token calls.
- Only improve static documentation. Not selected: users need useful working controls, not just advice.

Prior art: [LLM Council](https://github.com/karpathy/llm-council) for blind review; [LLM Roundtable](https://github.com/dinhkarate/llm-roundtable) for separating evidence from assumptions; [AutoGen state management](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/state.html) for explicit session state; [AgentsScope](https://github.com/PxA-Labs/AgentsScope) for visible call order. These are inspirations, not dependencies or copied implementations.

## Requirements
- All API controls optional and backward-compatible: blind_peer_review, structured_evidence and optional positive max_reported_tokens. No added model calls for any new feature. Do not disclose peer metadata during blind critique; peers can still self-identify in untrusted text; the original report preserves attribution and moderator evidence. Do not claim anonymity.
- Evidence separates supplied facts/sources, inference, assumption, unknowns and proposed acceptance checks. Claims from models are unverified; preserve invalid/unstructured responses and actual raw report text, not imaginary votes, sources or agreement.
- Stop subsequent paid calls when actual comparable accumulated reported token count reaches the selected threshold or attempted usage becomes unknown/conflicting. The current in-flight response may overshoot; not an invoice cap, input limit or exact prediction. Missing stages remain unattempted and outcome incomplete; no auto-retry or synthesis after budget stop.
- History is opt-in, explicitly selected report only, locally stored minimal allowlisted metadata in private new immutable snapshots. No raw topic, answers, keys, arbitrary private labels, model/provider identifiers, hidden log collection or network. Validate bounded size, integrity, path and permissions. Snapshot digest is corruption detection, not authentication. Continuation emits an advisory manual review plan, not model calls and not automatic re-execution. Unknown/failed work is not silently retried.
- Local view shows stage order, actual evidence state and usage coverage with no extra network/model calls and no invented times. Accessible, responsive, five languages including RTL. Show snapshot vs live clearly.
- UI controls: masked keys remain memory-only; changing requested policies invalidates consent. Preview budget, costs and limitations before separate consent. No provider/API calls in tests.
- Python 3.11+ stdlib, existing installer ownership and local host surfaces. No new dependencies, hosted cloud, changes to real projects, production systems or other unapproved environments. No deployment, no automatic user operations. Public source only. No copying private setup.

## Verification
Synthetic unit tests and offline browser/Tk fixtures, existing release evidence and six CI matrix jobs. No live-provider or real-host dispatch/capacity claims. Publish only after tests and exact source review. Distinguish source publication from deployment.

## Project adaptation (approved addition)
After installation/first review, provide a fast, deterministic, explicitly scoped project profile from bounded allowlisted local framework/build markers. Do not execute project code, scan secrets, send source, persist private identifiers or silently modify configuration. Recommend relevant native role IDs and skills in a capped smart plan; preserve the user's default enabled roster and require actual availability/approval. Do not claim measured token savings. A suggestion is not an automatic application performance change. Any separately authorized local installation must update only owned toolkit files, preserve user changes, and never imply approval for unrelated code or environment changes.
