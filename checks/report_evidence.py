#!/usr/bin/env python3
"""Offline consistency checker for a supplied Roundtable report; not provenance verification."""
import json
import re
import sys

MAX_BYTES=16*1024*1024
MAX_ROWS=1500
MAX_NUMBER=10**18
METRICS=("input_tokens","output_tokens","total_tokens")
STATES={"selected","eligible","received","failed","disabled","not_applicable","budget_deferred","unavailable","not_attempted","planned"}
ROW_FIELDS={"role","stage","status","text","error","provider","model","usage","truncated","evidence","evidence_status","blind_seat"}
TOP_FIELDS={"status","mode","roster","records","planned_calls","attempted_calls","distinct_successful_panel_models","verdict","note","token_usage","decision_readiness","policy","stop_reason","reported_token_ceiling_state"}

class Hold(ValueError):pass

def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError
        result[k]=v
    return result

def reject(_):raise ValueError

def fields(obj,allowed):
    if type(obj) is not dict or set(obj)-allowed:raise ValueError

def number(value):
    if value is None:return None
    if type(value) is not int or not 0<=value<=MAX_NUMBER:raise ValueError
    return value

def string(value,limit=100_000):
    if not isinstance(value,str) or len(value)>limit:raise ValueError
    return value

def checked_usage(obj):
    fields(obj,{"status","input_tokens","output_tokens","total_tokens","total_source","reported_total_tokens","derived_total_tokens","conflicting_total","details"})
    for key in METRICS+("reported_total_tokens","derived_total_tokens"):number(obj.get(key))
    if "status" in obj and obj["status"] not in ("unknown","partial","complete"):raise ValueError
    if "total_source" in obj and obj["total_source"] not in (None,"provider","derived"):raise ValueError
    if "conflicting_total" in obj and type(obj["conflicting_total"]) is not bool:raise ValueError
    if "details" in obj:
        if type(obj["details"]) is not dict or len(obj["details"])>32:raise ValueError
        for k,v in obj["details"].items():string(k,100);number(v)
    inp,out,total=(obj.get(k) for k in METRICS)
    if total is not None and (any(v is not None and v>total for v in (inp,out)) or inp is not None and out is not None and inp+out!=total):raise Hold
    known=sum(obj.get(k) is not None for k in METRICS)
    expected="complete" if known==3 else "partial" if known or obj.get("details") or obj.get("reported_total_tokens") is not None else "unknown"
    if "status" in obj and obj["status"]!=expected:raise Hold
    derived=obj.get("derived_total_tokens")
    if derived is not None and (inp is None or out is None or derived!=inp+out):raise Hold
    source=obj.get("total_source")
    if "total_source" in obj and source is None and total is not None:raise Hold
    if source=="provider" and (total is None or obj.get("reported_total_tokens")!=total):raise Hold
    if source=="derived" and (total is None or obj.get("derived_total_tokens")!=total):raise Hold
    if obj.get("conflicting_total") and total is not None:raise Hold
    return known==3

