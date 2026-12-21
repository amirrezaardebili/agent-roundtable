#!/usr/bin/env python3
"""Render an explicit Roundtable JSON snapshot to a fresh, private offline HTML file."""
import argparse
from collections import defaultdict
import html
import json
import os
from pathlib import Path
import stat
import sys
import unicodedata

MAX_BYTES = 16 * 1024 * 1024
MAX_ROWS = 1500
MAX_TEXT = 100_000
CSS = """
:root{color-scheme:light dark;--bg:#f4f6fb;--paper:#fff;--text:#17293f;
--muted:#46576e;--edge:#ced7e5;--green:#145b47;--blue:#174e94;--amber:#914c0b}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);
font:16px/1.55 system-ui,-apple-system,sans-serif}
main{max-width:1180px;margin:auto;padding:2rem clamp(1rem,4vw,3rem)}
header{border-bottom:1px solid var(--edge);margin-bottom:1.75rem;padding-bottom:1.2rem}
h1,h2,h3{line-height:1.25;margin:.35rem 0 .75rem;overflow-wrap:anywhere}
h1{font-size:clamp(2rem,4vw,3.2rem);letter-spacing:-.05em}
h2{font-size:1.42rem}h3{font-size:1.05rem}
p{margin:.5rem 0}section{margin:1.7rem 0}
.eyebrow{font-size:.82rem;text-transform:uppercase;letter-spacing:.13em;font-weight:650;color:var(--blue)}
.muted{color:var(--muted);font-size:.93rem}
.grid,.flow{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,12.3rem),1fr));
gap:1rem;margin:1rem 0}
.tile,.step,.card,.notice{border:1px solid var(--edge);border-radius:12px;padding:1rem;background:var(--paper)}
.tile strong{font-size:1.9rem;display:block;letter-spacing:-.04em}
.step span{display:inline-block;font-size:.85rem;font-weight:700;color:var(--blue)}
.badge{font-size:.84rem;font-weight:650;display:inline-block;border:1px solid currentColor;
border-radius:99px;padding:.18rem .62rem;margin:.15rem .25rem .15rem 0;color:var(--muted)}
.good{color:var(--green)}.warn{color:var(--amber)}.blue{color:var(--blue)}
.card{margin:.8rem 0}.card p{overflow-wrap:anywhere}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;background:var(--bg);
border:1px solid var(--edge);border-radius:8px;padding:.85rem;margin:.65rem 0}
table{width:100%;border-collapse:collapse;table-layout:fixed}th,td{text-align:left;vertical-align:top;
border-bottom:1px solid var(--edge);padding:.65rem;overflow-wrap:anywhere}th{font-size:.86rem;color:var(--muted)}
th:first-child{width:30%}th:nth-child(2){width:18%}th:nth-child(3){width:24%}
details summary{cursor:pointer;font-weight:650;overflow-wrap:anywhere}
.meeting-board{border:1px solid var(--edge);border-radius:24px;padding:clamp(.65rem,2.4vw,1.8rem);
background:var(--paper);margin:1rem 0 1.4rem}
.roundtable{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:repeat(3,minmax(5.5rem,auto));
gap:clamp(.4rem,1.6vw,1.2rem);position:relative;max-width:780px;margin:1.2rem auto;isolation:isolate}
.roundtable:before{content:"";position:absolute;inset:12% 9%;border:2px solid var(--edge);
border-radius:50%;background:var(--bg);z-index:-1}
.hub{grid-column:2;grid-row:2;display:flex;flex-direction:column;justify-content:center;text-align:center;border-radius:22px;
border:2px solid var(--blue);background:var(--paper);padding:.65rem;overflow-wrap:anywhere}
.hub .eyebrow{font-size:.68rem}.hub strong{line-height:1.2}
.seat{border:1px solid var(--edge);border-left:4px solid var(--muted);background:var(--paper);
border-radius:10px;padding:.65rem;min-width:0;overflow-wrap:anywhere}
.seat strong{display:block;font-size:.88rem;line-height:1.3}
.seat small{display:block;color:var(--muted);font-size:.73rem;line-height:1.35;margin-top:.24rem}
.seat-received{border-left-color:var(--green)}.seat-received .seat-state{color:var(--green)}
.seat-selected{border-left-color:var(--blue)}.seat-selected .seat-state{color:var(--blue)}
.seat-attention{border-left-color:var(--amber)}.seat-attention .seat-state{color:var(--amber)}
.seat-muted{border-left-color:var(--muted)}
.seat-1{grid-area:1/1}.seat-2{grid-area:1/2}.seat-3{grid-area:1/3}.seat-4{grid-area:2/3}
.seat-5{grid-area:3/3}.seat-6{grid-area:3/2}.seat-7{grid-area:3/1}.seat-8{grid-area:2/1}
.seat-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,9.2rem),1fr));
gap:.55rem;margin:1rem 0;list-style:none;padding:0}
.seat-grid .seat{padding:.52rem}.seat-grid .seat-state{font-size:.74rem;font-weight:700}
.seat-grid .seat strong{font-size:.82rem}.legend{display:flex;flex-wrap:wrap;gap:.45rem;list-style:none;padding:0}
.legend li{margin:0}.legend .badge{margin:0}.seat-state{font-weight:650}
@media(max-width:620px){main{padding:1rem}th,td{font-size:.88rem;padding:.4rem}.roundtable{grid-template-rows:repeat(3,minmax(4.5rem,auto))}.seat{padding:.4rem}.seat strong{font-size:.76rem}.seat small{font-size:.68rem}.hub{padding:.35rem;border-radius:12px}.hub strong{font-size:.82rem}.hub .eyebrow{font-size:.6rem}}
@media(prefers-color-scheme:dark){:root{--bg:#121c2a;--paper:#202d40;--text:#ebf1fa;
--muted:#c0ccdc;--edge:#46566c;--green:#8ce4c5;--blue:#a5c9ff;--amber:#ffd0a1}}
"""


