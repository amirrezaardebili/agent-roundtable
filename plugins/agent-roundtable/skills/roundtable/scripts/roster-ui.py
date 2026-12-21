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
.field{display:flex;flex-direction:column;gap:.45rem}input[type=number],input[type=search],select,textarea{
width:100%;padding:.68rem;border:1px solid var(--edge);border-radius:8px;color:var(--text);background:var(--paper);font:inherit}
input[type=checkbox]{width:1.18rem;height:1.18rem;accent-color:var(--blue)}
button{font:inherit;font-weight:650;background:var(--paper);color:var(--blue);border:1px solid var(--edge);
border-radius:8px;padding:.65rem .85rem;cursor:pointer}
button.primary{background:var(--blue);color:var(--paper);border-color:var(--blue)}
button[disabled]{opacity:.5;cursor:not-allowed}
button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid var(--blue);outline-offset:3px}
.controls{display:flex;gap:.5rem;flex-wrap:wrap;margin:.8rem 0}
.seats{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,17rem),1fr));gap:.55rem;
list-style:none;padding:0;margin:1rem 0}.seat{border:1px solid var(--edge);border-left:4px solid var(--muted);
border-radius:10px;background:var(--paper);padding:.55rem}
.seat:has(input:checked){border-left-color:var(--green)}.seat label{display:flex;align-items:flex-start;gap:.6rem;cursor:pointer}
.seat input{flex-shrink:0;margin:.15rem 0}.seat-title{display:block;color:var(--text);font-weight:650}
.seat small{display:block;color:var(--muted);margin:.35rem 0;font-size:.81rem;overflow-wrap:anywhere}
.seat code{display:block;font-size:.75rem;color:var(--muted);overflow-wrap:anywhere}
textarea{min-height:8rem;font-family:ui-monospace,monospace;font-size:.85rem}
.error{color:var(--amber);font-weight:650}.note{font-weight:650;color:var(--green)}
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