def aggregate(obj,rows):
    fields(obj,{"attempted_calls","calls_with_complete_usage","calls_with_partial_usage","status","totals_by_source",*METRICS})
    unknown=False
    if "attempted_calls" in obj and number(obj["attempted_calls"])!=len(rows):raise Hold
    for key in ("calls_with_complete_usage","calls_with_partial_usage"):
        if key in obj:
            count=number(obj[key])
            if count is None or count>len(rows):raise Hold
            observed=sum(r.get("usage",{}).get("status")==("complete" if key=="calls_with_complete_usage" else "partial") for r in rows)
            if all("status" in r.get("usage",{}) for r in rows) and count!=observed:raise Hold
    if "status" in obj:
        if obj["status"] not in ("unknown","partial","complete","not_attempted"):raise ValueError
        complete_rows=sum(all(r.get("usage",{}).get(k) is not None for k in METRICS) for r in rows)
        partial_rows=sum(any(r.get("usage",{}).get(k) is not None for k in METRICS) or bool(r.get("usage",{}).get("details")) or r.get("usage",{}).get("reported_total_tokens") is not None for r in rows)-complete_rows
        expected="not_attempted" if not rows else "complete" if complete_rows==len(rows) else "partial" if complete_rows+partial_rows else "unknown"
        if obj["status"]!=expected:raise Hold
    a=obj.get("calls_with_complete_usage");b=obj.get("calls_with_partial_usage")
    if a is not None and b is not None and a+b>len(rows):raise Hold
    if "totals_by_source" in obj:
        fields(obj["totals_by_source"],{"provider","derived"})
        for source,item in obj["totals_by_source"].items():
            fields(item,{"known_calls","known_subtotal"})
            values=[r["usage"]["total_tokens"] for r in rows if r.get("usage",{}).get("total_source")==source and r["usage"].get("total_tokens") is not None]
            if number(item.get("known_calls"))!=len(values) or number(item.get("known_subtotal"))!=(sum(values) if values else None):raise Hold
    for metric in METRICS:
        if metric not in obj:unknown=True;continue
        item=obj[metric];fields(item,{"known_calls","known_subtotal","all_attempted_total"})
        calls=number(item.get("known_calls"));subtotal=number(item.get("known_subtotal"));total=number(item.get("all_attempted_total"))
        values=[r["usage"][metric] for r in rows if r.get("usage",{}).get(metric) is not None]
        observed=len(values)
        if calls is None:unknown=True
        elif calls>len(rows) or calls<observed or (calls==0 and subtotal is not None):raise Hold
        elif calls>observed:unknown=True
        elif subtotal!=(sum(values) if values else None):raise Hold
        if total is not None:
            if calls!=len(rows) or subtotal!=total or not rows:raise Hold
            if observed<len(rows):unknown=True
        else:unknown=True
        if calls and subtotal is None:unknown=True
    return unknown

EVIDENCE_REQUIRED={"facts","inferences","assumptions","unknowns","acceptance_tests"}
EVIDENCE_OPTIONAL={"counterpoints","open_objections","recommendation"}
GAP_REASONS={"structured_evidence_missing_or_invalid","missing_recommendation","missing_counterpoint",
             "objection_status_not_supplied","missing_acceptance_test","missing_claim_or_inference"}

def evidence_string(value):
    if not string(value,700).strip():raise ValueError

def checked_evidence(row,structured):
    status=row.get("evidence_status")
    if "evidence_status" not in row:
        if "evidence" in row:raise ValueError
        if structured and row["status"]=="ok":raise Hold
        return
    if not structured or row["status"]!="ok" or status not in ("absent","invalid","parsed_unverified"):raise ValueError
    if status!="parsed_unverified":
        if "evidence" in row:raise Hold
        if status=="absent" and row.get("text","").lstrip().startswith("{"):raise Hold
        return
    value=row.get("evidence")
    fields(value,EVIDENCE_REQUIRED|EVIDENCE_OPTIONAL)
    if not EVIDENCE_REQUIRED<=set(value) or row.get("truncated") or len(row.get("text",""))>12000:raise Hold
    for key,items in value.items():
        if key=="recommendation":evidence_string(items);continue
        if type(items) is not list or len(items)>12:raise ValueError
        for item in items:
            if key=="facts":
                fields(item,{"claim","source"});evidence_string(item.get("claim"));evidence_string(item.get("source"))
            else:evidence_string(item)
    # Compare supplied parsed data to actual stored raw answer; no truth assessment.
    try:raw=json.loads(row.get("text",""),object_pairs_hook=unique,parse_constant=reject)
    except (ValueError,TypeError,RecursionError):raise Hold
    if raw!=value:raise Hold

