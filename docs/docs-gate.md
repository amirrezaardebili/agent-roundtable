# Release documentation gate

Run from a reviewed Agent Roundtable checkout before publishing a release:

```sh
python3 checks/docs_gate.py
python3 -m unittest discover -s tests -p test_docs_gate.py -v
```

The gate uses only Python's standard library. It does not install tools, access
credentials, call a model, fetch external links, run documented commands, modify
files, or publish anything. The generated examples are rendered in memory from
the bundled public fixtures and compared against the committed HTML.

## What it validates

- The plugin manifest's numeric version and actual role and skill file inventories
  are the canonical release facts. The English, Persian, Arabic, simplified
  Chinese and Hindi introductory counts and current workspace versions must agree
  (including Persian digit and decimal conventions). The README introductory
  counts must agree too.
- All five guides must show the same essential install, optional routing, removal,
  graphical workspace and roster command signatures. Quoting differences are
  allowed; commands are compared as tokens, never run.
- Relative file links and inline HTML asset references in the README, contribution
  and security policies, current top-level documentation and Markdown examples
  must resolve inside the checkout. Missing, escaping and absolute local paths
  fail. Encoded traversal is checked, and resolved links must stay in the checkout.
- The committed roster workspace and visual-report HTML examples must exactly
  match the known bundled renderers using the public synthetic fixture.

Exit **0** means these mechanical checks passed; **2** means evidence is
incomplete or a consistency check failed. A pass does not certify translation
quality, accessibility, external URLs, fragment anchor correctness, all Markdown
syntax, semantic correctness of every localized paragraph, security, provider
compatibility, or actual model usage. Historical release/design documents are
not forced to announce the latest counts; linked files still need to exist.
The check does not parse arbitrary shell or HTML as executable content.

## Updating documentation for a new release

1. Update the reviewed package manifest and bundled inventories as appropriate.
2. Update the README opening counts and the five guides' opening facts and
   current workspace headings; leave historical statements explicitly historical.
3. Keep the shared core commands in all translations; if a command is deliberately
   changed, review the shared command contract and each locale together.
4. Regenerate both HTML examples with their documented local commands, targeting
   **new** paths; compare the output before intentionally replacing the committed
   public example. Never use an actual private meeting or API key.
5. Run the gate and tests. If a check fails, fix the source or docs instead of
   suppressing it; deliberate changes to the release contract need review.
6. Have a human or qualified locale reviewer inspect translations and visible
   examples. Review unfamiliar external integrations individually; no link fetch
   is part of this gate.

The tests include deliberate drift in shared commands, every locale's count and
version, missing/escaping local links, and stale generated content. These are
offline consistency tests, not live integration or translation evaluation.
