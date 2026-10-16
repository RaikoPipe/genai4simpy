"""Score FROZEN pipeline arms once on the untouched hold-out blocks (data/holdout/).

(a) frozen discovery on unseen data: deterministic naive / discovery specs built from each
    hold-out block itself (in-sample on new data — tests the discovery code, not transfer);
(b) transfer: every model built on blocks A/B/C (paper, new LLM runs, deterministic arms)
    scored on every hold-out block.

    M=200 RUNS="A=r1,r2 B=r3 C=r4,r5" python analysis/holdout_eval.py -> results/holdout/
"""
import glob
import json
import os
import sys

import pandas as pd

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
os.chdir(R)

import evaluate_v2 as ev  # noqa: E402
from analysis._common import RUN as PAPER_RUN  # noqa: E402
from analysis.deterministic_baseline import build_spec  # noqa: E402
from src.genai4simpy_agent.compiler import compile_spec  # noqa: E402

M = int(os.environ.get("M", 200))
RUNS = {k: v.split(",") for k, v in (x.split("=") for x in os.environ.get("RUNS", "").split())}
OUT = "results/holdout"
KP = ["completed_cases", "cases_entered", "flow_time_completed_s", "time_in_system_all_s", "failure_rate",
      "overlapping_steps_per_case", "activity_mape", "variant_jsd", "utilization_mae_pp"]


def transfer_models() -> dict[str, str]:
    m = {}
    for b in ("A", "B", "C"):
        m[f"paper[{b}]"] = f"output/fischertechnik_lab_{b}/{PAPER_RUN[b]}/reports/simulation/simulation.py"
        for a in ("naive", "discovery"):
            m[f"det-{a}[{b}]"] = f"results/deterministic/{a}_{b}/simulation.py"
        for run in RUNS.get(b, []):
            p = f"output/fischertechnik_lab_{b}/{run}/reports/simulation/simulation.py"
            if os.path.exists(p):
                m[f"new-code[{b}:{run}]"] = p
    return {k: v for k, v in m.items() if os.path.exists(v)}


def main():
    os.makedirs(f"{OUT}/models", exist_ok=True)
    rows = []
    for csv in sorted(glob.glob("data/holdout/block-H*.csv")):
        h = os.path.basename(csv)[6:-4]
        real, T = ev.load_real(csv)
        gt = ev.kpis(real, T); gt = ev.kpis(real, T, ref=gt)
        arms = dict(transfer_models())
        for a in ("naive", "discovery"):
            p = f"{OUT}/models/{a}_{h}.py"
            open(p, "w").write(compile_spec(build_spec(h, a, csv)))
            arms[f"det-{a}[self]"] = p
        for arm, path in arms.items():
            try:
                mod = ev.load_module(path, "ho_" + "".join(c if c.isalnum() else "_" for c in f"{h}_{arm}"))
                ks = [ev.kpis(ev.simulate(mod, 42 + i, T), T, ref=gt) for i in range(M)]
            except Exception as exc:
                print(h, arm, "FAILED:", type(exc).__name__, str(exc)[:200], flush=True)
                continue
            for kp in KP:
                s = ev.summarize([k[kp] for k in ks], None if kp in ev.ERROR_KPIS else gt[kp])
                rows.append(dict(block=h, arm=arm, kpi=kp, **s))
            print(h, arm, "done", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(f"{OUT}/holdout_scores.csv", index=False)
    df["family"] = df["arm"].str.replace(r"\[.*\]", "", regex=True) + df["arm"].str.contains(r"\[self\]").map(
        {True: " (built on hold-out)", False: " (built on A/B/C)"})
    fl = df[df.kpi == "flow_time_completed_s"].assign(abs_bias=lambda x: x.bias_pct.abs())
    cc = df[df.kpi == "completed_cases"].assign(abs_bias=lambda x: x.bias_pct.abs())
    summ = pd.DataFrame({"flow_|bias|_mean": fl.groupby("family").abs_bias.mean(),
                         "flow_|bias|_median": fl.groupby("family").abs_bias.median(),
                         "completed_|bias|_mean": cc.groupby("family").abs_bias.mean(),
                         "completed_|bias|_median": cc.groupby("family").abs_bias.median(),
                         "n_pairs": fl.groupby("family").size()}).round(1)
    summ.to_csv(f"{OUT}/holdout_summary.csv")
    print(summ.to_string())


if __name__ == "__main__":
    main()
