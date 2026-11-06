"""Score every model on every block (A, B, C and the untouched hold-out blocks H1..H5).

Models
  paper[b]                  WSC models (Qwen 3.6 BF16, Ollama)
  det-naive[b] / det-discovery[b]   LLM-free references (spec from tools -> compiler)
  simod[b]                  SIMOD one-shot + Prosimos (analysis/simod_baseline.py)
  <condition>[b:run]        new pipeline runs; condition = LLM / context / code generation
Hold-out blocks additionally get det-*/simod built on the block itself ("[self]").

Pair types: in-sample (built on the scored block), cross-block (A/B/C -> other A/B/C),
hold-out (A/B/C -> H*). Output: results/score_all/{scores.csv, summary.csv}.

    M=200 WORKERS=12 python analysis/score_all.py
"""
import glob
import json
import os
import sys
from multiprocessing import Pool

import pandas as pd

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
os.chdir(R)

import evaluate_v2 as ev  # noqa: E402
from analysis._common import RUN as PAPER_RUN  # noqa: E402

M = int(os.environ.get("M", 200))
WORKERS = int(os.environ.get("WORKERS", 12))
OUT = os.environ.get("SCORE_OUT", "results/score_all")
KP = ["completed_cases", "cases_entered", "flow_time_completed_s", "time_in_system_all_s", "failure_rate",
      "overlapping_steps_per_case", "activity_mape", "variant_jsd", "utilization_mae_pp"]
BASE = ["A", "B", "C"]
# Runs that never wrote run_info.json (killed before the fix): condition recorded by hand from the logs.
KNOWN = {
    "eager-nice-cow": ("qwen3.8-int4", "full", "llm", "complete"),
    "foamy-ancient-hornet": ("qwen3.8-int4", "full", "llm", "complete"),
    "significant-hilarious-cuscus": ("qwen3.8-int4", "full", "llm", "stopped"),
    "wandering-flying-bee": ("qwen3.8-int4", "full", "compiler", "stopped"),
    "comical-chocolate-wolverine": ("qwen3.8-int4", "full", "compiler", "stopped"),
}


def block_csv(b: str) -> str:
    if b.startswith("H"):
        return f"data/holdout/block-{b}.csv"
    if b.startswith("G"):
        return f"data/holdout2/block-{b}.csv"
    return f"data/fischertechnik_lab_{b}/block-{b}.csv"


def run_condition(rd: str):
    run = os.path.basename(rd)
    p = f"{rd}/experiment_results/run_info.json"
    if os.path.exists(p):
        info = json.load(open(p))
        mi = info.get("model_info") or {}
        name = mi.get("name") or info.get("model", "?")
        ckpt = str(mi.get("checkpoint") or "")
        quant = "int4" if ("int4" in name.lower() or "awq" in ckpt.lower()) else "bf16"
        llm = f"qwen3.6-{quant}" if "3.6" in name else (f"qwen3.8-{quant}" if "3.8" in name else name)
        ctx = "semantics" if "semantics" in str(info.get("context_file")) else "full"
        arch = "single-agent" if mi.get("architecture") == "single-agent" else mi.get("codegen_mode", "llm")
        return llm, ctx, arch, info.get("status", "?")
    return KNOWN.get(run)


def models_built_on(b: str) -> dict[str, str]:
    m = {}
    if b in PAPER_RUN:
        m["paper"] = f"output/fischertechnik_lab_{b}/{PAPER_RUN[b]}/reports/simulation/simulation.py"
    for a in ("naive", "discovery"):
        m[f"det-{a}"] = (f"results/deterministic/{a}_{b}/simulation.py" if b in BASE
                         else f"results/holdout/models/{a}_{b}.py" if b.startswith("H")
                         else f"results/holdout2/models/{a}_{b}.py")
    for a in ("naive", "discovery"):           # v1 models built on an unseen block itself
        p = m[f"det-{a}"]
        if b not in BASE and not os.path.exists(p):
            from analysis.deterministic_baseline import build_spec
            from src.genai4simpy_agent.compiler import compile_spec
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w").write(compile_spec(build_spec(b, a, block_csv(b)), concurrency_join="end"))
    m["simod"] = f"results/simod/{b}/simulation.py"
    m["simod-opt"] = f"results/simod/{b}-opt/simulation.py"
    if b in BASE:
        for rd in sorted(glob.glob(f"output/fischertechnik_lab_{b}/*")):
            run = os.path.basename(rd)
            if run == PAPER_RUN[b]:
                continue
            cond = run_condition(rd)
            sim = f"{rd}/reports/simulation/simulation.py"
            if cond and os.path.exists(sim):
                llm, ctx, mode, status = cond
                m[f"llm:{llm}|ctx:{ctx}|{mode}|{status}#{run}"] = sim
    return {k: v for k, v in m.items() if os.path.exists(v)}