def checked_decision(report,records,complete):
    policy=report.get("policy")
    structured=False;blind=False;ceiling=None
    if "policy" in report:
        fields(policy,{"blind_peer_review","structured_evidence","max_reported_tokens"})
        for key in ("blind_peer_review","structured_evidence"):
            if type(policy.get(key)) is not bool:raise ValueError
        structured=policy["structured_evidence"];blind=policy["blind_peer_review"]
        ceiling=number(policy.get("max_reported_tokens"))
        if ceiling==0:raise ValueError
    seats={};owners={}
    for row in records:
        checked_evidence(row,structured)
        seat=row.get("blind_seat")
        if blind and row["stage"]!="moderator":
            if not isinstance(seat,str) or not re.fullmatch(r"seat-[0-9a-f]{32}",seat):raise ValueError
            role=row["role"]
            if seats.setdefault(role,seat)!=seat or owners.setdefault(seat,role)!=role:raise Hold
        elif "blind_seat" in row:raise ValueError
    reason=report.get("stop_reason")
    if reason not in (None,"reported_token_ceiling_reached","reported_token_usage_unknown"):raise ValueError
    if ceiling is None:
        if reason is not None or "reported_token_ceiling_state" in report:raise Hold
    else:
        totals=[]
        for row in records:
            u=row.get("usage",{})
            totals.append(None if u.get("conflicting_total") or u.get("total_source") not in ("provider","derived")
                          else u.get("total_tokens"))
        expected="unknown" if None in totals else "reached" if sum(totals)>=ceiling else "below"
        state=report.get("reported_token_ceiling_state")
        if state not in ("below","reached","unknown"):raise ValueError
        if state!=expected:raise Hold
        if reason is not None and (complete or len(records)>=report.get("planned_calls",0) or
                reason!={"reached":"reported_token_ceiling_reached","unknown":"reported_token_usage_unknown"}.get(state)):raise Hold
    if "decision_readiness" not in report:return
    readiness=report["decision_readiness"]
    fields(readiness,{"status","gaps","open_objections","unknowns"})
    if readiness.get("status") not in ("HOLD","UNKNOWN","REVIEW_REQUIRED"):raise ValueError
    for key in ("gaps","open_objections","unknowns"):
        items=readiness.get(key)
        if type(items) is not list or len(items)>MAX_ROWS*12:raise ValueError
        for item in items:
            if key=="gaps" and item=={"reason":"incomplete_delivery"}:continue
            fields(item,{"role","stage","reason" if key=="gaps" else "text"})
            string(item.get("role"),300);string(item.get("stage"),100)
            if key=="gaps":
                if item.get("reason") not in GAP_REASONS:raise ValueError
            else:evidence_string(item.get("text"))
    # Reconstruct only the deterministic structural ledger from actual unique records.
    gaps=[] if complete else [{"reason":"incomplete_delivery"}]
    objections=[];unknowns=[]
    if structured:
        for row in records:
            identity={k:row[k] for k in ("role","stage")}
            if row.get("evidence_status")!="parsed_unverified":
                gaps.append({**identity,"reason":"structured_evidence_missing_or_invalid"});continue
            e=row["evidence"]
            for condition,code in ((not e.get("recommendation"),"missing_recommendation"),
                                   (not e.get("counterpoints"),"missing_counterpoint"),
                                   ("open_objections" not in e,"objection_status_not_supplied"),
                                   (not e["acceptance_tests"],"missing_acceptance_test"),
                                   (not (e["facts"] or e["inferences"]),"missing_claim_or_inference")):
                if condition:gaps.append({**identity,"reason":code})
            objections.extend({**identity,"text":t} for t in e.get("open_objections",[]))
            unknowns.extend({**identity,"text":t} for t in e["unknowns"])
    expected={"status":"HOLD" if gaps or objections or unknowns else "REVIEW_REQUIRED" if structured else "UNKNOWN",
              "gaps":gaps,"open_objections":objections,"unknowns":unknowns}
    if readiness!=expected:raise Hold

