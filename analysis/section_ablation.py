"""Section-swap ablation: which LLM spec decisions help or hurt?

For every frozen pipeline run (Qwen3.6 BF16, compiler mode, results/final_v1) the run's
simulation_spec.json is recompiled (compiler v1, join="end") with one section replaced by the
deterministic discovery spec of the same block (results/deterministic/discovery_<b>/), and scored
on all blocks (in-sample, cross-block, hold-out H*, G*). A swap that lowers |bias| means the LLM's
version of that section hurt; one that raises it means the LLM's version helped.

Swaps (LLM spec <- deterministic): arrivals, initial_state, control_policies, durations,
failures, variant_mix, early_exit, concurrency (clear the LLM's intra-case concurrency flags), routing (resources + variants + eligible resources, keeping the
LLM's durations/failures), all (= deterministic spec), none (= control).

    M=100 WORKERS=15 python analysis/section_ablation.py
    SWAPS="none concurrency" JOIN=next SCORE_OUT=results/section_ablation_next python analysis/section_ablation.py
"""
import copy
import json
import os
import sys
from multiprocessing import Pool

import pandas as pd

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
os.chdir(R)

from analysis.score_all import KP, _score, block_csv  # noqa: E402
from src.genai4simpy_agent.compiler import compile_spec  # noqa: E402

M = int(os.environ.get("M", 100))
WORKERS = int(os.environ.get("WORKERS", 15))
OUT = os.environ.get("SCORE_OUT", "results/section_ablation")
RUNS = os.environ.get("RUNS_FROM", "results/final_v1/scores.csv")
TARGETS = ["A", "B", "C", "H1", "H2", "H3", "H4", "H5", "G1"]
SWAPS = os.environ.get("SWAPS", "none arrivals initial_state control_policies durations failures "
                       "variant_mix early_exit routing all").split()
JOIN = os.environ.get("JOIN", "end")      # compiler concurrency join (v1 "end", v2 "next")


def _by_name(items):
    return {x["name"]: x for x in items or []}


def swap(llm: dict, det: dict, which: str) -> dict:
    if "+" in which:                      # combined swaps, e.g. "early_exit+concurrency"
        for w in which.split("+"):
            llm = swap(llm, det, w)
        return llm
    s = copy.deepcopy(llm)
    if which == "none":
        return s
    if which == "all":
        return copy.deepcopy(det)
    if which in ("arrivals", "initial_state", "control_policies"):
        if which in det:
            s[which] = copy.deepcopy(det[which])
        else:
            s.pop(which, None)
        return s
    dact, dvar = _by_name(det.get("activities")), _by_name(det.get("variants"))
    if which in ("durations", "failures"):
        keys = ["duration"] if which == "durations" else ["failure_probability", "on_failure"]
        for a in s["activities"]:
            if a["name"] in dact:
                for k in keys:
                    if k in dact[a["name"]]:
                        a[k] = copy.deepcopy(dact[a["name"]][k])
        return s
    if which == "variant_mix":
        for v in s["variants"]:
            if v["name"] in dvar:
                v["probability"] = dvar[v["name"]]["probability"]
        tot = sum(v["probability"] for v in s["variants"]) or 1.0
        for v in s["variants"]:
            v["probability"] = v["probability"] / tot
        return s
    if which == "early_exit":
        for v in s["variants"]:
            d = dvar.get(v["name"], {})
            for k in ("early_exit_probability", "early_exit_after_n_steps", "early_exit_after"):
                v[k] = copy.deepcopy(d.get(k, 0.0 if k == "early_exit_probability" else {}))
        return s
    if which == "concurrency":            # LLM spec without intra-case concurrency flags
        for v in s["variants"]:
            for st in v["steps"]:
                st["concurrent_with_previous"] = False
        return s
    if which == "routing":
        lact = _by_name(s["activities"])
        acts = copy.deepcopy(det["activities"])
        for a in acts:                       # keep the LLM's durations and failure model
            if a["name"] in lact:
                for k in ("duration", "failure_probability", "on_failure"):
                    if k in lact[a["name"]]:
                        a[k] = copy.deepcopy(lact[a["name"]][k])
        s.update(resources=copy.deepcopy(det["resources"]), variants=copy.deepcopy(det["variants"]),
                 activities=acts)
        return s
    raise ValueError(which)