def _score(job):
    source, target, arm, path = job
    real, T = ev.load_real(block_csv(target))
    gt = ev.kpis(real, T); gt = ev.kpis(real, T, ref=gt)
    try:
        mod = ev.load_module(path, "sa_" + "".join(c if c.isalnum() else "_" for c in f"{source}_{target}_{arm}"))
        ks = [ev.kpis(ev.simulate(mod, 42 + i, T), T, ref=gt) for i in range(M)]
    except Exception as exc:
        return [dict(source=source, target=target, arm=arm, kpi="error", error=f"{type(exc).__name__}: {exc}"[:300])]
    rows = []
    for kp in KP:
        s = ev.summarize([k[kp] for k in ks], None if kp in ev.ERROR_KPIS else gt[kp])
        rows.append(dict(source=source, target=target, arm=arm, kpi=kp, **s))
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    holdout = sorted(os.path.basename(p)[6:-4] for p in glob.glob("data/holdout/block-H*.csv")
                     + glob.glob("data/holdout2/block-G*.csv"))
    only = os.environ.get("ONLY_ARMS")          # e.g. "simod": re-score a subset of arms
    keep = (lambda arm: arm == only or arm.startswith(only + ":")) if only else (lambda arm: True)
    if os.environ.get("ARM_CONTAINS"):          # e.g. "single-agent": score only those runs
        keep = (lambda k, sub: lambda arm: k(arm) and sub in arm)(keep, os.environ["ARM_CONTAINS"])
    jobs = []
    if os.environ.get("TARGETS"):                # e.g. "G" to score only tier-2 blocks
        holdout = [h for h in holdout if h[0] in os.environ["TARGETS"]]
    base_targets = [] if os.environ.get("TARGETS") else BASE
    for src in BASE:
        for arm, path in models_built_on(src).items():
            if not keep(arm):
                continue
            for tgt in base_targets + holdout:
                jobs.append((src, tgt, arm, path))
    for h in holdout:
        for arm, path in models_built_on(h).items():
            if keep(arm):
                jobs.append((h, h, arm, path))
    print(f"{len(jobs)} model x block evaluations, M={M}, workers={WORKERS}", flush=True)
    rows = []
    with Pool(WORKERS) as pool:
        for i, r in enumerate(pool.imap_unordered(_score, jobs), 1):
            rows += r
            if i % 20 == 0:
                print(f"{i}/{len(jobs)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(f"{OUT}/scores.csv", index=False)
    errs = df[df.kpi == "error"]
    if len(errs):
        print(errs[["source", "target", "arm", "error"]].to_string())
    df = df[df.kpi != "error"].copy()
    df["pair"] = [("in-sample" if s == t else "hold-out" if t.startswith("H")
                   else "hold-out-2" if t.startswith("G") else "cross-block")
                  for s, t in zip(df.source, df.target)]
    df.loc[(df.pair == "in-sample") & df.target.str.startswith("G"), "pair"] = "in-sample-G"
    df.loc[(df.pair == "in-sample") & df.target.str.startswith("H"), "pair"] = "in-sample-H"
    df["family"] = df.arm.str.split("#").str[0].str.replace(r"\|[a-z?]+$", "", regex=True).where(
        df.arm.str.contains("#"), df.arm)
    out = []
    for kp in ("flow_time_completed_s", "completed_cases", "time_in_system_all_s"):
        d = df[df.kpi == kp].assign(abs_bias=lambda x: x.bias_pct.abs())
        g = d.groupby(["family", "pair"]).abs_bias.agg(["mean", "median", "count"]).round(1)
        g.columns = [f"{kp}|{c}" for c in g.columns]
        out.append(g)
    for kp in ("activity_mape", "variant_jsd"):
        g = df[df.kpi == kp].groupby(["family", "pair"])["mean"].mean().round(3).rename(f"{kp}|mean")
        out.append(g)
    summ = pd.concat(out, axis=1)
    summ.to_csv(f"{OUT}/summary.csv")
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(summ.to_string())


if __name__ == "__main__":
    main()
