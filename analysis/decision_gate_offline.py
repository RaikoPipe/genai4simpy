"""Offline test of the out-of-sample decision gate (src/genai4simpy_agent/decision_gate.py).

For every frozen pipeline run (Qwen3.6 BF16, compiler mode, results/final_v1) the gate compares
the run's modelling decisions with the evidence defaults on temporal splits of the run's own
training block (no other block is used). Reverted decisions are applied to the run's spec; the
gated spec is compiled (compiler v1, join="end", as frozen) and scored on all blocks next to the
ungated spec. Output: results/decision_gate/{gate.jsonl, scores.csv, summary}.

    M=100 WORKERS=15 python analysis/decision_gate_offline.py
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
from analysis.section_ablation import RUNS, TARGETS  # noqa: E402
from src.genai4simpy_agent import decision_gate as G  # noqa: E402
from src.genai4simpy_agent.compiler import compile_spec  # noqa: E402

WORKERS = int(os.environ.get("WORKERS", 15))
OUT = os.environ.get("SCORE_OUT", "results/decision_gate")
MARGIN = float(os.environ.get("GATE_MARGIN", 2.0))


def apply_reverts(spec: dict, det: dict, gated: dict, reverted: list[str]) -> dict:
    """LLM spec with the reverted decisions set to the evidence version (the deterministic
    discovery spec of the block = drafting with the default decisions)."""
    return G.revert_decisions(spec, det, gated, reverted)


def _gate(job):
    src, run, ctx = job
    spec = json.load(open(f"output/fischertechnik_lab_{src}/{run}/reports/simulation_spec.json"))
    df = pd.read_csv(f"data/fischertechnik_lab_{src}/block-{src}.csv")
    try:
        r = G.gate(df, SCHEMA, spec, margin=MARGIN, m=30)
    except Exception as exc:
        return dict(source=src, run=run, ctx=ctx, error=f"{type(exc).__name__}: {exc}"[:300])
    return dict(source=src, run=run, ctx=ctx, **{k: r[k] for k in ("deviations", "kept", "reverted", "gated")},
                losses={k: v["loss"] for k, v in r["validation"].items()})


def main():
    os.makedirs(f"{OUT}/models", exist_ok=True)
    s = pd.read_csv(RUNS, usecols=["source", "arm"]).drop_duplicates()
    s = s[s.arm.str.contains("qwen3.6-bf16") & s.arm.str.contains("compiler")]
    jobs = [(src, arm.split("#")[1], "semantics" if "semantics" in arm else "full") for src, arm in s.itertuples(index=False)]
    with Pool(WORKERS) as pool:
        gates = pool.map(_gate, jobs)
    with open(f"{OUT}/gate.jsonl", "w") as f:
        for g in gates:
            f.write(json.dumps(g) + "\n")
    evals = []
    for g in gates:
        if "error" in g:
            print("gate error", g["run"], g["error"])
            continue
        spec = json.load(open(f"output/fischertechnik_lab_{g['source']}/{g['run']}/reports/simulation_spec.json"))
        det = json.load(open(f"results/deterministic/discovery_{g['source']}/simulation_spec.json"))
        for label, sp in (("ungated", spec), ("gated", apply_reverts(spec, det, g["gated"], g["reverted"]))):
            p = f"{OUT}/models/{g['source']}_{g['run']}_{label}.py"
            open(p, "w").write(compile_spec(sp, concurrency_join="end"))
            evals += [(g["source"], t, f"{g['ctx']}|{label}#{g['run']}", p) for t in TARGETS]
    print(f"{len(evals)} evaluations", flush=True)
    rows = []
    with Pool(WORKERS) as pool:
        for r in pool.imap_unordered(_score, evals, chunksize=4):
            rows += r
    pd.DataFrame(rows).to_csv(f"{OUT}/scores.csv", index=False)
    summarize()


def summarize():
    gates = [json.loads(x) for x in open(f"{OUT}/gate.jsonl")]
    g = pd.DataFrame([x for x in gates if "error" not in x])
    print("\nreverted decisions per context:")
    print(g.explode("reverted").groupby("ctx").reverted.value_counts().to_string())
    print(g.explode("kept").groupby("ctx").kept.value_counts().to_string())
    d = pd.read_csv(f"{OUT}/scores.csv")
    d = d[d.kpi.isin(["flow_time_completed_s", "completed_cases", "overlapping_steps_per_case"])].copy()
    d["ctx"] = d.arm.str.split("|").str[0]
    d["arm2"] = d.arm.str.split("|").str[1].str.split("#").str[0]
    d["pair"] = ["in-sample" if a == b else "hold-out" if b[0] in "HG" else "cross-block" for a, b in zip(d.source, d.target)]
    d["abs_bias"] = d.bias_pct.abs()
    with pd.option_context("display.width", 200):
        print(d.pivot_table(index=["kpi", "ctx", "arm2"], columns="pair", values="abs_bias", aggfunc="mean").round(1))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "summary":
        summarize()
    else:
        main()
