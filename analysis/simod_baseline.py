"""SIMOD baseline (external, LLM-free BPS discovery; proposal P4 / assessment §5.3).

Stage 1 (run with the SIMOD venv):  .venv-simod/bin/python analysis/simod_baseline.py discover <train_csv> <name>
    - converts the block to SIMOD's format (enable = request time, start, end, resource),
    - runs `simod --one-shot` (default discovery, no hyper-parameter optimisation),
    - pre-simulates M Prosimos logs with fixed seeds, starting at the training block's t0
      (SIMOD's resource calendars are time-of-day based),
    - writes results/simod/<name>/simulation.py, an evaluate_v2 adapter that serves seed i's log.
Stage 2: score the adapter like any other model (analysis/holdout_eval.py, compare_runs.py).

Limitations: SIMOD has no variant label and no failure outcome — every simulated attempt is
'success' and the variant is 'unknown' (variant JSD / failure rate are not meaningful here).
"""
import glob
import json
import os
import random
import subprocess
import sys

import numpy as np
import pandas as pd

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
os.chdir(R)

M = int(os.environ.get("M", 200))
CASE_FACTOR = 3   # simulate more cases than observed; evaluate_v2 truncates at the window end
SCHEMA = dict(case_col="case", activity_col="concept:name", resource_col="org:resource",
              start_col="time:timestamp", end_col="operation_end_time", variant_col="process_model_id",
              lifecycle_col="lifecycle:transition", instance_col="identifier:id", enabled_value="scheduled",
              start_value="start", complete_value="complete", state_col="lifecycle:state")

ADAPTER = '''"""evaluate_v2 adapter for a pre-simulated SIMOD/Prosimos model (see analysis/simod_baseline.py)."""
import os
import pandas as pd

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sims")
_FILES = sorted(f for f in os.listdir(_DIR) if f.endswith(".parquet"))
RESOURCE_CAPACITIES = __CAPS__
SIMULATION_TIME = __T__
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True


def run_single_replication(seed):
    df = pd.read_parquet(os.path.join(_DIR, _FILES[seed % len(_FILES)]))
    return df[df["operation_end_time"] <= SIMULATION_TIME].reset_index(drop=True)
'''


OPT_CONFIG = """version: 5
common:
  train_log_path: {train}
  log_ids:
    case: case_id
    activity: activity
    resource: resource
    start_time: start_time
    end_time: end_time
    enabled_time: enable_time
  perform_final_evaluation: false
  clean_intermediate_files: true
  discover_data_attributes: false
preprocessing:
  multitasking: false
control_flow:
  optimization_metric: three_gram_distance
  num_iterations: 20
  num_evaluations_per_iteration: 3
  gateway_probabilities: [equiprobable, discovery]
  mining_algorithm: sm1
  epsilon: [0.0, 1.0]
  eta: [0.0, 1.0]
  replace_or_joins: [true, false]
  prioritize_parallelism: [true, false]
case_arrival:
  optimization_metric: arrival_event_distribution
  num_iterations: 10
  num_evaluations_per_iteration: 3
  outlier_threshold: [5.0, 50.0]
resource_model:
  optimization_metric: circadian_event_distribution
  num_iterations: 20
  num_evaluations_per_iteration: 3
  discovery_type: differentiated_by_resource
  discover_prioritization_rules: true
  discover_batching_rules: false
  granularity: [15, 60]
  confidence: [0.5, 0.85]
  support: [0.01, 0.3]
  participation: [0.2, 0.5]
extraneous_activity_delays:
  optimization_metric: relative_event_distribution
  discovery_method: COMPLEX
  num_iterations: 10
  num_evaluations_per_iteration: 3
"""


def discover(train_csv: str, name: str, optimise: bool = False) -> None:
    """One-shot (default settings) or optimised (hyper-parameter search, incl. prioritisation
    rules) SIMOD discovery; the optimised variant is stored as results/simod/<name>-opt."""
    if optimise:
        name = name + "-opt"
    from src.data_extraction_tools.eventlog import build_instances

    out = f"results/simod/{name}"
    os.makedirs(f"{out}/sims", exist_ok=True)
    df = pd.read_csv(train_csv)
    inst, meta = build_instances(df, SCHEMA)
    t0 = pd.Timestamp(meta["t0"])
    to_ts = lambda s: (t0 + pd.to_timedelta(s, unit="s")).strftime("%Y-%m-%dT%H:%M:%S.%f+00:00")
    log = pd.DataFrame({"case_id": inst["case_id"], "activity": inst["activity"], "resource": inst["resource"],
                        "enable_time": inst["enabled"].fillna(inst["start"]).map(to_ts),
                        "start_time": inst["start"].map(to_ts), "end_time": inst["end"].map(to_ts)})
    log.to_csv(f"{out}/train_log.csv", index=False)
    simod = os.path.join(os.path.dirname(sys.executable), "simod")
    if optimise:
        cfg = f"{out}/config.yaml"
        open(cfg, "w").write(OPT_CONFIG.format(train=os.path.abspath(f"{out}/train_log.csv")))
        subprocess.run([simod, "--configuration", cfg, "--output", f"{out}/simod_out"], check=True)
    else:
        subprocess.run([simod, "--one-shot", "--event-log", f"{out}/train_log.csv", "--output",
                        f"{out}/simod_out"], check=True)
    bpmn = sorted(glob.glob(f"{out}/simod_out/best_result/*.bpmn"))[-1]
    params = bpmn[:-5] + ".json"   # SIMOD writes <log>.bpmn + <log>.json (simulation parameters)
    if not os.path.exists(params):
        raise FileNotFoundError(f"SIMOD parameters not found next to {bpmn}")
    from prosimos.simulation_engine import run_simulation

    n_cases = CASE_FACTOR * inst["case_id"].nunique()
    for i in range(M):
        seed = 42 + i
        random.seed(seed)
        np.random.seed(seed)
        tmp = f"{out}/sims/_tmp.csv"
        run_simulation(bpmn, params, n_cases, log_out_path=tmp, starting_at=t0.isoformat())
        s = pd.read_csv(tmp)
        tt = lambda c: (pd.to_datetime(s[c], format="mixed", utc=True) - t0).dt.total_seconds()
        sim = pd.DataFrame({"case_id": s["case_id"].astype(str), "variant": "unknown", "activity": s["activity"],
                            "resource": s["resource"], "case_arrival": np.nan, "queue_enter": tt("enable_time"),
                            "time:timestamp": tt("start_time"), "operation_end_time": tt("end_time"),
                            "lifecycle:state": "success"})
        sim["case_arrival"] = sim.groupby("case_id")["queue_enter"].transform("min")
        sim.to_parquet(f"{out}/sims/seed_{seed:05d}.parquet", index=False)
        os.remove(tmp)
    caps = {r: 1 for r in sorted(inst["resource"].unique())}
    open(f"{out}/simulation.py", "w").write(ADAPTER.replace("__CAPS__", json.dumps(caps))
                                            .replace("__T__", repr(meta["T"])))
    print(f"SIMOD model for {name}: {bpmn}, {M} simulated logs")


if __name__ == "__main__":
    if sys.argv[1] == "discover":
        discover(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "optimise":
        discover(sys.argv[2], sys.argv[3], optimise=True)
