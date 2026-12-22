# Offline performance checks

Compare the workspace and HTML report against a trusted, unmodified
v0.12.1 checkout. Run this from the candidate checkout with Python and
optional-for-runtime Node installed:

```sh
python -B tests/benchmark_offline.py --baseline /path/to/trusted-v0.12.1
python -B -m unittest discover -s tests -q
python -B checks/release_evidence.py
```

The benchmark uses 222 bundled roles and 444 fictional attempts. Compare
HTML bytes, paired median Python rendering duration and traced peak Python
allocations. Traced allocations are not browser or process memory. The Node
fixture measures simulated event-handler work and label writes; it does not
measure page load, layout, paint, or perceived speed. Run
`python -B tests/browser_workspace_smoke.py` separately on a host with a
working sandboxed Chrome/Chromium for real browser behavior.

Reports for supplied, synthetic populated, and missing-attempt fixtures must
be byte-identical in English, Persian, Arabic, Simplified Chinese, and Hindi.
The exhaustive Unicode regression also compares the new escaping against the
previous character policy. All roles remain enabled by default; budget edits
no longer rewrite role labels, search no longer rewrites unchanged labels,
and changing one role updates its label while retaining policy validation.
No model prompts, challenge rules, decision-readiness rules, network policy,
or token accounting change. This suite does not measure token savings or
production capacity.
