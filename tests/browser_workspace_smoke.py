#!/usr/bin/env python3
"""Opt-in browser smoke test of generated local HTML; no network/model access.

The test adds a hash-pinned assertion script only to a temporary fixture.
It exercises real DOM events; it does not claim screen-reader or cross-platform
coverage. Chromium/Chrome is an optional test binary, not a runtime dependency.
"""
import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "plugins/agent-roundtable/skills/roundtable/scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / (name + ".py"))
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def chromium():
    explicit = os.environ.get("ROUND_TABLE_CHROME")
    if explicit:
        return explicit
    # Hosted Ubuntu installs a packaged Google Chrome alongside a raw
    # Chromium snapshot. Prefer the package with its OS sandbox integration.
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    mac = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    return str(mac) if mac.is_file() else None


def wrap_test(page, assertion):
    digest = base64.b64encode(hashlib.sha256(assertion.encode()).digest()).decode()
    assert "connect-src 'none'" in page
    # Append an additional script digest to the fixture CSP only.
    page, count = re.subn(r"(script-src 'sha256-[^']+')", r"\1 'sha256-" + digest + "'", page, count=1)
    assert count == 1
    return page.replace("</body>", "<script>" + assertion + "</script></body>", 1)


def run_browser(chrome, fixture, profile, width=640):
    cmd = [chrome, "--headless", "--disable-background-networking",
           "--disable-sync", "--no-first-run", "--no-default-browser-check",
           "--user-data-dir=" + str(profile), "--window-size=" + str(width) + ",900",
           "--virtual-time-budget=4000", "--dump-dom", fixture.as_uri()]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=45, check=False)
    if proc.returncode:
        # Keep diagnostics scoped to the synthetic process; do not publish
        # arbitrary browser stderr or disable any sandbox/permission controls.
        stderr = proc.stderr.lower()
        reason = ("sandbox initialization failed" if any(marker in stderr for marker in
                   ("no usable sandbox", "failed to move to new namespace", "namespace sandbox", "sandbox_linux"))
                  else "browser process failed")
        raise AssertionError(f"{Path(chrome).name}: {reason} (exit {proc.returncode})")
    match = re.search(r'<pre id="workspace-smoke-result">([^<]+)</pre>', proc.stdout)
    if not match:
        raise AssertionError("Browser fixture did not return test result")
    import html
    data = json.loads(html.unescape(match.group(1)))
    if not data.get("ok"):
        raise AssertionError(data)
    return data


