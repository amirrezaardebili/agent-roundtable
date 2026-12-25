#!/usr/bin/env python3
"""Opt-in local Chromium smoke of real HTML/CSP/bridge, synthetic host only."""
import json
from pathlib import Path
import tempfile
import subprocess
import shutil
import time

from browser_workspace_smoke import chromium, wrap_test
from test_mcp_companion import invoke, init, req, call, URI, REPORT

CHILD_ASSERT = """
window.addEventListener("message", ev => {
 if(!ev.isTrusted || ev.source!==parent || ev.data?.method!=="ui/notifications/tool-result") return;
 const assert=(v,m)=>{if(!v)throw Error(m)};
 let result={ok:false};
 try {
   const notice=document.getElementById("notice");
   assert(notice.textContent.includes("Synthetic"),"source label");
   const roster=document.getElementById("roster");
   assert(roster.querySelectorAll(".seat").length===250,"canonical roster");
   assert(document.querySelectorAll("#records article").length===2,"recorded opinions");
   assert(document.querySelector("#records img")===null,"no injected image");
   assert(document.getElementById("records").textContent.includes("<img src=x onerror=alert(1)>"),"literal supplied text");
   assert(document.getElementById("usage").textContent.includes("unknown"),"unknown token counter");
   const filter=document.getElementById("filter");
   filter.value="roundtable_backend";filter.dispatchEvent(new Event("input"));
   assert(roster.querySelectorAll(".seat").length>0 && roster.querySelectorAll(".seat").length<250,"filter");
   assert(document.documentElement.scrollWidth<=innerWidth+1,"responsive width");
   assert(innerWidth===1080 || innerWidth===320,"actual iframe width");
   const picker=document.getElementById("language");
   assert(picker && picker.options.length===5,"language selector");
   for(const [lang,dir,title] of [["fa","rtl","شواهد جلسه"],["ar","rtl","أدلة الاجتماع"],["zh-CN","ltr","会议证据"],["hi","ltr","बैठक साक्ष्य"],["en","ltr","Meeting evidence"]]){
     picker.value=lang;picker.dispatchEvent(new Event("change"));
     assert(document.documentElement.lang===lang && document.documentElement.dir===dir,"direction "+lang);
     assert(document.querySelector("h1").textContent===title,"localized heading "+lang);
     assert(document.getElementById("records").textContent.includes("<img src=x onerror=alert(1)>"),"literal evidence "+lang);
     assert(document.documentElement.scrollWidth<=innerWidth+1,"localized responsive width "+lang);
   }
   const before=notice.textContent;
   const invalid={jsonrpc:"2.0",method:"ui/notifications/tool-result",params:{}};
   window.dispatchEvent(new MessageEvent("message",{source:window,origin:ev.origin,data:invalid}));
   assert(notice.textContent===before,"wrong source rejected");
   window.dispatchEvent(new MessageEvent("message",{source:parent,origin:"https://different.invalid",data:invalid}));
   assert(notice.textContent===before,"wrong origin rejected even after opaque init");
   result={ok:true,roster:250,records:2,synthetic:true,unknown:true,host:"synthetic iframe",width:innerWidth};
 } catch(e){result={ok:false,error:e.message};}
 parent.postMessage({testResult:result},"*");
});
"""

# Use a fresh headless process and temporary profile. Real-wall-clock polling
# is needed because Chromium virtual-time dump-dom can stop before cross-frame
# postMessage delivery. DevTools binds to loopback and is closed with the process.
POLL = r"""
const addr = process.argv[1];
(async()=>{
 const stop=Date.now()+10000;
 let ws;
 try{
   let pages=await (await fetch(addr+"/json/list")).json();
   const target=pages.find(p=>p.type==="page"&&p.url.startsWith("file:"));
   if(!target)throw Error("fixture page missing");
   ws=new WebSocket(target.webSocketDebuggerUrl);
   await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject;});
   let seq=0;
   while(Date.now()<stop){
     const id=++seq;
     const val=await new Promise((resolve,reject)=>{
       const timer=setTimeout(()=>reject(Error("CDP timeout")),2000);
       ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id===id){clearTimeout(timer);resolve(m.result?.result?.value);}};
       ws.send(JSON.stringify({id,method:"Runtime.evaluate",params:{expression:"document.getElementById('workspace-smoke-result')?.textContent || ''",returnByValue:true}}));
     });
     if(val){console.log(val);return;}
     await new Promise(r=>setTimeout(r,100));
   }
   throw Error("browser fixture did not return a result");
 }finally{ws?.close();}
})().catch(e=>{console.error(e.message);process.exitCode=1;});
"""