def validate_report(report):
    fields(report,TOP_FIELDS)
    if "status" in report and report["status"] not in ("complete","incomplete","planned"):raise ValueError
    complete=report.get("status")=="complete"
    unknown=not complete
    for key in ("mode","verdict","note"):
        if key in report and report[key] is not None:string(report[key])
    roster=report.get("roster",[]);records=report.get("records",[])
    if type(roster) is not list or type(records) is not list or len(roster)>MAX_ROWS or len(records)>MAX_ROWS:raise ValueError
    if not roster:unknown=True
    roles={}
    for item in roster:
        fields(item,{"role","state","enabled","reason"})
        name=string(item.get("role"),300)
        if not name or item.get("state") not in STATES or type(item.get("enabled")) is not bool:raise ValueError
        if name in roles:raise Hold
        if "reason" in item:string(item["reason"])
        if (item["state"]=="disabled") != (not item["enabled"]):raise Hold
        roles[name]=item
    seen=set();successful=set();independent=set();moderators=[];usage_known=True
    for row in records:
        fields(row,ROW_FIELDS)
        name=string(row.get("role"),300);stage=string(row.get("stage"),100)
        if not name or stage not in ("independent","moderator","challenge-1","challenge-2"):raise ValueError
        if row.get("status") not in ("ok","failed","unavailable"):raise ValueError
        for key in ("text","error","provider","model"):
            if key in row:string(row[key])
        if "truncated" in row and type(row["truncated"]) is not bool:raise ValueError
        if (name,stage) in seen:raise Hold
        seen.add((name,stage))
        if name in roles and (not roles[name]["enabled"] or roles[name]["state"] in ("not_applicable","budget_deferred","not_attempted")):raise Hold
        if name not in roles and stage!="moderator":unknown=True
        if row["status"]=="ok" and row.get("text","").strip():
            if stage in ("independent","moderator"):
                successful.add(name)
                if stage=="independent":independent.add(name)
                else:moderators.append(row)
                if complete and name in roles and roles[name]["state"]!="received":raise Hold
            if stage.startswith("challenge-") and (name,"independent") not in seen:raise Hold
        else:
            if complete:raise Hold
            unknown=True
        if row.get("truncated"):
            if complete:raise Hold
            unknown=True
        if "usage" in row:usage_known=checked_usage(row["usage"]) and usage_known
        else:usage_known=False
    if complete:
        if not independent or not report.get("verdict","") or not report["verdict"].strip():raise Hold
        if any(item["enabled"] and name not in successful for name,item in roles.items()):raise Hold
    attempted=number(report.get("attempted_calls"));planned=number(report.get("planned_calls"))
    if attempted is None or planned is None:unknown=True
    if attempted is not None and attempted!=len(records):raise Hold
    if planned is not None and planned<len(records):raise Hold
    if planned is not None and attempted is not None and planned!=attempted:unknown=True
    if "distinct_successful_panel_models" in report:
        count=number(report["distinct_successful_panel_models"])
        if count!=len({(r["provider"],r["model"]) for r in records if r["status"]=="ok" and r["stage"]=="independent" and r.get("provider") and r.get("model")}):raise Hold
        if complete and (attempted!=planned or count<2 or len(moderators)!=1 or moderators[0].get("text")!=report["verdict"]):raise Hold
    checked_decision(report,records,complete)
    usage=report.get("token_usage")
    if usage is None:unknown=True
    else:
        fields(usage,{"overall","by_model","by_role","by_provider","note"})
        if "note" in usage:string(usage["note"])
        if "distinct_successful_panel_models" in report:
            if not {"overall","by_role","by_provider","by_model"}<=set(usage):unknown=True
            if any(not {"status","total_source","reported_total_tokens","derived_total_tokens","conflicting_total","details"}<=set(r.get("usage",{})) for r in records):unknown=True
        if "overall" in usage:unknown=aggregate(usage["overall"],records) or unknown
        else:unknown=True
        for group,key in (("by_role","role"),("by_provider","provider"),("by_model","model")):
            if group not in usage:continue
            mapping=usage[group]
            if type(mapping) is not dict or len(mapping)>MAX_ROWS:raise ValueError
            if group=="by_model":
                for provider,models in mapping.items():
                    if type(models) is not dict or len(models)>MAX_ROWS:raise ValueError
                    for model,item in models.items():
                        rows=[r for r in records if r.get("provider")==provider and r.get("model")==model]
                        if rows:unknown=aggregate(item,rows) or unknown
                        else:aggregate(item,rows)
                if any(r.get("provider") not in mapping or r.get("model") not in mapping[r.get("provider")] for r in records):unknown=True
            else:
                for name,item in mapping.items():
                    rows=[r for r in records if r.get(key)==name]
                    if rows:unknown=aggregate(item,rows) or unknown
                    else:aggregate(item,rows)
                if any(r.get(key) not in mapping for r in records):unknown=True
    return "UNKNOWN" if unknown or not usage_known or not records else "PASS"

def main():
    try:
        raw=sys.stdin.buffer.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:raise ValueError
        status=validate_report(json.loads(raw,object_pairs_hook=unique,parse_constant=reject,parse_float=reject))
    except Hold:status="HOLD"
    except (ValueError,TypeError,UnicodeError,RecursionError,KeyError):status="UNKNOWN"
    messages={"PASS":"PASS: internally consistent supplied evidence; not verification or approval.","HOLD":"HOLD: contradictory supplied evidence; not verification or approval.","UNKNOWN":"UNKNOWN: incomplete or invalid supplied evidence; not verification or approval."}
    print(messages[status])
    return {"PASS":0,"HOLD":10,"UNKNOWN":2}[status]

if __name__=="__main__":raise SystemExit(main())
