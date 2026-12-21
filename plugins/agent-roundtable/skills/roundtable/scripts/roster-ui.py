#!/usr/bin/env python3
"""Generate a local, self-contained graphical editor for bundled role policy."""
import argparse
import base64
import hashlib
import html
import os
from pathlib import Path
import re
import sys

CATALOG = Path(__file__).resolve().parents[1] / "references" / "roles.md"
ROLE_PATTERN = re.compile(r"^\| `(roundtable_[a-z0-9_]+)` \| (.*?) \|\s*$", re.MULTILINE)

CSS = """
:root{color-scheme:light dark;--bg:#f4f6fb;--paper:#fff;--text:#17293f;
--muted:#46576e;--edge:#ced7e5;--green:#145b47;--blue:#174e94;--amber:#914c0b}
*{box-sizing:border-box}[hidden]{display:none!important}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.5 system-ui,-apple-system,sans-serif}
main{max-width:1180px;margin:auto;padding:2rem clamp(1rem,4vw,3rem)}
header{border-bottom:1px solid var(--edge);margin-bottom:1.75rem;padding-bottom:1.2rem}
h1,h2,h3{line-height:1.25;margin:.45rem 0 .7rem;overflow-wrap:anywhere}
h1{font-size:clamp(2rem,4vw,3.2rem);letter-spacing:-.05em}
h2{font-size:1.45rem}p{margin:.5rem 0}section{margin:1.5rem 0}
.eyebrow{font-size:.82rem;text-transform:uppercase;letter-spacing:.13em;font-weight:650;color:var(--blue)}
.muted{color:var(--muted);font-size:.93rem}
.panel,.notice,.stat{border:1px solid var(--edge);border-radius:14px;padding:1rem;background:var(--paper)}
.grid,.budgets{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,13rem),1fr));
gap:1rem;margin:1rem 0}.stat strong{display:block;font-size:1.9rem;letter-spacing:-.04em}
.field{display:flex;flex-direction:column;gap:.45rem}input[type=number],input[type=search],input[type=file],select,textarea{
width:100%;padding:.68rem;border:1px solid var(--edge);border-radius:8px;color:var(--text);background:var(--paper);font:inherit}
input[type=checkbox]{width:1.18rem;height:1.18rem;accent-color:var(--blue)}
button{font:inherit;font-weight:650;background:var(--paper);color:var(--blue);border:1px solid var(--edge);
border-radius:8px;padding:.65rem .85rem;cursor:pointer}
button.primary{background:var(--blue);color:var(--paper);border-color:var(--blue)}
button[disabled]{opacity:.5;cursor:not-allowed}
button:focus-visible,a:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid var(--blue);outline-offset:3px}
.controls{display:flex;gap:.5rem;flex-wrap:wrap;margin:.8rem 0}
.seats{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,17rem),1fr));gap:.55rem;
list-style:none;padding:0;margin:1rem 0}.seat{border:1px solid var(--edge);border-left:4px solid var(--muted);
border-radius:10px;background:var(--paper);padding:.55rem}
.seat:has(input:checked){border-left-color:var(--green)}.seat label{display:flex;align-items:flex-start;gap:.6rem;cursor:pointer}
.seat label>span{min-width:0}.seat input{flex-shrink:0;margin:.15rem 0}.seat-title{display:block;color:var(--text);font-weight:650}
.seat small{display:block;color:var(--muted);margin:.35rem 0;font-size:.81rem;overflow-wrap:anywhere}
.seat code{display:block;font-size:.75rem;color:var(--muted);overflow-wrap:anywhere}
html{scroll-padding-block-start:6.5rem}.skip{position:absolute;inset-inline-start:1rem;top:-10rem;z-index:4;background:var(--paper);padding:.7rem}
.skip:focus{top:1rem}.nav{display:flex;flex-wrap:wrap;gap:.5rem;padding:.7rem 0;margin-bottom:.65rem}
.nav a{color:var(--blue);font-weight:700;background:var(--paper);border:1px solid var(--edge);border-radius:8px;padding:.55rem 1rem;text-decoration:none}
.nav a:hover{text-decoration:underline}.stage-label{font-size:.8rem;color:var(--blue);font-weight:700;letter-spacing:.06em;text-transform:uppercase}
.workspace-intro{max-width:68ch}.section-heading{margin-top:2rem}section{scroll-margin-top:1rem}
#summary{position:sticky;top:.5rem;z-index:2;background:var(--paper);border:1px solid var(--edge);
border-radius:12px;box-shadow:0 2px 12px #0001;padding:.75rem;display:flex;justify-content:space-between;
align-items:center;gap:1rem;flex-wrap:wrap;overflow-wrap:anywhere}
.summary-text{flex:1 1 20rem;font-size:.88rem}
.summary-text p{margin:.15rem 0}.summary-text strong{font-size:1.05rem}
.summary-actions{display:flex;gap:.5rem;flex-wrap:wrap;align-items:center}.summary-actions a{color:var(--blue);font-weight:650}
.preset-row{display:flex;align-items:end;gap:.65rem;flex-wrap:wrap}.preset-row .field{flex:1 1 15rem}
details>summary{cursor:pointer;font-weight:700;overflow-wrap:anywhere;padding:.5rem 0;color:var(--blue)}
.code-block{background:var(--bg);border:1px solid var(--edge);border-radius:8px;padding:.8rem;
font: .9rem/1.45 ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere;text-align:start;direction:ltr}
.notice strong{display:block;margin-bottom:.3rem}.notice p{margin:.25rem 0}
.handoff{border-inline-start:4px solid var(--blue)}.empty{color:var(--muted);padding:.75rem;text-align:center}
#prompt{min-height:6rem;text-align:start;unicode-bidi:plaintext}.seat{border-left:0;border-inline-start:4px solid var(--muted)}
.seat:has(input:checked){border-inline-start-color:var(--green)}
textarea{min-height:8rem;font-family:ui-monospace,monospace;font-size:.85rem}
.error{color:var(--amber);font-weight:650}.note{font-weight:650;color:var(--green)}
@media(max-width:640px),(max-height:500px){html{scroll-padding-block-start:1rem}#summary{position:static}.summary-actions{width:100%}
.summary-actions button{flex:1 1 12rem}main{padding:1rem}.nav a{flex:1;text-align:center}.preset-row button{width:100%}}
@media(prefers-color-scheme:dark){:root{--bg:#121c2a;--paper:#202d40;--text:#ebf1fa;
--muted:#c0ccdc;--edge:#46566c;--green:#8ce4c5;--blue:#a5c9ff;--amber:#ffd0a1}}
"""

