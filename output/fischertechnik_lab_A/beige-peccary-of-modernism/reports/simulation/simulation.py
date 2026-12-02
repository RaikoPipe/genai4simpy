"""Discrete-event simulation of the manufacturing system (SimPy).

Reproduces the behaviour of the system that produced data/event_log.csv:
case arrivals (8 initial WIP + steady Poisson), per-variant routing with
parallel fork-join steps, shared single-capacity resources, service-time
distributions, and failures (401 = abandon, 418 = continue-if-bucket /
abandon-if-main).

The model generates its own cases (no trace replay).
"""
import random
import numpy as np
import pandas as pd
import simpy

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time inside run_single_replication)
# ---------------------------------------------------------------------------
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1, "vgr_1": 1, "vgr_2": 1, "wt_1": 1, "wt_2": 1,
    "ov_1": 1, "ov_2": 1, "mm_1": 1, "mm_2": 1, "sm_1": 1, "sm_2": 1,
    "dm_2": 1, "pm_1": 1, "hw_1": 1,
}
SIMULATION_TIME = 3183.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ---------------------------------------------------------------------------
# Service-time distributions per (activity, resource).
#   ("const", v)            -> fixed v
#   ("norm", mean, sd)      -> normal (clipped at 0.5)
#   ("exp", mean)           -> exponential
#   ("mix", p, m1, s1, m2, s2) -> mixture of two normals
# ---------------------------------------------------------------------------
SERVICE_DIST = {
    ("unload", "hbw_2"): ("norm", 37.0, 10.7),
    ("pick_up_and_transport", "vgr_2"): ("norm", 40.8, 3.6),
    ("pick_up_and_transport", "vgr_1"): ("norm", 40.2, 16.0),
    ("pick_up_and_transport", "wt_1"): ("norm", 26.1, 0.2),
    ("pick_up_and_transport", "wt_2"): ("norm", 29.1, 0.2),
    ("burn", "ov_1"): ("norm", 27.2, 5.3),
    ("burn", "ov_2"): ("norm", 34.8, 5.1),
    ("temper", "ov_1"): ("const", 51.5),
    ("mill", "mm_1"): ("const", 5.1),
    ("mill", "mm_2"): ("const", 14.4),
    ("deburr", "mm_1"): ("const", 14.5),
    ("deburr", "mm_2"): ("const", 14.2),
    ("drill", "mm_1"): ("const", 20.9),
    ("drill", "mm_2"): ("norm", 12.3, 5.0),
    ("sort", "sm_1"): ("norm", 11.7, 2.0),
    ("sort", "sm_2"): ("mix", 0.5, 8.4, 1.0, 245.7, 1.0),
    ("transport", "sm_1"): ("norm", 19.9, 1.3),
    ("transport", "sm_2"): ("const", 14.5),
    ("transport_from_to", "mm_2"): ("const", 12.9),
    ("cylindrical_drill", "dm_2"): ("norm", 24.0, 2.0),
    ("lower", "dm_2"): ("const", 14.0),
    ("punch_gill", "pm_1"): ("const", 27.5),
    ("punch_recesses", "pm_1"): ("const", 23.6),
    ("punch_ribbing", "pm_1"): ("norm", 27.4, 3.8),
    ("human_review", "hw_1"): ("mix", 0.7, 8.0, 4.0, 40.0, 15.0),
    ("store", "hbw_1"): ("norm", 38.0, 3.2),
    ("store_empty_bucket", "hbw_2"): ("norm", 41.1, 7.3),
    ("get_empty_bucket", "hbw_1"): ("norm", 37.1, 4.8),
}

# Bucket (auxiliary) tasks: a 418 failure on these does NOT abandon the case.
BUCKET_TASKS = {"store_empty_bucket", "get_empty_bucket"}

