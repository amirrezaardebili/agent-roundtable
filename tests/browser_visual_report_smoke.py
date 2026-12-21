#!/usr/bin/env python3
"""Opt-in browser smoke of generated static reports in five languages."""
import base64
import hashlib
import html
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from browser_workspace_smoke import chromium, run_browser, ROOT, SCRIPTS

ASSERT = r"""
const out=document.createElement("pre");out.id="workspace-smoke-result";
const assert=(v,m)=>{if(!v)throw Error(m)};
try{
 const root=document.documentElement;
 assert(root.lang===EXPECTED_LANG && root.dir===EXPECTED_DIR,"locale and direction");
 assert(document.querySelector("h1").textContent===EXPECTED_TITLE,"localized title");
 assert(root.scrollWidth<=innerWidth+1,"responsive report page");
 assert(document.querySelectorAll("nav a").length===8,"section navigation");
 const readiness=document.querySelector("#readiness").parentElement;
 assert(readiness.querySelector(".badge").textContent==="HOLD","substantive hold separate from transport");
 assert(readiness.querySelectorAll(".tile").length===3,"readiness evidence groups");
 assert(readiness.textContent.includes("Performance acceptance criteria remain unknown."),"supplied unknown text");
 assert(readiness.scrollWidth<=readiness.clientWidth+1,"responsive readiness "+readiness.scrollWidth+"/"+readiness.clientWidth+" "+[...readiness.querySelectorAll("*")].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.tagName+":"+e.scrollWidth+"/"+e.clientWidth).join(","));
 const flow=document.querySelector("#flow").parentElement;
 assert(flow.querySelectorAll(".timeline-event").length===4,"actual sequence length");
 const sequence=[...flow.querySelectorAll(".timeline-event strong")].map(x=>x.textContent);
 assert(sequence.join("|")==="Backend reviewer|Security reviewer|Backend reviewer|Chair","supplied order");
 assert(flow.querySelectorAll(".timeline-event.attention").length===1,"explicit unsuccessful record");
 assert(flow.querySelectorAll(".timeline-unrecorded li").length===4,"separate unrecorded roles");
 assert(flow.querySelectorAll(".timeline-event .timeline-index").length===4,"stable record indices");
 assert(flow.querySelector(".timeline-panel summary").getBoundingClientRect().width>0,"accessible disclosure");
 assert(flow.scrollWidth<=flow.clientWidth+1,"responsive timeline");

 assert(document.querySelector("#usage").parentElement.textContent.includes(EXPECTED_UNKNOWN),"unknown usage");
 assert(document.querySelector("pre").textContent.includes("Synthetic example only."),"original verdict literal");
 assert(!document.querySelector("img,iframe"),"no external media");
 out.textContent=JSON.stringify({ok:true,lang:root.lang,dir:root.dir,width:innerWidth});
}catch(e){out.textContent=JSON.stringify({ok:false,error:e.message});}
document.body.append(out);
"""

def main():
    chrome=chromium()
    if not chrome:
        print("SKIP: Chromium not installed")
        return
    cases={"en":("ltr","Session review","unknown"),"fa":("rtl","بازبینی جلسه","نامشخص"),
           "ar":("rtl","مراجعة الجلسة","غير معروف"),"zh-CN":("ltr","会话审查","未知"),"hi":("ltr","सत्र समीक्षा","अज्ञात")}
    with tempfile.TemporaryDirectory(prefix="roundtable-report-browser-") as temp:
        path=Path(temp)
        for lang,(direction,title,unknown) in cases.items():
            report=path/f"report-{lang}.html"
            subprocess.run([sys.executable,"-B",str(SCRIPTS/"render-report.py"),"--input",
                str(ROOT/"examples/visual-report.example.json"),"--output",str(report),"--lang",lang],
                capture_output=True,text=True,check=True,timeout=10)
            page=report.read_text(encoding="utf-8")
            assert "script-src 'none'" in page and "<script>" not in page
            assertion=(ASSERT.replace("EXPECTED_LANG",json.dumps(lang)).replace("EXPECTED_DIR",json.dumps(direction))
                       .replace("EXPECTED_TITLE",json.dumps(title)).replace("EXPECTED_UNKNOWN",json.dumps(unknown)))
            digest=base64.b64encode(hashlib.sha256(assertion.encode()).digest()).decode()
            fixture=path/f"fixture-{lang}.html"
            fixture.write_text(page.replace("script-src 'none'","script-src 'sha256-"+digest+"'")
                        .replace("</body>","<script>"+assertion+"</script></body>"),encoding="utf-8")
            desktop=run_browser(chrome,fixture,path/f"profile-{lang}-1080",1080)
            print(json.dumps(desktop))
            # Chromium can enforce a wider minimum native headless window.
            # A local test-only iframe creates an actual 320 CSS px viewport;
            # the report itself never embeds frames or executes scripts.
            frame=path/f"narrow-{lang}.html"
            frame.write_text("<!doctype html><meta charset=utf-8>"
                "<script>function finish(){const frame=document.querySelector('iframe');"
                "const result=frame.contentDocument.getElementById('workspace-smoke-result');"
                "if(result){document.body.append(result.cloneNode(true));}}</script>"
                "<iframe style='display:block;width:320px;height:900px;border:0' onload='finish()' srcdoc='"+
                html.escape(fixture.read_text(encoding="utf-8"),quote=True)+"'></iframe>",encoding="utf-8")
            narrow=run_browser(chrome,frame,path/f"profile-{lang}-320",640)
            assert narrow["width"]==320,"exact 320 CSS px test viewport required"
            print(json.dumps(narrow))

if __name__=="__main__":
    main()