ASSERTIONS = r"""
(async function () {
    const assert = (value, message) => { if (!value) throw new Error(message); };
    const id = (value) => document.getElementById(value);
    const input = (name,value) => {
        id(name).value = value;
        id(name).dispatchEvent(new Event("input",{bubbles:true}));
    };
    const pick = (name,value) => {
        id(name).value = value;
        id(name).dispatchEvent(new Event("change",{bubbles:true}));
    };
    const policy = () => JSON.parse(id("preview").value);
    const out = document.createElement("pre");
    out.id = "workspace-smoke-result";
    try {
        const checks = [...document.querySelectorAll(".seat input[type=checkbox]")];
        assert(checks.length === 250, "catalog count");
        assert(checks.every(c=>c.checked), "default all selected");
        assert(document.getElementById("enabled").textContent.trim()==="250","default count");
        input("search","database");
        const visible=checks.filter(c=>!c.closest(".seat").hidden);
        assert(visible.length>0 && visible.length<250,"search result narrower");
        id("disable-visible").click();
        assert(visible.every(c=>!c.checked),"bulk filtered disable");
        assert(policy().disable.length===visible.length,"policy reflects actual disabled roles");
        id("restore").click();
        assert(checks.every(c=>c.checked),"restore defaults");
        input("cap","3");
        assert(policy().max_participants===3,"planner cap");
        assert(id("planned").textContent.trim()==="3","preview count");
        input("words","12");
        assert(id("download").disabled,"reject unsupported word budget");
        input("words","120");
        assert(!id("download").disabled,"restore valid export");
        // Test-only synthetic acceptance of an explicitly triggered confirmation.
        // The production page retains its normal confirm dialogs.
        window.confirm = () => true;
        pick("preset","product");
        id("apply-preset").click();
        const selected=checks.filter(c=>c.checked);
        assert(selected.length>0 && selected.length<250,"explicit small team preset");
        assert(selected.some(c=>c.value==="roundtable_product_designer"),"product role in preset");
        assert(policy().disable.length===250-selected.length,"preset export parity");
        for (const [preset,count,role] of [
            ["startup",16,"roundtable_business_plan_writer"],
            ["accounting",7,"roundtable_bookkeeping_close_reviewer"],
            ["legal",7,"roundtable_corporate_governance_readiness"]
        ]) {
            pick("preset",preset);
            id("apply-preset").click();
            const chosen=checks.filter(c=>c.checked);
            assert(chosen.length===count && chosen.some(c=>c.value===role),"startup preset "+preset);
            assert(policy().disable.length===250-count,"startup export "+preset);
        }
        id("restore").click();
        const payload={mode:"all",disable:[checks[0].value],max_participants:6,max_opinion_words:90,challenge_rounds:0};
        const upload = (data) => {
            const dt = new DataTransfer();
            dt.items.add(new File([data],"policy.json",{type:"application/json"}));
            id("policy-file").files=dt.files;
            id("policy-file").dispatchEvent(new Event("change",{bubbles:true}));
            id("import-policy").click();
        };
        const waitFor = async (f) => {
            for(let i=0;i<50;i++){if(f())return true;await new Promise(r=>setTimeout(r,25));}
            return false;
        };
        upload(JSON.stringify(payload));
        assert(await waitFor(()=>policy().max_participants===6),"policy file imports via actual DOM");
        assert(!checks[0].checked && policy().disable.length===1,"imported role and cap preserved");
        const before = JSON.stringify(policy());
        upload('{"mode":"manual","only":[]}');
        assert(await waitFor(()=>/unsupported|refus|invalid/i.test(id("action-message").textContent)),"unsupported import generates error");
        assert(JSON.stringify(policy())===before,"invalid import preserves policy");
        assert((id("prompt").value || id("prompt").textContent).includes("$roundtable"),"native handoff prompt");
        id("copy-prompt").focus();
        assert(document.activeElement===id("copy-prompt"),"copy prompt keyboard-focusable");
        id("restore").click();
        const group=document.querySelector("[data-team]");
        assert(group && !group.open,"compact groups initially collapsed");
        group.open=true;
        group.querySelector('[data-team-action="disable"]').click();
        assert([...group.querySelectorAll(".seat input")].every(c=>!c.checked),"team disabled");
        group.querySelector('[data-team-action="enable"]').click();
        assert([...group.querySelectorAll(".seat input")].every(c=>c.checked),"team restored");
        input("search","database"); id("clear-filters").click();
        assert(id("search").value==="" && id("filter").value==="all","clear filters");
        for(const [lang,dir,digit] of [["en","ltr","2"],["fa","rtl","۲"],["ar","rtl","٢"],["zh-CN","ltr","２"],["hi","ltr","२"]]){
            pick("language",lang);
            assert(document.documentElement.lang===lang && document.documentElement.dir===dir,"locale and direction "+lang);
            assert(id("plan-heading").textContent===t("choose"),"localized static label "+lang);
            input("cap",digit);
            assert(policy().max_participants===2,"normalized localized number "+lang);
            input("cap",digit+"x");
            assert(id("download").disabled && id("copy-prompt").disabled && id("preview").value==="","invalid cap never expands "+lang);
            input("cap",digit);
            assert(id("summary-enabled").textContent===t("enabled_count",{enabled:250,total:250}),"localized dynamic state "+lang);
            input("decision-topic","Synthetic test");
            input("policy-path","/private/fixture.json");
            assert(id("prompt").value.includes("Synthetic test")&&id("prompt").value.includes("/private/fixture.json"),"local handoff preview "+lang);
            assert(document.documentElement.scrollWidth<=window.innerWidth+1,"localized layout overflow "+lang);
        }
        pick("language","en");
        // Cross-boundary regression: a cap edit, status filter and locale
        // switch must not reset selected roles or change canonical exports.
        id("restore").click();
        input("cap","6");
        assert(id("enabled").textContent.trim()==="250" && id("planned").textContent.trim()==="6" && id("calls").textContent.trim()==="12","cap preserves enabled roster");
        const qa=checks.find(c=>c.value==="roundtable_qa_lead");
        assert(qa,"canonical QA role");
        input("search",qa.value);
        assert(checks.filter(c=>!c.closest(".seat").hidden).length===1,"exact role search");
        id("disable-visible").click();
        input("search","");
        pick("filter","disabled");
        assert(!qa.checked && checks.filter(c=>!c.closest(".seat").hidden).length===1,"disabled-only filter");
        const canonical=JSON.stringify(policy());
        assert(policy().disable.length===1 && policy().disable[0]===qa.value && policy().max_participants===6 && policy().challenge_rounds===1,"canonical selection");
        pick("language","fa");
        input("cap","۶");
        assert(JSON.stringify(policy())===canonical && !qa.checked && !qa.closest(".seat").hidden,"locale and digits preserve canonical selection");
        const persianCap = n => String(n).replace(/[0-9]/g, digit => "۰۱۲۳۴۵۶۷۸۹"[Number(digit)]);
        input("cap",persianCap(checks.length));
        assert(policy().max_participants===checks.length && !id("download").disabled,"localized catalog-sized cap is valid");
        input("cap",persianCap(checks.length+1));
        assert(id("download").disabled && id("download-in-preview").disabled && id("copy-prompt").disabled && id("preview").value==="","invalid localized cap refuses export");
        input("cap","۰");
        assert(policy().max_participants===0 && policy().disable[0]===qa.value && id("planned").textContent.trim()==="0" && id("calls").textContent.trim()==="0","zero cap preserves disabled role");
        id("restore").click();
        assert(checks.every(c=>c.checked) && policy().disable.length===0 && !("max_participants" in policy()) && id("planned").textContent.trim()==="250" && id("calls").textContent.trim()==="500","restore complete defaults");
        pick("language","en");
        // Pure JS exhaustive edge cases also run in the unit suite.
        // No API calls, links, persistent policy storage, or external assets are used.
        const resources=performance.getEntriesByType("resource").filter(x=>/^https?:/.test(x.name));
        assert(resources.length===0,"unexpected external resource");
        const viewport=window.innerWidth;
        assert(document.documentElement.scrollWidth<=viewport+1,"horizontal page overflow");
        out.textContent=JSON.stringify({ok:true,viewport,roleCount:checks.length,externalResources:resources.length});
    } catch (error) {
        out.textContent=JSON.stringify({ok:false,error:String(error),viewport:window.innerWidth});
    }
    document.body.append(out);
    if(window.parent!==window) window.parent.postMessage({kind:"workspace-smoke",value:out.textContent},"*");
})();
""".strip()


