"""POST-HOC: compiler v2 (concurrency joined before the next sequential step).

The hold-out blocks are NOT untouched for v2 (their v1 results motivated the change), so
these numbers are reported separately from the frozen evaluation (results/score_all).
Arms: det-discovery / det-naive specs and the agents' specs, recompiled with v2.

    M=200 WORKERS=14 python analysis/score_v2.py -> results/score_all_v2/
"""
import glob
import json
import os
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
os.chdir(R)

import analysis.score_all as S  # noqa: E402
from analysis.deterministic_baseline import build_spec  # noqa: E402
from src.genai4simpy_agent.compiler import compile_spec  # noqa: E402

OUT = os.environ.get("SCORE_OUT", "results/score_all_v2")
MODELS = f"{OUT}/models"


def models_built_on(b: str) -> dict[str, str]:
    os.makedirs(MODELS, exist_ok=True)
    m = {}
    for a in ("naive", "discovery"):
        p = f"{MODELS}/det-{a}_{b}.py"
        if not os.path.exists(p):
            open(p, "w").write(compile_spec(build_spec(b, a, S.block_csv(b)), "next"))
        m[f"det-{a}-v2"] = p
    if b in S.BASE:
        for rd in sorted(glob.glob(f"output/fischertechnik_lab_{b}/*")):
            run = os.path.basename(rd)
            cond = S.run_condition(rd)
            spec_p = f"{rd}/reports/simulation_spec.json"
            if run == S.PAPER_RUN[b] or not cond or not os.path.exists(spec_p):
                continue
            p = f"{MODELS}/{b}_{run}.py"
            try:
                open(p, "w").write(compile_spec(json.load(open(spec_p)), "next"))
            except Exception as exc:
                print(b, run, "not compilable:", exc)
                continue
            llm, ctx, _, status = cond
            m[f"llm:{llm}|ctx:{ctx}|spec+compiler-v2|{status}#{run}"] = p
    return m


if __name__ == "__main__":
    S.OUT = OUT
    S.models_built_on = models_built_on
    S.main()