# The pure policy builder can be tested independently with a JS runtime. The
# UI remains local to the loaded page and never transmits or persists choices.
JS = r"""
"use strict";
function buildPolicy(all, checked, cap, words, rounds) {
  function intValue(raw, low, high, name) {
    if (!/^[0-9]+$/.test(String(raw))) throw new Error(name + " must be a whole number.");
    const value = Number(raw);
    if (!Number.isSafeInteger(value) || value < low || value > high)
      throw new Error(name + " must be between " + low + " and " + high + ".");
    return value;
  }
  const enabled = new Set(checked);
  const policy = {mode:"all", disable: all.filter(id => !enabled.has(id)),
    max_opinion_words: intValue(words,25,1000,"Word budget"),
    challenge_rounds: intValue(rounds,0,2,"Challenge rounds")};
  if (String(cap).trim() !== "") policy.max_participants = intValue(cap,0,all.length,"Participant cap");
  return policy;
}

const TEAM_PRESETS = Object.freeze({
  product:["roundtable_product_manager","roundtable_product_designer","roundtable_ui_ux",
    "roundtable_ux_writer","roundtable_ux_researcher","roundtable_accessibility_reviewer",
    "roundtable_frontend","roundtable_qa_automation"],
  engineering:["roundtable_software_architect","roundtable_backend","roundtable_frontend",
    "roundtable_api_contract","roundtable_database_reviewer","roundtable_code_reviewer",
    "roundtable_performance_reviewer","roundtable_qa_lead"],
  security:["roundtable_security_architect","roundtable_security_reviewer","roundtable_application_security_reviewer",
    "roundtable_dependency_security","roundtable_privacy_reviewer","roundtable_secrets_management_reviewer",
    "roundtable_qa_automation"],
  database:["roundtable_database_architect","roundtable_database_reviewer","roundtable_database_migration_reviewer",
    "roundtable_database_reliability","roundtable_database_tester","roundtable_performance_reviewer",
    "roundtable_load_tester","roundtable_sre_capacity_planner"],
  quality:["roundtable_qa_lead","roundtable_qa_automation","roundtable_e2e_tester",
    "roundtable_accessibility_tester","roundtable_browser_compatibility_tester",
    "roundtable_performance_reviewer","roundtable_release_manager"]
});
function presetRoles(all, preset) {
  if (preset === "all") return all.slice();
  if (!Object.hasOwn(TEAM_PRESETS,preset)) throw new Error("Unknown team preset.");
  const members=TEAM_PRESETS[preset];
  if (!members.every(id=>all.includes(id))) throw new Error("This team preset is unavailable in this catalog.");
  return all.filter(id=>members.includes(id));
}

// Only all-mode policies are representable by this editor. Reject other planner
// features rather than silently changing selections, ranking or availability.
function parseImportedPolicy(all, raw) {
  if (typeof raw !== "string" || new TextEncoder().encode(raw).length > 65536)
    throw new Error("Policy must be at most 64 KiB.");
  let value;
  try { value=JSON.parse(raw); } catch { throw new Error("Policy is not valid JSON."); }
  if (value===null || Array.isArray(value) || typeof value!=="object")
    throw new Error("Policy must be a JSON object.");
  // JSON.parse validates syntax, but accepts duplicate keys and normalizes 2.0.
  // Scan lexemes outside strings to match the Python planner's duplicate-key
  // and integer-type checks. Nested shapes are rejected below.
  const tokens=raw.match(/"(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|[{}\[\]:,]/gs) || [];
  const keys=new Set();
  for (let i=0;i<tokens.length;i++) {
    const token=tokens[i];
    if (token.startsWith('"') && tokens[i+1]===":") {
      const key=JSON.parse(token);
      if (keys.has(key)) throw new Error("Policy contains a duplicate JSON key.");
      keys.add(key);
    }
    if (/^-?\d/.test(token) && /[.eE]/.test(token))
      throw new Error("Policy budgets must be integers, not decimals or exponents.");
  }
  const supported=new Set(["mode","disable","max_participants","max_opinion_words","challenge_rounds"]);
  if (Object.keys(value).some(key=>!supported.has(key)) || (Object.hasOwn(value,"mode") && value.mode!=="all"))
    throw new Error("This editor imports all-mode policies with disable lists and numeric budgets only. Use the CLI for manual, smart, explicit availability or enable lists.");
  const disabled=Object.hasOwn(value,"disable") ? value.disable : [];
  if (!Array.isArray(disabled) || disabled.length>all.length ||
      disabled.some(id=>typeof id!=="string" || !all.includes(id)) || new Set(disabled).size!==disabled.length)
    throw new Error("Policy contains invalid or duplicate role IDs.");
  function integer(key, fallback, low, high) {
    if (!Object.hasOwn(value,key)) return fallback;
    const result=value[key];
    if (!Number.isSafeInteger(result) || result<low || result>high)
      throw new Error("Policy budget is outside the supported whole-number range.");
    return String(result);
  }
  const excluded=new Set(disabled);
  return {checked:all.filter(id=>!excluded.has(id)),
    cap:integer("max_participants","",0,all.length),
    words:integer("max_opinion_words","120",25,1000),
    rounds:integer("challenge_rounds","1",0,2)};
}

function startUI() {
  const byId = id => document.getElementById(id);
  const seats = Array.from(document.querySelectorAll(".seat"));
  const checks = seats.map(seat => seat.querySelector("input"));
  const all = checks.map(input => input.value);
  const preset=byId("preset"), fileInput=byId("policy-file");
  const importButton=byId("import-policy");
  const search = byId("search"), filter = byId("filter"), cap = byId("cap"),
    words = byId("words"), rounds = byId("rounds");
  let current = null;
  function refresh() {
    const query = search.value.toLowerCase().trim();
    let visible = 0;
    for (let i=0;i<seats.length;i++) {
      seats[i].querySelector(".state").textContent = checks[i].checked ? "Enabled" : "Disabled";
      const match = (!query || seats[i].textContent.toLowerCase().includes(query)) &&
        (filter.value === "all" || (filter.value === "enabled") === checks[i].checked);
      seats[i].hidden = !match;
      if (match) visible++;
    }
    const selected = checks.filter(input=>input.checked).map(input=>input.value);
    byId("enabled").textContent = selected.length;
    byId("disabled").textContent = all.length - selected.length;
    byId("visible").textContent = visible + " roles shown";
    byId("empty").hidden=visible!==0;
    byId("enable-visible").disabled=visible===0;
    byId("disable-visible").disabled=visible===0;
    byId("summary-enabled").textContent=selected.length+" of "+all.length+" roles enabled";
    try {
      current = buildPolicy(all, selected, cap.value, words.value, rounds.value);
      const planned = Math.min(selected.length, current.max_participants ?? all.length);
      byId("planned").textContent = planned;
      byId("calls").textContent = planned * (1+current.challenge_rounds);
      byId("preview").value = JSON.stringify(current,null,2);
      byId("message").textContent = "";
      byId("download").disabled = false;
      byId("download-in-preview").disabled = false;
      byId("summary-plan").textContent=planned+" initial invitations · up to "+
        (planned*(1+current.challenge_rounds))+" specialist calls (planning only)";
    } catch (error) {
      current=null;
      byId("planned").textContent = "—";
      byId("calls").textContent = "—";
      byId("preview").value = "";
      byId("message").textContent = error.message;
      byId("download").disabled = true;
      byId("download-in-preview").disabled = true;
      byId("summary-plan").textContent="Invalid budget: review the error beneath the budget fields before exporting.";
    }
  }
  for (const input of checks) input.addEventListener("change",refresh);
  for (const item of [search,cap,words]) item.addEventListener("input",refresh);
  for (const item of [filter,rounds]) item.addEventListener("change",refresh);
  function toggleVisible(checked) {
    for(let i=0;i<seats.length;i++) if(!seats[i].hidden) checks[i].checked=checked;
    refresh();
  }
  function replaceSelected(ids) {
    const selected=new Set(ids);
    checks.forEach(input=>{input.checked=selected.has(input.value);});
    search.value=""; filter.value="all";
    refresh();
  }
  function actionMessage(text) { byId("action-message").textContent=text; }
  byId("apply-preset").addEventListener("click",()=>{
    try {
      const ids=presetRoles(all,preset.value);
      if (!window.confirm("Replace role selections with "+ids.length+" preset roles? Numeric budgets stay unchanged.")) return;
      replaceSelected(ids);
      actionMessage("Preset applied. Review role choices before exporting.");
    } catch (error) { actionMessage(error.message); }
  });
  importButton.addEventListener("click",async()=>{
    const file=fileInput.files && fileInput.files[0];
    if (!file) { actionMessage("Choose a JSON file first. Current policy unchanged.");return; }
    if (file.size>65536) { actionMessage("Policy must be at most 64 KiB. Current policy unchanged.");return; }
    importButton.disabled=true;
    try {
      const raw=new TextDecoder("utf-8",{fatal:true}).decode(await file.arrayBuffer());
      const candidate=parseImportedPolicy(all,raw);
      if (!window.confirm("Replace current choices and budgets with the validated imported policy?")) return;
      // Validation is complete before any control is changed.
      cap.value=candidate.cap; words.value=candidate.words; rounds.value=candidate.rounds;
      replaceSelected(candidate.checked);
      preset.value="all";
      actionMessage("Policy imported. Review the selection and budget. Nothing was executed or saved.");
    } catch (error) { actionMessage("Import refused. "+(error instanceof Error ? error.message : "Invalid policy.")+" Current policy unchanged."); }
    finally { importButton.disabled=false; }
  });
  byId("copy-prompt").addEventListener("click",async()=>{
    const prompt=byId("prompt");
    try {
      if (!navigator.clipboard || !navigator.clipboard.writeText) throw new Error("Clipboard unavailable.");
      await navigator.clipboard.writeText(prompt.value);
      byId("copy-status").textContent="Prompt copied. Replace the placeholders before pasting into a trusted Codex session.";
    } catch {
      prompt.focus();prompt.select();
      byId("copy-status").textContent="Prompt selected. Use your keyboard's Copy command.";
    }
  });
  byId("select-all").addEventListener("click",()=>{checks.forEach(input=>{input.checked=true;});refresh();});
  byId("enable-visible").addEventListener("click",()=>toggleVisible(true));
  byId("disable-visible").addEventListener("click",()=>toggleVisible(false));
  byId("restore").addEventListener("click",()=>{
    checks.forEach(input=>{input.checked=true;});
    search.value="";filter.value="all";cap.value="";words.value="120";rounds.value="1";preset.value="all";refresh();
  });
  function downloadPolicy(){
    if(!current)return;
    const blob=new Blob([JSON.stringify(current,null,2)+"\n"],{type:"application/json"});
    const url=URL.createObjectURL(blob), a=document.createElement("a");
    a.href=url; a.download="roundtable-roster.json";
    document.body.appendChild(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),2000);
  }
  byId("download").addEventListener("click",downloadPolicy);
  byId("download-in-preview").addEventListener("click",downloadPolicy);
  refresh();
}
if (typeof document !== "undefined") startUI();
""".strip()