function startUI() {
  const byId = id => document.getElementById(id);
  const seats = Array.from(document.querySelectorAll(".seat"));
  const checks = seats.map(seat => seat.querySelector("input"));
  const all = checks.map(input => input.value);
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
    try {
      current = buildPolicy(all, selected, cap.value, words.value, rounds.value);
      const planned = Math.min(selected.length, current.max_participants ?? all.length);
      byId("planned").textContent = planned;
      byId("calls").textContent = planned * (1+current.challenge_rounds);
      byId("preview").value = JSON.stringify(current,null,2);
      byId("message").textContent = "";
      byId("download").disabled = false;
    } catch (error) {
      current=null;
      byId("planned").textContent = "—";
      byId("calls").textContent = "—";
      byId("preview").value = "";
      byId("message").textContent = error.message;
      byId("download").disabled = true;
    }
  }
  for (const input of checks) input.addEventListener("change",refresh);
  for (const item of [search,cap,words]) item.addEventListener("input",refresh);
  for (const item of [filter,rounds]) item.addEventListener("change",refresh);
  function toggleVisible(checked) {
    for(let i=0;i<seats.length;i++) if(!seats[i].hidden) checks[i].checked=checked;
    refresh();
  }
  byId("select-all").addEventListener("click",()=>{checks.forEach(input=>{input.checked=true;});refresh();});
  byId("enable-visible").addEventListener("click",()=>toggleVisible(true));
  byId("disable-visible").addEventListener("click",()=>toggleVisible(false));
  byId("restore").addEventListener("click",()=>{
    checks.forEach(input=>{input.checked=true;});
    search.value="";filter.value="all";cap.value="";words.value="120";rounds.value="1";refresh();
  });
  byId("download").addEventListener("click",()=>{
    if(!current)return;
    const blob=new Blob([JSON.stringify(current,null,2)+"\n"],{type:"application/json"});
    const url=URL.createObjectURL(blob), a=document.createElement("a");
    a.href=url; a.download="roundtable-roster.json";
    document.body.appendChild(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),2000);
  });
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
           '<title>Agent Roundtable · Roster control</title><style>'+CSS+'</style></head><body><main>',
           '<header><p class="eyebrow">Agent Roundtable / Offline policy editor</p><h1>Choose your roundtable</h1>',
           '<p>All '+str(len(rows))+' bundled roles are enabled by default. Choose who to invite, review the planning limits, then export a policy for the local planner.</p>',
           '<p class="notice">This editor controls planned eligibility, not live agents. No dispatch, model requests, tokens, votes, external data or telemetry. Nothing is saved automatically; export only when ready.</p></header>',
           '<noscript><p class="notice">Local JavaScript is needed for interactive editing and export. The bundled role list is still visible.</p></noscript>',
           '<section><h2>Participation plan</h2><div class="grid" aria-live="polite">',
           '<div class="stat"><strong id="enabled">'+str(len(rows))+'</strong>Enabled</div>',
           '<div class="stat"><strong id="disabled">0</strong>Disabled</div>',
           '<div class="stat"><strong id="planned">'+str(len(rows))+'</strong>Maximum planned initial invitations</div>',
           '<div class="stat"><strong id="calls">'+str(len(rows)*2)+'</strong>Maximum specialist calls across rounds</div></div>',
           '<div class="panel"><div class="budgets">',
           '<label class="field" for="cap">Participant cap (optional)<input id="cap" type="number" min="0" max="'+str(len(rows))+'" step="1" placeholder="All enabled"></label>',
           '<label class="field" for="words">Maximum opinion words<input id="words" type="number" min="25" max="1000" step="1" value="120" required></label>',
           '<label class="field" for="rounds">Maximum challenge rounds<select id="rounds"><option value="0">0</option><option value="1" selected>1</option><option value="2">2</option></select></label></div>',
           '<p class="muted">Planner ceilings only; host availability, relevance and authorization must still be checked. Word guidance is not a token estimate or spending limit. The cap follows bundled catalog order, not relevance ranking.</p></div></section>',
           '<section><h2>Manage roles</h2><div class="panel"><div class="budgets">',
           '<label for="search" class="field">Search names or remits<input type="search" id="search" placeholder="e.g. database, security, Flutter"></label>',
           '<label for="filter" class="field">Show roles<select id="filter"><option value="all">All roles</option><option value="enabled">Enabled</option><option value="disabled">Disabled</option></select></label></div>',
           '<div class="controls"><button type="button" id="select-all">Enable all roles</button><button type="button" id="enable-visible">Enable visible</button><button type="button" id="disable-visible">Disable visible</button><button type="button" id="restore">Restore defaults</button></div>',
           '<p id="visible" class="muted" aria-live="polite">'+str(len(rows))+' roles shown</p></div><ul class="seats" aria-label="Bundled role choices">']
    for name,scope in rows:
        if not re.fullmatch(r"roundtable_[a-z0-9_]+",name):
            raise ValueError("Invalid bundled role")
        role=html.escape(name,quote=True);desc=html.escape(scope,quote=True)
        title=html.escape(name.removeprefix("roundtable_").replace("_"," ").title(),quote=True)
        parts.append('<li class="seat"><label><input type="checkbox" value="'+role+'" checked><span><span class="seat-title">'+title+'</span><code>'+role+'</code><small>'+desc+'</small><small class="state">Enabled</small></span></label></li>')
    parts.extend(['</ul></section><section><h2>Export the policy</h2><div class="panel">',
                  '<p>Export valid local planner JSON. Review it before passing it to the planner. Browser downloads may use your normal download folder; move the policy to a private path if needed.</p>',
                  '<label class="field" for="preview">Policy preview<textarea id="preview" readonly rows="8"></textarea></label>',
                  '<p class="error" id="message" aria-live="polite"></p><div class="controls"><button class="primary" type="button" id="download" disabled>Download policy JSON</button></div>',
                  '<p class="muted">The browser editor never starts a meeting. Actual responses and failed or unavailable attempts are shown only in a separate evidence snapshot.</p></div></section>',
                  '<footer class="muted">Offline roster policy editor · bundled IDs only · no external assets, storage, requests or model calls.</footer>',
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