def fail():
    raise ValueError("Malformed or oversized report; expected Roundtable JSON snapshot")


def string(value, limit=MAX_TEXT):
    if not isinstance(value, str) or len(value) > limit:
        fail()
    return value


def esc(value):
    safe = "".join(
        c if c in "\n\t" or (unicodedata.category(c) not in ("Cc", "Cs")
                             and ord(c) not in range(0x202A, 0x202F)
                             and ord(c) not in range(0x2066, 0x206A))
        else "\\u%04x" % ord(c)
        for c in value
    )
    return html.escape(safe, quote=True)


def optional_string(item, key, default=""):
    return string(item.get(key, default))


def num(value):
    return str(value) if type(value) is int and 0 <= value <= 10**18 else "unknown"


def label(value):
    return esc(value.replace("_", " ").replace("-", " ").capitalize())


def badge(value, style=""):
    return '<span class="badge '+style+'">'+value+'</span>'


def load_report(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        fail()
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(path, flags)
    with os.fdopen(fd, "rb") as src:
        info = os.fstat(src.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
            fail()
        raw = src.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            fail()
    try:
        return json.loads(raw)
    except (ValueError, UnicodeError, RecursionError):
        fail()


def has_response(row):
    return row["status"]=="ok" and bool(row.get("text","").strip())


def render(report):
    if not isinstance(report, dict):
        fail()
    records = report.get("records", [])
    roster = report.get("roster", [])
    if not isinstance(records, list) or not isinstance(roster, list) or len(records)>MAX_ROWS or len(roster)>MAX_ROWS:
        fail()
    if "records" not in report and "roster" not in report:
        fail()
    roles = {}
    groups = defaultdict(list)
    for row in roster:
        if not isinstance(row, dict):
            fail()
        role = string(row.get("role"), 300)
        state = string(row.get("state"), 100)
        enabled = row.get("enabled")
        if not role or role in roles or type(enabled) is not bool:
            fail()
        roles[role] = (enabled, state, optional_string(row,"reason"))
    for row in records:
        if not isinstance(row,dict):
            fail()
        role = string(row.get("role"),300)
        string(row.get("stage"),100)
        string(row.get("status"),100)
        for key in ("text","error","provider","model"):
            if key in row:
                string(row[key])
        if not role: fail()
        groups[role].append(row)
        if role not in roles:
            roles[role] = (None,"observed","Not supplied in roster")
    out = []
    emit = out.append
    emit('<!doctype html><html lang="en"><head><meta charset="utf-8">')
    emit('<meta name="viewport" content="width=device-width, initial-scale=1">')
    emit("""<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">""")
    emit('<title>Agent Roundtable · Session review</title><style>'+CSS+'</style></head><body><main>')
    emit('<header><p class="eyebrow">Agent Roundtable / Offline visualization</p><h1>Session review</h1>')
    for key in ("mode","status"):
        val=optional_string(report,key,"unknown")
        emit(badge(esc(key.capitalize()+": "+val),"blue"))
    emit('<p class="muted">Snapshot from supplied evidence, not live monitoring. The renderer makes no model calls. Advisory text is not verified truth, votes or approval.</p>')
    if report.get("note"):
        emit('<p class="notice">'+esc(string(report["note"]))+'</p>')
    emit('</header>')
    reported=sum(v[0] is not None for v in roles.values())
    enabled=sum(v[0] is True for v in roles.values())
    disabled=sum(v[0] is False for v in roles.values())
    received=sum(any(has_response(r) for r in rows) for rows in groups.values())
    without_response=len(roles)-received
    emit('<section aria-labelledby="coverage"><h2 id="coverage">Coverage</h2><div class="grid">')
    for count,title in ((len(roles),"Roles shown"), (enabled if reported else "unknown","Enabled"),
                        (disabled if reported else "unknown","Disabled"), (received,"Roles with received records"),
                        (without_response,"Roles without received records")):
        emit('<div class="tile"><strong>'+str(count)+'</strong>'+title+'</div>')
    emit('</div>')
    if not roster:
        emit('<p class="notice">Roster unavailable. Only observed/configured records are shown; enablement and unattempted roles cannot be inferred.</p>')
    elif reported<len(roles):
        emit('<p class="muted">Enablement totals cover only supplied roster entries.</p>')
    emit('<p class="muted">Attempted / planned calls: '+num(report.get("attempted_calls"))+' / '+num(report.get("planned_calls"))+'. Roles may have more than one attempt. A failed stage or missing record is not a vote.</p></section>')
    stages=[("Selection",len(roster),"Roster entries provided"),("Independent",sum(r["stage"]=="independent" for r in records),"Recorded attempts"),("Critique",sum(r["stage"].startswith("challenge-") for r in records),"Recorded attempts"),("Moderator",sum(r["stage"]=="moderator" for r in records),"Recorded attempts")]
    emit('<section aria-labelledby="flow"><h2 id="flow">Meeting flow</h2><div class="flow">')
    for i,(name,count,desc) in enumerate(stages,1):
        emit('<div class="step"><span>STEP '+str(i)+'</span><h3>'+name+'</h3><p>'+str(count)+' · '+desc+'</p></div>')
    emit('</div></section>')
    # A compact eight-seat overview keeps the visual table readable; the complete
    # seat grid underneath never drops roles. Actual evidence and enablement are separate.
    moderator_roles=list(dict.fromkeys(r["role"] for r in records if r["stage"]=="moderator"))
    moderator_rows=[r for r in records if r["stage"]=="moderator"]
    participants=[role for role in roles if role not in moderator_roles or any(
        r["stage"]!="moderator" for r in groups.get(role, []))]
    def seat_data(role):
        active,state,_=roles[role]
        rows=groups.get(role,[])
        good=sum(has_response(r) for r in rows)
        bad=len(rows)-good
        if good: style="received"; outcome="Response recorded" + ("; unsuccessful stage" if bad else "")
        elif bad: style="attention"; outcome="Unsuccessful attempt"
        elif state in ("budget_deferred","unavailable","failed"): style="attention"; outcome="No response record"
        elif active is True and state in ("selected","eligible","active"): style="selected"; outcome="No response record"
        else: style="muted"; outcome="No response record"
        activation="Enabled" if active is True else "Disabled" if active is False else "Enablement unknown"
        return style, activation, state, outcome
    def seat(role,position=None):
        style,activation,state,outcome=seat_data(role)
        tag="div" if position else "li"
        position_class=" seat-"+str(position) if position else ""
        return ('<'+tag+' class="seat seat-'+style+position_class+'"><strong dir="auto">'+esc(role)+
                '</strong><small>'+esc(activation)+' · '+label(state)+'</small><small class="seat-state">'+
                esc(outcome)+'</small></'+tag+'>')
    # Prioritize actual records and explicitly selected seats in the table overview.
    ordered=sorted(participants,key=lambda role:(
        not any(has_response(r) for r in groups.get(role,[])),
        roles[role][1] not in ("selected","active","eligible"),role.casefold()))
    emit('<section aria-labelledby="meeting"><h2 id="meeting">Roundtable room</h2><div class="meeting-board">')
    emit('<p class="muted">Moderator hub and representative seats. Showing '+str(min(8,len(ordered)))+' of '+
         str(len(ordered))+' participant roles around the hub; the complete seat map follows.</p>')
    emit('<div class="roundtable" aria-label="Roundtable overview">')
    emit('<div class="hub"><p class="eyebrow">Moderator hub</p><strong dir="auto">'+
         (esc(" / ".join(moderator_roles)) if moderator_roles else "No moderator recorded")+'</strong><p class="muted">'+
         ("Moderator response recorded" if any(has_response(r) for r in moderator_rows) else "No moderator response record")+
         '</p></div>')
    for i,role in enumerate(ordered[:8],1):
        emit(seat(role,i))
    emit('</div><h3>All participant seats</h3>')
    emit('<ul class="legend" aria-label="Seat status legend"><li>'+badge("Response recorded","good")+
         '</li><li>'+badge("Enabled and selected/eligible","blue")+
         '</li><li>'+badge("Unsuccessful, unavailable or deferred","warn")+
         '</li><li>'+badge("Other or not selected")+'</li></ul>')
    emit('<p class="muted">Colors are supplemental. Every seat includes explicit enablement, selection state and observed outcome.</p>')
    if ordered:
        emit('<ul class="seat-grid">')
        for role in ordered: emit(seat(role))
        emit('</ul>')
    else:
        emit('<p>No participant role supplied.</p>')
    emit('</div></section><section aria-labelledby="roster"><h2 id="roster">Role roster and evidence</h2><table><thead><tr><th>Role</th><th>Enablement</th><th>Selection state</th><th>Observed outcome</th></tr></thead><tbody>')
    for role,(active,state,reason) in roles.items():
        rows=groups.get(role,[])
        ok=sum(has_response(r) for r in rows)
        activation="Enabled" if active is True else "Disabled" if active is False else "Enablement unknown"
        observation=(str(ok)+' received · '+str(len(rows)-ok)+' unsuccessful') if rows else 'No response record'
        emit('<tr><td>'+esc(role)+'</td><td>'+badge(activation,"blue" if active is True else "")+'</td><td>'+badge(label(state))
             +('<p class="muted">'+esc(reason)+'</p>' if reason else "")+'</td><td>'+badge(observation,"good" if ok else "warn")+'</td></tr>')
    emit('</tbody></table></section>')
    usage=report.get("token_usage")
    if isinstance(usage,dict) and isinstance(usage.get("overall"),dict):
        emit('<section><h2>Token usage</h2><div class="grid">')
        agg=usage["overall"]
        for key in ("input_tokens","output_tokens","total_tokens"):
            metric=agg.get(key,{})
            if not isinstance(metric,dict): metric={}
            full=num(metric.get("all_attempted_total"))
            known=num(metric.get("known_subtotal"))
            emit('<div class="tile"><strong>'+full+'</strong>'+label(key)+
                 ('<p class="muted">Known subtotal: '+known+' ('+num(metric.get("known_calls"))+' calls)</p>' if full=="unknown" else "")+'</div>')
        emit('</div><p class="muted">Provider counts may be partial, use different tokenizers, and are not cost estimates.</p></section>')
    emit('<section><h2>Separate opinions and rounds</h2>')
    for role,rows in groups.items():
        emit('<article class="card"><h3>'+esc(role)+'</h3>')
        if not rows:
            emit('<p class="muted">No response record.</p>')
        for row in rows:
            received=has_response(row)
            result_label=("Received" if received else "No answer text provided" if row["status"]=="ok" else label(row["status"]))
            emit('<details open><summary>'+esc(row["stage"])+' · '+badge(result_label,"good" if received else "warn")+'</summary>')
            meta=" / ".join(row[k] for k in ("provider","model") if row.get(k))
            if meta: emit('<p class="muted">'+esc(meta)+'</p>')
            u=row.get("usage")
            if isinstance(u,dict):
                emit('<p class="muted">Input '+num(u.get("input_tokens"))+' · output '+num(u.get("output_tokens"))+' · total '+num(u.get("total_tokens"))+'</p>')
            if row.get("truncated") is True: emit('<p>Response size limit reached; text truncated.</p>')
            body=row.get("text") if received else row.get("error")
            emit('<pre dir="auto">'+esc(body or ("No answer text provided" if row["status"]=="ok" else "No response record"))+'</pre></details>')
        emit('</article>')
    if not records: emit('<p>No recorded opinions.</p>')
    emit('</section><section><h2>Moderator conclusion</h2>')
    verdict=report.get("verdict")
    if verdict is not None: emit('<pre dir="auto">'+esc(string(verdict))+'</pre>')
    else: emit('<p class="notice">No separate verdict supplied. Refer to observed moderator records above; no consensus is inferred.</p>')
    emit('</section><footer class="muted">Private report · generated solely from the supplied JSON data · no external assets, scripts or services.</footer></main></body></html>')
    return "\n".join(out)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",required=True,type=Path,help="Explicit existing JSON report")
    parser.add_argument("--output",required=True,type=Path,help="Explicit new private HTML file, never overwritten")
    args=parser.parse_args(argv)
    try:
        result=render(load_report(args.input))
        fd=os.open(args.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_NOFOLLOW",0),0o600)
        with os.fdopen(fd,"w",encoding="utf-8") as file:
            file.write(result)
    except (ValueError, OSError, UnicodeError, RecursionError):
        print("Cannot render report; check JSON shape, size and output is a new writable private file.",file=sys.stderr)
        return 2
    print("Offline HTML snapshot created; no model calls made.")
    return 0


if __name__=="__main__":
    sys.exit(main())