def run_browser(chrome, fixture, profile, width):
    cmd=[chrome,"--headless","--disable-background-networking","--disable-sync",
         "--no-first-run","--no-default-browser-check","--remote-debugging-address=127.0.0.1",
         "--remote-debugging-port=0","--user-data-dir="+str(profile),
         "--window-size="+str(width)+",900",fixture.as_uri()]
    proc=subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        portfile=profile/"DevToolsActivePort"
        until=time.monotonic()+10
        while not portfile.is_file():
            if time.monotonic()>until or proc.poll() is not None:
                raise AssertionError("isolated Chromium failed to start")
            time.sleep(.1)
        port=int(portfile.read_text().splitlines()[0])
        if not 0<port<65536:
            raise AssertionError("unexpected DevTools port")
        time.sleep(.3)
        result=subprocess.run(["node","-e",POLL,"http://127.0.0.1:"+str(port)],capture_output=True,text=True,timeout=15,check=True)
        payload=json.loads(result.stdout)
        if not payload.get("ok"):
            raise AssertionError(payload)
        return payload
    finally:
        proc.terminate()
        try: proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill(); proc.wait(timeout=5)

def main():
    chrome = chromium()
    if not chrome or not shutil.which("node"):
        print("SKIP: local Chrome/Chromium or Node not found")
        return
    report = {**REPORT, "source": "synthetic"}
    responses = invoke(init() + [req(2, "resources/read", {"uri": URI}), call(3, {"mode": "report", **report})])
    page = responses[1]["result"]["contents"][0]["text"]
    result = responses[2]["result"]
    child = wrap_test(page, CHILD_ASSERT)
    # Synthetic host protocol fixture; no real chat client or provider involved.
    host_script = """
const frame=document.getElementById("view");
window.addEventListener("message",ev=>{
 if(ev.source!==frame.contentWindow)return;
 const m=ev.data;
 if(m?.method==="ui/initialize"){
   frame.contentWindow.postMessage({jsonrpc:"2.0",id:m.id,result:{protocolVersion:"2026-01-26",hostInfo:{name:"synthetic-host",version:"1"},hostCapabilities:{},hostContext:{}}},"*");
 }else if(m?.method==="ui/notifications/initialized"){
   frame.contentWindow.postMessage({jsonrpc:"2.0",method:"ui/notifications/tool-result",params:PAYLOAD},"*");
 }else if(m?.testResult){
   const out=document.createElement("pre");out.id="workspace-smoke-result";out.textContent=JSON.stringify(m.testResult);document.body.append(out);
 }
});
""".replace("PAYLOAD", json.dumps(result).replace("<", "\\u003c"))
    child_js = json.dumps(child).replace("<", "\\u003c")

    with tempfile.TemporaryDirectory(prefix="roundtable-mcp-browser-") as temp:
        path = Path(temp)
        fixture = path / "host.html"
        for width in (1080, 320):
            host = ('<!doctype html><meta charset="utf-8"><iframe id="view" sandbox="allow-scripts" style="border:0;width:'+str(width)+'px;height:720px"></iframe>'
                    '<script>' + host_script + "\nframe.srcdoc=" + child_js + ';</script>')
            fixture.write_text(host, encoding="utf-8")
            print(json.dumps(run_browser(chrome, fixture, path / ("profile-" + str(width)), max(width+80,600))))

if __name__ == "__main__":
    main()