def mobile_wrapper(fixture):
    # Chromium's command-line top-level window clamps at 500px on some hosts.
    # A real 320-CSS-pixel iframe supplies a deterministic narrow viewport.
    listener = """window.addEventListener('message',e=>{
      if(e.source!==document.getElementById('narrow').contentWindow ||
         !e.data || e.data.kind!=='workspace-smoke')return;
      const out=document.createElement('pre');out.id='workspace-smoke-result';
      out.textContent=e.data.value;document.body.append(out);
    });"""
    digest = base64.b64encode(hashlib.sha256(listener.encode()).digest()).decode()
    return ('<!doctype html><html><head><meta charset="utf-8">'
            "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; frame-src file:; style-src 'unsafe-inline'; script-src 'sha256-" + digest + "'\">"
            '<style>iframe{width:320px;height:760px;border:0}</style></head><body>'
            '<iframe id="narrow" src="' + fixture.as_uri() + '" title="320px fixture"></iframe>'
            '<script>' + listener + '</script></body></html>')


def main():
    chrome = chromium()
    if not chrome:
        raise SystemExit("No local Chromium binary. Browser smoke not run.")
    module = load("roster-ui")
    page = wrap_test(module.render(), ASSERTIONS)
    with tempfile.TemporaryDirectory(prefix="roundtable-browser-smoke-") as path:
        root = Path(path)
        source = root / "workspace.html"
        source.write_text(page, encoding="utf-8")
        desktop = run_browser(chrome, source, root / "profile-desktop", 1360)
        print(json.dumps({"requestedWidth":1360, **desktop}))
        mobile = root / "mobile.html"
        mobile.write_text(mobile_wrapper(source), encoding="utf-8")
        narrow = run_browser(chrome, mobile, root / "profile-mobile", 640)
        assert narrow["viewport"] == 320, narrow
        print(json.dumps({"requestedWidth":320, **narrow}))
    print("PASS: real headless browser DOM exercised; no external resources observed.")


if __name__ == "__main__":
    main()