# ---------------------------------------------------------------------------
# Per-variant workflows.  A node is either
#   ("step", activity, resource)
#   ("fork", [(act1, res1), (act2, res2)])   # parallel fork-join
# The fork releases both branches at once; the case proceeds when the
# non-bucket (gate) branch completes.  The bucket branch runs in the
# background (it may still finish after the case is abandoned).
# ---------------------------------------------------------------------------
WORKFLOWS = {
    "WF_101": [
        ("step", "unload", "hbw_2"),
        ("step", "pick_up_and_transport", "vgr_2"),
        ("fork", [("pick_up_and_transport", "vgr_1"), ("store_empty_bucket", "hbw_2")]),
        ("step", "burn", "ov_1"),
        ("step", "temper", "ov_1"),
        ("step", "mill", "mm_1"),
        ("step", "deburr", "mm_1"),
        ("step", "sort", "sm_1"),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "human_review", "hw_1"),
        ("fork", [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")]),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "store", "hbw_1"),
    ],
    "WF_102": [
        ("step", "unload", "hbw_2"),
        ("step", "pick_up_and_transport", "vgr_2"),
        ("step", "pick_up_and_transport", "wt_2"),
        ("step", "drill", "mm_2"),
        ("step", "transport", "sm_2"),
        ("step", "lower", "dm_2"),
        ("step", "store_empty_bucket", "hbw_2"),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "human_review", "hw_1"),
        ("fork", [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")]),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "store", "hbw_1"),
    ],
    "WF_103": [
        ("step", "unload", "hbw_2"),
        ("step", "pick_up_and_transport", "vgr_2"),
        ("fork", [("pick_up_and_transport", "vgr_1"), ("store_empty_bucket", "hbw_2")]),
        ("step", "burn", "ov_1"),
        ("step", "temper", "ov_1"),
        ("step", "pick_up_and_transport", "wt_1"),
        ("step", "mill", "mm_1"),
        ("step", "deburr", "mm_1"),
        ("step", "transport", "sm_1"),
        ("step", "punch_recesses", "pm_1"),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "human_review", "hw_1"),
        ("fork", [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")]),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "store", "hbw_1"),
    ],
    "WF_104": [
        ("step", "pick_up_and_transport", "vgr_2"),
        ("fork", [("burn", "ov_2"), ("store_empty_bucket", "hbw_2")]),
        ("step", "pick_up_and_transport", "wt_2"),
        ("step", "mill", "mm_2"),
        ("step", "sort", "sm_2"),
        ("step", "pick_up_and_transport", "vgr_2"),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "pick_up_and_transport", "wt_1"),
        ("step", "deburr", "mm_1"),
        ("step", "transport", "sm_1"),
        ("step", "punch_gill", "pm_1"),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "human_review", "hw_1"),
        ("fork", [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")]),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "store", "hbw_1"),
    ],
    "WF_105": [
        ("step", "unload", "hbw_2"),
        ("step", "pick_up_and_transport", "vgr_2"),
        ("fork", [("pick_up_and_transport", "vgr_1"), ("store_empty_bucket", "hbw_2")]),
        ("step", "burn", "ov_1"),
        ("step", "pick_up_and_transport", "wt_1"),
        ("step", "deburr", "mm_1"),
        ("step", "sort", "sm_1"),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "human_review", "hw_1"),
        ("fork", [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")]),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "store", "hbw_1"),
    ],
    "WF_108": [
        ("step", "unload", "hbw_2"),
        ("step", "pick_up_and_transport", "vgr_2"),
        ("fork", [("burn", "ov_2"), ("store_empty_bucket", "hbw_2")]),
        ("step", "pick_up_and_transport", "wt_2"),
        ("step", "drill", "mm_2"),
        ("step", "deburr", "mm_2"),
        ("step", "sort", "sm_2"),
        ("step", "pick_up_and_transport", "vgr_2"),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "human_review", "hw_1"),
        ("fork", [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")]),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "store", "hbw_1"),
    ],
    "WF_109": [
        ("step", "unload", "hbw_2"),
        ("step", "pick_up_and_transport", "vgr_2"),
        ("fork", [("pick_up_and_transport", "vgr_1"), ("store_empty_bucket", "hbw_2")]),
        ("step", "burn", "ov_1"),
        ("step", "temper", "ov_1"),
        ("step", "pick_up_and_transport", "wt_1"),
        ("step", "mill", "mm_1"),
        ("step", "deburr", "mm_1"),
        ("step", "transport", "sm_1"),
        ("step", "punch_ribbing", "pm_1"),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "human_review", "hw_1"),
        ("fork", [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")]),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "store", "hbw_1"),
    ],
    "WF_1106": [
        ("step", "get_empty_bucket", "hbw_1"),
        ("step", "unload", "hbw_2"),
        ("step", "pick_up_and_transport", "vgr_2"),
        ("step", "burn", "ov_2"),
        ("step", "pick_up_and_transport", "wt_2"),
        ("step", "transport_from_to", "mm_2"),
        ("step", "transport", "sm_2"),
        ("step", "cylindrical_drill", "dm_2"),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "human_review", "hw_1"),
        ("fork", [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")]),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "store", "hbw_1"),
    ],
    "WF_1107": [
        ("step", "unload", "hbw_2"),
        ("step", "pick_up_and_transport", "vgr_2"),
        ("step", "store_empty_bucket", "hbw_2"),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "burn", "ov_1"),
        ("step", "pick_up_and_transport", "wt_1"),
        ("step", "drill", "mm_1"),
        ("step", "transport", "sm_1"),
        ("step", "punch_ribbing", "pm_1"),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "human_review", "hw_1"),
        ("fork", [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")]),
        ("step", "pick_up_and_transport", "vgr_1"),
        ("step", "store", "hbw_1"),
    ],
}

VARIANTS = list(WORKFLOWS.keys())
N_INITIAL_WIP = 8
STEADY_MEAN_INTERARRIVAL = 318.0   # seconds (10 steady arrivals over ~3183 s)
P_FAIL = 8.0 / 192.0               # per-attempt failure probability
P_401_GIVEN_FAIL = 1.0 / 8.0       # fraction of failures that are 401


def _sample_service(rng, act, res):
    spec = SERVICE_DIST.get((act, res), ("const", 30.0))
    kind = spec[0]
    if kind == "const":
        return max(0.5, spec[1])
    if kind == "norm":
        return max(0.5, rng.normal(spec[1], spec[2]))
    if kind == "exp":
        return max(0.5, rng.exponential(spec[1]))
    if kind == "mix":
        _, p, m1, s1, m2, s2 = spec
        if rng.random() < p:
            return max(0.5, rng.normal(m1, s1))
        return max(0.5, rng.normal(m2, s2))
    return 30.0


def run_single_replication(seed: int) -> pd.DataFrame:
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)

    sim_time = float(SIMULATION_TIME)
    rate_scale = float(ARRIVAL_RATE_SCALE) if ARRIVAL_RATE_SCALE else 1.0
    failures_on = bool(FAILURES_ENABLED)

    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=cap)
                 for name, cap in RESOURCE_CAPACITIES.items()}

    rows = []

    def record(case_id, variant, act, res, arrival, q_enter, t_start, t_end, state):
        rows.append({
            "case_id": case_id,
            "variant": variant,
            "activity": act,
            "resource": res,
            "case_arrival": float(arrival),
            "queue_enter": float(q_enter),
            "time:timestamp": float(t_start),
            "operation_end_time": float(t_end),
            "lifecycle:state": state,
        })

    def run_step(case_id, variant, act, res, arrival, is_bucket):
        """Execute one step. Returns True if the case should continue."""
        res_obj = resources[res]
        q_enter = env.now
        req = res_obj.request()
        yield req
        t_start = env.now
        # Decide failure before service (401 is instant; 418 runs full service).
        failed = failures_on and (rng.random() < P_FAIL)
        if failed:
            is_401 = rng.random() < P_401_GIVEN_FAIL
        else:
            is_401 = False
        if failed and is_401:
            svc = 0.016  # instant rejection
        else:
            svc = _sample_service(rng, act, res)
        yield env.timeout(svc)
        t_end = env.now
        res_obj.release(req)
        if failed:
            state = "failure"
            record(case_id, variant, act, res, arrival, q_enter, t_start, t_end, state)
            # 401 -> abandon.  418 -> continue only if bucket task.
            if is_401 or not is_bucket:
                return False
            return True
        record(case_id, variant, act, res, arrival, q_enter, t_start, t_end, "success")
        return True

    def run_fork(case_id, variant, branches, arrival):
        """Parallel fork-join. Returns True if the case should continue.
        The gate (non-bucket) branch controls continuation; the bucket branch
        runs in the background."""
        gate = None
        bucket = None
        for (act, res) in branches:
            if act in BUCKET_TASKS:
                bucket = (act, res)
            else:
                gate = (act, res)
        if gate is None:
            gate = branches[0]
            bucket = branches[1] if len(branches) > 1 else None

        # Run the bucket branch as an independent background process.
        if bucket is not None:
            def bucket_proc():
                yield from run_step(case_id, variant, bucket[0], bucket[1], arrival, True)
            env.process(bucket_proc())

        # The case waits for the gate branch.
        cont = yield from run_step(case_id, variant, gate[0], gate[1], arrival, False)
        return cont

    def run_case(case_id, variant, arrival):
        wf = WORKFLOWS[variant]
        for node in wf:
            if node[0] == "step":
                _, act, res = node
                cont = yield from run_step(case_id, variant, act, res, arrival,
                                           act in BUCKET_TASKS)
                if not cont:
                    return
            else:  # fork
                cont = yield from run_fork(case_id, variant, node[1], arrival)
                if not cont:
                    return

    # ---- arrivals ----
    def arrivals():
        # Initial WIP burst (8 cases in the first few seconds).
        for i in range(N_INITIAL_WIP):
            cid = f"case_{i}"
            var = VARIANTS[i % len(VARIANTS)]
            env.process(run_case(cid, var, env.now))
            yield env.timeout(rng.exponential(0.9))
        # Steady Poisson arrivals.
        idx = N_INITIAL_WIP
        while True:
            gap = rng.exponential(STEADY_MEAN_INTERARRIVAL / rate_scale)
            yield env.timeout(gap)
            if env.now >= sim_time:
                break
            cid = f"case_{idx}"
            var = VARIANTS[idx % len(VARIANTS)]
            env.process(run_case(cid, var, env.now))
            idx += 1

    env.process(arrivals())
    env.run(until=sim_time)

    df = pd.DataFrame(rows)
    if len(df) == 0:
        df = pd.DataFrame(columns=["case_id", "variant", "activity", "resource",
                                   "case_arrival", "queue_enter", "time:timestamp",
                                   "operation_end_time", "lifecycle:state"])
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print("rows:", len(df))
    print("cases:", df["case_id"].nunique())
    print("completed (reached store):",
          df[df["activity"] == "store"]["case_id"].nunique())
    print("failures:", (df["lifecycle:state"] == "failure").sum())
    svc = df["operation_end_time"] - df["time:timestamp"]
    print("mean service: %.1f  mean flow (per case): %.1f" % (
        svc.mean(),
        (df.groupby("case_id")["operation_end_time"].max()
         - df.groupby("case_id")["case_arrival"].first()).mean()))
