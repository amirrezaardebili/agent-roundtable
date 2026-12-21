#!/usr/bin/env python3
"""Opt-in browser smoke of generated static reports in five languages."""
import base64
import hashlib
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
 assert(document.querySelectorAll("nav a").length===7,"section navigation");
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
            # Browser may enforce a 500px minimum native window; print measured width.
            for width in (1080,320):
                print(json.dumps(run_browser(chrome,fixture,path/f"profile-{lang}-{width}",width)))

if __name__=="__main__":
    main()
