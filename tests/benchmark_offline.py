#!/usr/bin/env python3
"""Compare a trusted baseline checkout to this checkout; synthetic, local, no API."""
import argparse
import importlib.util
import json
from pathlib import Path
import statistics
import subprocess
import time
import tracemalloc

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path("plugins/agent-roundtable/skills/roundtable/scripts")


def load(root, filename, prefix):
    spec = importlib.util.spec_from_file_location(prefix, root / SCRIPTS / (filename + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fixture(names):
    return {
        "status": "incomplete", "mode": "debate",
        "roster": [{"role": x, "enabled": True, "state": "selected"} for x in names],
        "records": [
            {"role": role, "stage": stage, "status": "ok",
             "text": ("Synthetic review only. Cache freshness remains unresolved. " +
                      "شواهد برای تصمیم کافی نیست. <sample> &\n") * 12}
            for role in names for stage in ("independent", "challenge-1")
        ],
        "verdict": "Do not roll out until the synthetic freshness test passes.",
    }


def compare_pair(before, after, n=11):
    fns = [before, after]
    results = [fn() for fn in fns]
    measurements = [[], []]
    for sample in range(n):
        for i in (sample % 2, 1 - sample % 2):
            start = time.perf_counter()
            fns[i]()
            measurements[i].append(1000 * (time.perf_counter() - start))
    for i, fn in enumerate(fns):
        tracemalloc.start()
        try:
            fn()
            _, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        assert isinstance(results[i], str)
        measurements[i] = {
            "median_ms": round(statistics.median(measurements[i]), 3),
            "python_peak_bytes": peak,
            "html_bytes": len(results[i].encode("utf-8")),
        }
    return {"samples_per_side": n, "byte_identical": results[0] == results[1],
            "baseline": measurements[0], "candidate": measurements[1]}


def workspace_js(module, rows):
    p = subprocess.run(["node", str(ROOT / "tests/roster_render_work.js"), "--timing"],
                       input=json.dumps({"script": module.JS, "rows": rows}), text=True,
                       capture_output=True, check=True)
    return json.loads(p.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True,
                        help="Trusted, unmodified local v0.12.1 checkout")
    args = parser.parse_args()
    baseline = args.baseline.resolve()
    old_ui, new_ui = [load(root, "roster-ui", prefix) for root,prefix in
                      ((baseline,"baseline_ui"),(ROOT,"candidate_ui"))]
    old_report, new_report = [load(root, "render-report", prefix) for root,prefix in
                              ((baseline,"baseline_report"),(ROOT,"candidate_report"))]
    rows = old_ui.catalog()
    assert rows == new_ui.catalog()
    project = fixture([name for name,_ in rows])
    example = json.loads((ROOT / "examples/visual-report.example.json").read_text(encoding="utf-8"))
    corpus = [example, project, {"roster": project["roster"], "records": []}]
    languages = ("en", "fa", "ar", "zh-CN", "hi")
    for lang in languages:
        for sample in corpus:
            assert old_report.render(sample,lang) == new_report.render(sample,lang), lang
    report = {
        "fixture_roles": len(rows),
        "fixture_attempts": len(project["records"]),
        "byte_identical_report_combinations": len(languages)*len(corpus),
        "workspace_python_generation": compare_pair(old_ui.render,new_ui.render),
        "report_python_generation": compare_pair(lambda: old_report.render(project,"fa"),
                                                lambda: new_report.render(project,"fa")),
        "workspace_js_simulated_events_not_browser_paint": {
            "baseline":workspace_js(old_ui, rows),
            "candidate":workspace_js(new_ui, rows),
        },
        "external_model_calls": 0,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
