# Portable multilingual workspace Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Local-first, multilingual workspace, portable host export and verified fixes.
**Architecture:** Independent roster UI, report and MCP UI, portable exporter, core installer/API and release evidence changes; combine on an isolated branch and validate exact source against synthetic fixtures.
**Tech Stack:** Python 3.11+, static HTML/CSS/JavaScript, local Git and existing CI.
**Spec:** [Design](../specs/2026-12-21-v010-portable-workspace-design.md)

## Global constraints
No new runtime or paid dependencies. No provider calls, telemetry, global settings changes, or automatic dispatch. Use synthetic fixtures and canonical role IDs; do not represent plans or fixture records as actual executions. Preserve prior release content and unrelated project files.

## Review focus
Invalid localized digits must never expand a role budget; untrusted aggregate/status or tokens must not be certified; existing modified owner files must survive removal; dirty index flags must not bypass provenance; portable export cannot overwrite an existing destination or imply live support.

## Task 1: Roster workspace
- [ ] Add regressions for locale completeness/direction and nonblank invalid/Unicode digit inputs, retain exact policy import/export.
- [ ] Update the roster renderer, layout and example. Test all five locale controls, mobile and desktop, no extra network requests.
- [ ] Run all existing offline tests and browser smoke; commit scoped changes.

## Task 2: Evidence views and MCP
- [ ] Reproduce contradictory report and impossible token counters, add strict reconciliation tests.
- [ ] Localize the graphical views, retain protocol/text fallback, preserve inert opinions, enforce CSP.
- [ ] Run renderer, stdio and actual browser fixtures; commit scoped changes.

## Task 3: Host compatibility and cloud design
- [ ] Test portable export, preview/apply, collision/path safety and host-specific output.
- [ ] Document exact supported host features, manual setup and unknown physical-host results; write design-only self-hosted architecture.
- [ ] Run export entrypoint and offline tests; commit scoped changes.

## Task 4: Core integrity
- [ ] Reproduce ownership tampering, oversized prompt truncation and bounded malformed provider response; implement minimal fixes.
- [ ] Verify unchanged existing installation/removal and synthetic API paths; commit scoped changes.

## Task 5: Release evidence
- [ ] Reproduce modified tracked file ignored by index flags; validate source byte/mode evidence across platforms.
- [ ] Run provenance, safety and full test suite; commit scoped changes.

## Task 6: Integration
- [ ] Integrate scoped commits; update package version and five guides, generate public synthetic examples, verify docs.
- [ ] Inspect diff, run complete offline unit tests and browser tests, run secret scan.
- [ ] Push validation branch only; verify all hosted jobs on exact candidate SHA before advancing main/tag.
- [ ] Update the local installed plugin and only previously owned unchanged project installs; report blockers rather than overwrite custom files. Verify version and MCP entrypoint.