def catalog():
    rows=ROLE_PATTERN.findall(CATALOG.read_text(encoding="utf-8"))
    if not rows or len(rows)!=len({name for name,_ in rows}):
        raise ValueError("Invalid bundled catalog")
    return rows


def render(rows=None):
    rows=catalog() if rows is None else list(rows)
    if not rows or len(rows)!=len({name for name,_ in rows}):
        raise ValueError("Invalid bundled catalog")
    digest=base64.b64encode(hashlib.sha256(JS.encode()).digest()).decode()
    csp="default-src 'none'; script-src 'sha256-"+digest+"'; style-src 'unsafe-inline'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'"
    parts=['<!doctype html><html lang="en"><head><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<meta http-equiv="Content-Security-Policy" content="'+csp+'">',
           '<title>Agent Roundtable · Local workspace</title><style>'+CSS+'</style></head><body><a class="skip" href="#plan">Skip to planning</a><main>',
           '<header><p class="eyebrow">Agent Roundtable / Local workspace</p><h1>Your decision workspace</h1>',
           '<p class="workspace-intro">Plan who should review your decision, hand off the policy to a trusted Codex session, and review actual recorded evidence. All '+str(len(rows))+' bundled roles start enabled.</p>',
           '<nav class="nav" aria-label="Workspace stages"><a href="#plan">1. Plan</a><a href="#run">2. Run in Codex</a><a href="#review">3. Review</a></nav>',
           '<div class="notice"><strong>Local planning only</strong><p>No model or network calls, telemetry, credentials, or automatic saves. This page cannot start a meeting. Native Codex account/runtime limits still apply; the optional provider API panel may incur charges.</p></div></header>',
           '<noscript><p class="notice">Local JavaScript is needed for interactive editing and export. The bundled role list is still visible.</p></noscript>',
           '<section id="plan" aria-labelledby="plan-heading"><p class="stage-label">Step 1 / Plan</p><h2 id="plan-heading">Choose roles and limits</h2>',
           '<div id="summary" aria-label="Planning summary"><div class="summary-text" aria-live="polite"><p><strong id="summary-enabled">'+str(len(rows))+' of '+str(len(rows))+' roles enabled</strong></p><p id="summary-plan">'+str(len(rows))+' initial invitations · up to '+str(len(rows)*2)+' specialist calls (planning only)</p></div>',
           '<div class="summary-actions"><a href="#policy-preview">Review JSON</a><button class="primary" type="button" id="download" disabled>Download policy JSON</button></div></div>',
           '<div class="grid" aria-label="Detailed participation plan">',
           '<div class="stat"><strong id="enabled">'+str(len(rows))+'</strong>Enabled</div>',
           '<div class="stat"><strong id="disabled">0</strong>Disabled</div>',
           '<div class="stat"><strong id="planned">'+str(len(rows))+'</strong>Maximum planned initial invitations</div>',
           '<div class="stat"><strong id="calls">'+str(len(rows)*2)+'</strong>Maximum specialist calls across rounds</div></div>',
           '<div class="panel"><div class="budgets">',
           '<label class="field" for="cap">Participant cap (optional)<input id="cap" aria-describedby="message" type="number" min="0" max="'+str(len(rows))+'" step="1" placeholder="All enabled"></label>',
           '<label class="field" for="words">Maximum opinion words<input id="words" aria-describedby="message" type="number" min="25" max="1000" step="1" value="120" required></label>',
           '<label class="field" for="rounds">Maximum challenge rounds<select id="rounds" aria-describedby="message"><option value="0">0</option><option value="1" selected>1</option><option value="2">2</option></select></label></div>',
           '<p class="muted">Planner ceilings only; host availability, relevance and authorization must still be checked. Word guidance is not a token estimate or spending limit. The cap follows bundled catalog order, not relevance ranking.</p><p class="error" id="message" role="status" aria-live="polite"></p></div>',
           '<div class="section-heading"><h3>Team presets &amp; policy import</h3><div class="panel">',
           '<p>Each team preset is a small, fixed selection of bundled roles. Applying one replaces the role selection only; your numeric limits stay unchanged. Review and edit recommendations as needed.</p>',
           '<div class="preset-row"><label class="field" for="preset">Preset to apply<select id="preset"><option value="all">All bundled roles (default)</option><option value="product">Product &amp; UX (8 roles)</option><option value="engineering">Engineering (8 roles)</option><option value="security">Security &amp; privacy (7 roles)</option><option value="quality">Quality &amp; release (7 roles)</option><option value="database">Database &amp; performance (8 roles)</option></select></label><button type="button" id="apply-preset">Apply preset</button></div>',
           '<details><summary>Import an existing policy JSON</summary><p class="muted">Only all-mode policies with disable lists and numeric budgets are supported here. Manual/smart mode, availability and enable lists require the CLI. Imported settings replace your selection and budget only after validation and confirmation; omitted values use planner defaults.</p>',
           '<label class="field" for="policy-file">Choose a local policy file<input id="policy-file" type="file" accept=".json,application/json" aria-describedby="import-help"></label><p class="muted" id="import-help">Maximum 64 KiB · no upload or storage</p>',
           '<button type="button" id="import-policy">Validate and import policy</button></details><p id="action-message" role="status" aria-live="polite">No preset or import applied.</p></div></div>',
           '<div class="section-heading"><h3>Manage roles</h3><div class="panel"><div class="budgets">',
           '<label for="search" class="field">Search names or remits<input type="search" id="search" placeholder="e.g. database, security, Flutter"></label>',
           '<label for="filter" class="field">Show roles<select id="filter"><option value="all">All roles</option><option value="enabled">Enabled</option><option value="disabled">Disabled</option></select></label></div>',
           '<div class="controls"><button type="button" id="select-all">Enable all roles</button><button type="button" id="enable-visible">Enable visible</button><button type="button" id="disable-visible">Disable visible</button><button type="button" id="restore">Restore defaults</button></div>',
           '<p id="visible" class="muted" aria-live="polite">'+str(len(rows))+' roles shown</p></div><p id="empty" class="empty" hidden>No matching roles. Clear the search or change the filter.</p><details open><summary>Show or hide individual role choices</summary><ul class="seats" aria-label="Bundled role choices">']
    for name,scope in rows:
        if not re.fullmatch(r"roundtable_[a-z0-9_]+",name):
            raise ValueError("Invalid bundled role")
        role=html.escape(name,quote=True);desc=html.escape(scope,quote=True)
        title=html.escape(name.removeprefix("roundtable_").replace("_"," ").title(),quote=True)
        parts.append('<li class="seat"><label><input type="checkbox" value="'+role+'" checked><span><span class="seat-title" dir="auto">'+title+'</span><code>'+role+'</code><small dir="auto">'+desc+'</small><small class="state">Enabled</small></span></label></li>')
    parts.extend(['</ul></details></div><div class="section-heading" id="policy-preview"><h3>Review the exported policy</h3><div class="panel">',
                  '<p>Check the JSON and use the summary button above to download it. Move the file to a private path before handing it to Codex.</p>',
                  '<label class="field" for="preview">Policy preview<textarea id="preview" readonly rows="8" dir="ltr"></textarea></label>',
                  '<button class="primary" type="button" id="download-in-preview" disabled>Download policy JSON</button>',
                  '<p class="muted">Downloading a policy does not execute it, create agents, or grant access.</p></div></div></section>',
                  '<section id="run" aria-labelledby="run-heading"><p class="stage-label">Step 2 / Run</p><h2 id="run-heading">Hand off to your trusted session</h2>',
                  '<div class="panel handoff"><h3>Native Codex workflow</h3><p>First download and review your policy. Open a trusted project in Codex, then paste the prompt below. Replace the placeholders with your topic and the actual private path to the reviewed JSON.</p>',
                  '<label class="field" for="prompt">Copy-ready instruction<textarea id="prompt" readonly rows="5" dir="auto">$roundtable — use my reviewed roster policy at /private/path/roundtable-roster.json and evaluate this decision: [your topic]. Verify role availability, preview invitations and budgets, and ask before dispatch. Use read-only review; no implementation or external requests without separate approval.</textarea></label>',
                  '<div class="controls"><button type="button" id="copy-prompt">Copy Codex prompt</button></div><p id="copy-status" role="status" aria-live="polite" class="muted">Nothing has been sent to Codex.</p></div>',
                  '<div class="panel" style="margin-block-start:1rem"><h3>Optional provider API panel</h3><p>For explicit provider-backed discussions, the separate local desktop panel requires Python with Tk and your supported provider model IDs. It uses temporary key slots, exact sharing and cost previews, and separate approvals. Provider charges may apply. This browser workspace never reads keys or opens the panel.</p>',
                  '<pre id="api-command" class="code-block" dir="ltr">python3 plugins/agent-roundtable/skills/multi-model-council/scripts/panel-ui.py</pre><p class="muted">Run commands manually from the reviewed toolkit checkout.</p></div></section>',
                  '<section id="review" aria-labelledby="review-heading"><p class="stage-label">Step 3 / Review</p><h2 id="review-heading">Review actual recorded evidence</h2>',
                  '<div class="panel handoff"><p>After a genuinely authorized meeting, supply a private report JSON snapshot from the host or optional local panel. The renderer opens that exact input and writes a new private HTML file. Open it locally; it is not a live dashboard.</p>',
                  '<pre id="report-command" class="code-block" dir="ltr">python3 plugins/agent-roundtable/skills/roundtable/scripts/render-report.py --input /private/path/report.json --output /private/path/report.html</pre>',
                  '<p>Replace both paths; the output must be a new file outside shared repositories. Examine observed coverage, missing responses, token counts when available, distinct opinions, and moderator conclusions.</p><p class="muted">Enabled does not mean selected or responded. No reported token count means unknown, not zero. Records are evidence, not execution permission.</p></div></section>',
                  '<footer class="muted">Offline workspace · bundled role IDs · no external assets, storage, requests or model calls.</footer>',
                  '<script>'+JS+'</script></main></body></html>'])
    return "\n".join(parts)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True,type=Path,help="Explicit new private HTML file")
    args=parser.parse_args(argv)
    try:
        page=render()
        fd=os.open(args.output,os.O_CREAT|os.O_EXCL|os.O_WRONLY|getattr(os,"O_NOFOLLOW",0),0o600)
        with os.fdopen(fd,"w",encoding="utf-8") as file:
            file.write(page)
    except (OSError,ValueError,UnicodeError):
        print("Cannot generate editor; check bundled catalog and choose a new writable output path.",file=sys.stderr)
        return 2
    print("Offline roster editor created. No model calls made.")
    return 0


if __name__=="__main__":
    sys.exit(main())
