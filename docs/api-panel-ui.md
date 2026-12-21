# Local model panel setup (optional desktop UI)

The optional Tk panel includes an in-memory UI language selector for English, Persian, Arabic, Simplified Chinese and Hindi. A language change invalidates prior previews and consent, without changing provider/model IDs or entered keys; review and approve again before calls. Reports remain in their original language. Tk availability and native right-to-left shaping vary by platform.
This desktop editor is a local Python/Tk window for the **optional API-backed panel**, separate from the native roster editor and graphical session report. Use it when you want to configure several provider/model roles without manually creating JSON or typing secrets in a shell.

## Start

From a reviewed kit checkout run:

```sh
python3 plugins/agent-roundtable/skills/multi-model-council/scripts/panel-ui.py
```

Python must provide Tk support and a working local graphical display. If Tk or a display is unavailable, the script returns an error and the [existing text-only council CLI](multi-model.md) remains available. No server, remote browser, model list discovery or external assets are needed to open the setup UI.

## Steps

1. **Configure panel:** pick 2–8 enabled specialist roles. Enter unique role labels, choose OpenAI, Anthropic, Gemini, xAI/Grok or DeepSeek, and enter the exact model ID supported by your account. Multiple roles can use different model IDs (including the same provider). Select which roles should receive critiques, and add a separate moderator. Unchecked, fully configured roles are shown as disabled; unchecked rows without a model ID are omitted.
2. **Choose ceilings:** discussion mode, 0–2 challenge rounds, 256–2048 max generated output tokens per call, and 3–25 total planned request ceiling. These are bounds, not prices, measured consumption or a monetary spending limit. Input tokens may also be billed. Under **Optional review policy**, choose any combination of blind peer review, structured evidence, or a reported-token stop. All are off by default; the optional stop accepts a positive whole number of 1–12 ASCII digits in the GUI (blank disables it). Blind review hides peer role, provider and model labels in critique only; peer text may still identify its author, and the moderator retains real labels. Structured evidence is requested and displayed as unverified, not independently checked. The reported-token threshold is checked between calls using actual comparable reported usage: reaching it or encountering unknown/conflicting comparable usage prevents subsequent calls. A request in flight may overshoot it, so this is not a hard input-token or billing limit. Both preview and final confirmation show the exact settings and these caveats; changing any control invalidates approval. Rendering does not make additional model calls.
3. **Enter keys:** the five masked provider slots are local to the current process. Enter keys for enabled participants and the moderator only. The GUI does not read unrelated environment variables, credential files or saved keys. It does not store or export entered keys, nor include them in report text. This is in-process temporary use, not a password manager or a guarantee of secure memory erasure.
4. **Review and approve:** enter a non-confidential/shareable topic on the second tab. Generate an offline preview containing exact active models, roles, topic, named providers and request ceilings. Local preflight identifies missing or invalid required provider key slots, model ID format, and request ceilings before approval; it does not verify remote model availability or credentials. A refused preflight performs zero requests and preserves other typed key slots, without echoing their values. Review the entire preview, explicitly confirm the topic and authorize peer-sharing, retention and possible charges. Any edit to the panel, topic or key slots invalidates the prior preview and both consents, even if the field is changed back; review again before running. The Run button remains unavailable until the exact preview and both approvals are current. The final **Run approved panel once** confirmation is necessary before any request.
5. **See the report:** the existing validated council engine runs in a worker thread; all GUI updates occur on the main thread. The UI prevents another run while current requests are outstanding. Key slots are cleared when starting and again on completion. Actual response text, unavailable responses and usage are displayed inertly; no automatic retry, save or external sharing. If desired, choose **Save private JSON…** or **Save private HTML…**, confirm the private data warning, and select a new path outside Git checkouts and shared directories. JSON preserves the defensive-redacted engine data; HTML renders the same recorded states, usage and moderator result locally using the existing offline renderer, without creating an intermediate JSON file or making another request. Existing files are never overwritten; POSIX mode is 0600. A generic check rejects recognized Git checkout paths, but cannot prove a folder is private. Keep reports out of shared folders and review their access.

Your entered topic and bounded peer-response excerpts will be sent only to the named, configured external providers after approval. Keep the topic non-confidential; provider billing and retention policies apply. The model council does not browse, scan projects, execute tools or grant implementation permission. Use only a specific, reviewed provider account/model and do not infer actual independent host participation from this API panel.

For the optional CLI route to view an exported JSON, use the [offline visual report renderer](visual-report.md):

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/render-report.py --input /private/path/panel-report.json --output /private/path/panel-report.html
```

No additional model requests are made.

## Verification limits

The offline tests exercise the real Python validation and council integration with an injected fake response function, including consent refusal, disabled roles, key-slot selection, secret redaction, and preview without requests. Tests verify a missing required key is named without reading unrelated slots or modifying other entries, and a synthetic redacted report can be exported directly to HTML or JSON and rendered offline with the same coverage; changed inputs invalidate approval. They also check no overwrite and refusal of a Git repository path. No real API credentials or requests were used. Tk was importable in the development environment, but no graphical display was available there, so desktop interaction and live provider/account behavior were not verified end to end.