def build_models() -> pd.DataFrame:
    s = pd.read_csv(RUNS, usecols=["source", "arm"]).drop_duplicates()
    s = s[s.arm.str.contains("qwen3.6-bf16") & s.arm.str.contains("compiler")]
    rows = []
    for src, arm in s.itertuples(index=False):
        fam, run = arm.split("#")
        llm = json.load(open(f"output/fischertechnik_lab_{src}/{run}/reports/simulation_spec.json"))
        det = json.load(open(f"results/deterministic/discovery_{src}/simulation_spec.json"))
        ctx = "semantics" if "semantics" in fam else "full"
        for w in SWAPS:
            path = f"{OUT}/models/{src}_{run}_{w}.py"
            try:
                code = compile_spec(swap(llm, det, w), concurrency_join=JOIN)
            except Exception as exc:
                rows.append(dict(source=src, run=run, ctx=ctx, swap=w, path=None,
                                 error=f"compile: {type(exc).__name__}: {exc}"[:300]))
                continue
            open(path, "w").write(code)
            rows.append(dict(source=src, run=run, ctx=ctx, swap=w, path=path, error=None))
    return pd.DataFrame(rows)


def main():
    os.makedirs(f"{OUT}/models", exist_ok=True)
    models = build_models()
    models.to_csv(f"{OUT}/models.csv", index=False)
    ok = models[models.path.notna()]
    print(f"{len(ok)}/{len(models)} models compiled", flush=True)
    jobs = [(r.source, t, f"{r.ctx}|{r.swap}#{r.run}", r.path) for r in ok.itertuples() for t in TARGETS]
    print(f"{len(jobs)} evaluations, M={M}, workers={WORKERS}", flush=True)
    rows = []
    with Pool(WORKERS) as pool:
        for i, r in enumerate(pool.imap_unordered(_score, jobs, chunksize=4), 1):
            rows += r
            if i % 200 == 0:
                print(f"{i}/{len(jobs)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(f"{OUT}/scores.csv", index=False)
    summarize(df)


def summarize(df: pd.DataFrame) -> None:
    df = df[df.kpi.isin(["flow_time_completed_s", "completed_cases", "overlapping_steps_per_case"])].copy()
    df["ctx"] = df.arm.str.split("|").str[0]
    df["swap"] = df.arm.str.split("|").str[1].str.split("#").str[0]
    df["run"] = df.arm.str.split("#").str[1]
    df["pair"] = ["in-sample" if s == t else "hold-out" if t[0] in "HG" else "cross-block"
                  for s, t in zip(df.source, df.target)]
    df["abs_bias"] = df.bias_pct.abs()
    base = df[df.swap == "none"].set_index(["run", "target", "kpi"]).abs_bias.rename("base")
    df = df.join(base, on=["run", "target", "kpi"])
    df["delta"] = df.abs_bias - df.base          # < 0: deterministic section is better
    g = (df.groupby(["kpi", "ctx", "swap", "pair"])
         .agg(abs_bias=("abs_bias", "mean"), delta=("delta", "mean"),
              better=("delta", lambda x: (x < -1).mean()), n=("delta", "size"))
         .round(2).reset_index())
    g.to_csv(f"{OUT}/summary.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 500):
        for kp in ("flow_time_completed_s", "completed_cases", "overlapping_steps_per_case"):
            print(f"\n== {kp}: mean |bias| % (delta vs none)")
            p = g[g.kpi == kp].pivot_table(index=["ctx", "swap"], columns="pair", values=["abs_bias", "delta"])
            print(p.round(1).to_string())


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "summary":
        summarize(pd.read_csv(f"{OUT}/scores.csv"))
    else:
        main()
