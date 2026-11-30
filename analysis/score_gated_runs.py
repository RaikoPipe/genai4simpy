"""Score the step-5 replication (Qwen3.6 BF16, compiler mode, in-run decision gate) on all blocks.

Runs = results/runs.jsonl records started at/after STARTED_AFTER. For every run two models are
scored: "gated" (the delivered simulation.py) and "ungated" (reports/simulation/simulation_ungated.py
when the gate reverted something, else the same model). Runs that hit RUN_TIMEOUT never reached the
in-run gate; for them the gate is applied offline to their last spec (as in
analysis/decision_gate_offline.py). Output: results/gated_v2/{gate_offline.jsonl, scores.csv}
and a summary next to frozen v1 (results/final_v1/scores.csv) and the det-discovery baseline.

    M=100 WORKERS=15 python analysis/score_gated_runs.py        # or: ... summary
"""
import json
import os
import sys
from multiprocessing import Pool

import pandas as pd

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
os.chdir(R)

from analysis.deterministic_baseline import SCHEMA  # noqa: E402
from analysis.score_all import _score  # noqa: E402
from analysis.section_ablation import TARGETS  # noqa: E402
from src.genai4simpy_agent import decision_gate as G  # noqa: E402
from src.genai4simpy_agent.compiler import compile_spec  # noqa: E402

WORKERS = int(os.environ.get("WORKERS", 15))
OUT = os.environ.get("SCORE_OUT", "results/gated_v2")
STARTED_AFTER = os.environ.get("STARTED_AFTER", "2026-11-06T09")
JOIN = os.environ.get("JOIN", "end")          # as CODEGEN_CONCURRENCY_JOIN in the runs
MARGINS = tuple(float(x) for x in os.environ.get("MARGINS", "0 1").split())   # current gate: 2
KPIS = ["flow_time_completed_s", "completed_cases", "overlapping_steps_per_case"]


def runs():
    recs = [json.loads(x) for x in open("results/runs.jsonl") if x.strip()]
    excl = set(os.environ.get("EXCLUDE", "").split())       # runs replaced by re-runs
    return [r for r in recs if str(r.get("started_at")) >= STARTED_AFTER and r["run_name"] not in excl]


def _offline(r):
    src = r["dataset"][-1]
    ung = f"{r['run_dir']}/reports/simulation_spec_ungated.json"      # pre-gate spec of a gated run
    spec = json.load(open(ung if os.path.exists(ung) else f"{r['run_dir']}/reports/simulation_spec.json"))
    try:
        g = G.gate(pd.read_csv(r["data_path"]), SCHEMA, spec, m=30)
    except Exception as exc:
        return dict(run=r["run_name"], error=f"{type(exc).__name__}: {exc}"[:300])
    det = json.load(open(f"results/deterministic/discovery_{src}/simulation_spec.json"))
    os.makedirs(f"{OUT}/models", exist_ok=True)
    paths = {}
    for label, sp in (("ungated", spec), ("gated", G.revert_decisions(spec, det, g["gated"], g["reverted"]))):
        p = f"{OUT}/models/{src}_{r['run_name']}_{label}.py"
        try:
            open(p, "w").write(compile_spec(sp, concurrency_join=JOIN))
            paths[label] = p
        except Exception as exc:
            return dict(run=r["run_name"], error=f"compile {label}: {type(exc).__name__}: {exc}"[:300])
    return dict(run=r["run_name"], reverted=g["reverted"], kept=g["kept"], deviations=g["deviations"],
                paths=paths, losses={k: v["loss"] for k, v in g["validation"].items()},
                gated_decisions=g["gated"], default=g["default"])


def _reverted(info: dict, margin: float) -> set:
    """Decisions the gate reverts at ``margin`` (same rule as decision_gate.gate)."""
    ls = info.get("losses") or {}
    base = ls.get("spec")
    return {k for k in info.get("deviations") or []
            if base is None or (ls.get(f"revert:{k}") is not None and ls[f"revert:{k}"] <= base + margin)}


def _partial(r: dict, paths: dict, info: dict, rev: set, m: float) -> str:
    """Model with only ``rev`` reverted (built from the ungated spec, evidence default spec)."""
    from src.data_extraction_tools.eventlog import build_instances
    rep = f"{r['run_dir']}/reports"
    ung = f"{rep}/simulation_spec_ungated.json"
    spec = json.load(open(ung if os.path.exists(ung) else f"{rep}/simulation_spec.json"))
    inst, meta = build_instances(pd.read_csv(r["data_path"]), SCHEMA)
    default_spec = G.spec_from_decisions(inst, float(meta["T"]), meta["t0"], info["default"])
    llm = G.decisions_from_spec(spec)
    gated = {**llm, **{k: info["default"][k] for k in rev}}
    p = f"{OUT}/models/{r['dataset'][-1]}_{r['run_name']}_m{m:g}.py"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(compile_spec(G.revert_decisions(spec, default_spec, gated, sorted(rev)), concurrency_join=JOIN))
    return p


