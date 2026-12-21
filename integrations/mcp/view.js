"use strict";
const $ = id => document.getElementById(id);
let ready = false, data = null, boundInboundOrigin = null, parentOrigin = "*";
function send(message) { if (parent !== window) parent.postMessage({jsonrpc:"2.0", ...message}, parentOrigin); }
function node(tag, value, cls) { const el = document.createElement(tag); if (cls) el.className = cls; el.textContent = value; return el; }
function label(value) { return String(value).replaceAll("_"," "); }
function metricList(target, object) {
  target.replaceChildren();
  for (const [key, value] of Object.entries(object)) {
    const box = node("div", "", "metric");
    box.append(node("small", label(key)), node("strong", String(value ?? "unknown")));
    target.append(box);
  }
}
function roster() {
  if (!data) return;
  const query = $("filter").value.toLowerCase();
  $("roster").replaceChildren();
  for (const row of data.roster) {
    if (!String(row.role + " " + row.state + " " + (row.recorded_status || "")).toLowerCase().includes(query)) continue;
    const box = node("div", "", "seat");
    box.append(node("span", row.role), node("span", label(row.state) + " · " + (row.recorded_status ? label(row.recorded_status) : "no recorded initial response")));
    $("roster").append(box);
  }
  if (!$("roster").childElementCount) $("roster").append(node("p", "No matching roles."));
}
function render(result) {
  const value = result?.structuredContent;
  if (result?.isError || !value || value.schema !== "roundtable.snapshot.v1" ||
      !["plan_only","host_reported","synthetic"].includes(value.source) ||
      !Array.isArray(value.roster) || value.roster.length > 1000 ||
      !Array.isArray(value.records) || value.records.length > 3001 ||
      !value.coverage || !value.usage || !value.budget || !value.selection_counts) {
    data = null; $("details").hidden = true;
    $("notice").textContent = "No validated snapshot received. Use the text response.";
    return;
  }
  data = value;
  $("notice").textContent = value.source === "plan_only" ? "Planning only. No execution or model calls." :
    value.source === "synthetic" ? "Synthetic example. No real meeting evidence." :
    "Host-supplied snapshot, not independently verified. Not live telemetry.";
  $("details").hidden = false;
  metricList($("counts"), value.coverage);
  metricList($("budget"), value.budget);
  metricList($("selection"), value.selection_counts);
  roster();
  $("records").replaceChildren();
  if (!value.records.length) $("records").append(node("p", "No recorded opinions."));
  for (const item of value.records) {
    const box = node("article", "");
    box.append(node("strong", item.role + " · " + item.stage + " · " + item.status), node("p", item.text || "No text supplied."));
    if (item.usage && Object.keys(item.usage).length) box.append(node("p", "Supplied counters: " + Object.entries(item.usage).map(([k,v]) => label(k) + ": " + v).join("; ")));
    $("records").append(box);
  }
  $("usage").replaceChildren();
  for (const [name, counters] of Object.entries(value.usage)) {
    const box = node("div", "", "metric");
    box.append(node("small", label(name)), node("strong", "Known: " + String(counters.known_subtotal ?? "unknown")),
      node("p", "Across " + counters.known_records + " records; all-recorded total: " + String(counters.all_recorded_total ?? "unknown")));
    $("usage").append(box);
  }
  send({method:"ui/notifications/size-changed",params:{width:document.documentElement.scrollWidth,height:document.documentElement.scrollHeight}});
}
$("filter").addEventListener("input", roster);
window.addEventListener("message", ev => {
  if (ev.source !== parent || parent === window || (ready && ev.origin !== boundInboundOrigin)) return;
  const msg = ev.data;
  if (!msg || msg.jsonrpc !== "2.0") return;
  if (!ready && msg.id === 1 && msg.result?.protocolVersion === "2026-01-26") {
    boundInboundOrigin = ev.origin;
    parentOrigin = ev.origin && ev.origin !== "null" ? ev.origin : "*";
    ready = true; send({method:"ui/notifications/initialized"});
  } else if (ready && msg.method === "ui/notifications/tool-result") {
    try { render(msg.params); } catch (_) {
      data = null; $("details").hidden = true;
      $("notice").textContent = "Invalid supplied result. Use the text response.";
    }
  } else if (ready && msg.method === "ping" && (typeof msg.id === "number" || typeof msg.id === "string")) {
    send({id:msg.id,result:{}});
  } else if (ready && msg.method === "ui/resource-teardown" && (typeof msg.id === "number" || typeof msg.id === "string")) {
    data = null; $("details").hidden = true; send({id:msg.id,result:{}});
  }
});
send({id:1,method:"ui/initialize",params:{protocolVersion:"2026-01-26",appInfo:{name:"Agent Roundtable snapshot",version:"0.1.0"},appCapabilities:{availableDisplayModes:["inline"]}}});