def main():
    os.makedirs(OUT, exist_ok=True)
    rs = runs()
    print(f"{len(rs)} runs", flush=True)
    regate = os.environ.get("REGATE") == "1"          # gate every run offline with the current gate
    todo = [r for r in rs if regate or r["status"] != "success"]
    with Pool(min(WORKERS, max(1, len(todo)))) as pool:
        off = dict(zip([r["run_name"] for r in todo], pool.map(_offline, todo)))
    with open(f"{OUT}/gate_offline.jsonl", "w") as f:
        for v in off.values():
            f.write(json.dumps(v) + "\n")
    jobs, aliases = [], {}
    for r in rs:
        src, ctx = r["dataset"][-1], "semantics" if "semantics" in str(r["context_file"]) else "full"
        sim = f"{r['run_dir']}/reports/simulation"
        if r["status"] == "success" and not regate:
            ung = f"{sim}/simulation_ungated.py"
            paths = {"gated": f"{sim}/simulation.py", "ungated": ung if os.path.exists(ung) else f"{sim}/simulation.py"}
        else:
            o = off[r["run_name"]]
            if "error" in o:
                print("skip", r["run_name"], o["error"])
                continue
            paths = o["paths"]
        info = (json.load(open(f"{r['run_dir']}/experiment_results/decision_gate.json"))
                if r["status"] == "success" and not regate else off[r["run_name"]])
        cur = set(info.get("reverted") or [])
        for m in MARGINS:                          # gate decisions at other tie margins
            rev = _reverted(info, m)
            if rev == cur:
                aliases.setdefault(r["run_name"], {})[f"m{m:g}"] = "gated"
            elif not rev:
                aliases.setdefault(r["run_name"], {})[f"m{m:g}"] = "ungated"
            else:
                paths[f"m{m:g}"] = _partial(r, paths, info, rev, m)
        for label, p in paths.items():
            jobs += [(src, t, f"{ctx}|{label}|{r['status']}#{r['run_name']}", p) for t in TARGETS]
    json.dump(aliases, open(f"{OUT}/margin_aliases.json", "w"), indent=1)
    print(f"{len(jobs)} evaluations", flush=True)
    rows = []
    with Pool(WORKERS) as pool:
        for r in pool.imap_unordered(_score, jobs, chunksize=4):
            rows += r
    pd.DataFrame(rows).to_csv(f"{OUT}/scores.csv", index=False)
    summarize()


def _pair(s, t):
    return "in-sample" if s == t else "hold-out" if t[0] in "HG" else "cross-block"


def summarize():
    d = pd.read_csv(f"{OUT}/scores.csv")
    err = d[d.kpi == "error"]
    d = d[d.kpi.isin(KPIS)].copy()
    d["run"] = d.arm.str.split("#").str[1]
    d["lab"] = d.arm.str.split("|").str[1]
    al = json.load(open(f"{OUT}/margin_aliases.json")) if os.path.exists(f"{OUT}/margin_aliases.json") else {}
    extra = [d[(d.run == run) & (d.lab == src)].assign(lab=lab) for run, m in al.items() for lab, src in m.items()]
    d = pd.concat([d, *extra], ignore_index=True)
    d["ctx"], d["arm2"] = d.arm.str.split("|").str[0], "v2-" + d.lab.replace({"gated": "gated-m2"})
    f = pd.read_csv("results/final_v1/scores.csv")
    f = f[f.kpi.isin(KPIS) & f.target.isin(TARGETS)].copy()
    v1 = f[f.arm.str.contains("qwen3.6-bf16") & f.arm.str.contains("compiler")].copy()
    v1["ctx"] = v1.arm.str.extract(r"ctx:(\w+)")[0]
    v1["arm2"] = "v1-frozen"
    det = f[f.arm == "det-discovery"].copy()
    det = det[det.source.isin(["A", "B", "C"])]
    det["ctx"], det["arm2"] = "-", "det-discovery"
    a = pd.concat([d, v1, det], ignore_index=True)
    a["pair"] = [_pair(s, t) for s, t in zip(a.source, a.target)]
    a["abs_bias"] = a.bias_pct.abs()
    with pd.option_context("display.width", 200):
        print(a.pivot_table(index=["kpi", "ctx", "arm2"], columns="pair", values="abs_bias", aggfunc="mean").round(1))
        print("\nruns per arm:", a.groupby(["ctx", "arm2"]).arm.nunique().to_dict())
        print(f"\nscoring errors: {len(err)} rows, {err.arm.nunique()} models")
        if len(err):
            print(err.groupby("arm").error.first().str[:120].to_string())


if __name__ == "__main__":
    summarize() if len(sys.argv) > 1 and sys.argv[1] == "summary" else main()
