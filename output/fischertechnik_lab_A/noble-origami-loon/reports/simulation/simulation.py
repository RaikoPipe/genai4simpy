"""Discrete-event simulation of the manufacturing system (SimPy).

Reproduces the behaviour observed in data/event_log.csv: case arrivals,
per-variant routing, resource contention (incl. the crane hbw_2), service
times, and failures.  Generates its own cases (no trace replay).
"""
import random
import numpy as np
import pandas as pd
import simpy

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time by run_single_replication)
# ---------------------------------------------------------------------------
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1, "vgr_1": 1, "vgr_2": 1, "wt_1": 1, "wt_2": 1,
    "ov_1": 1, "ov_2": 1, "mm_1": 1, "mm_2": 1, "sm_1": 1, "sm_2": 1,
    "dm_2": 1, "pm_1": 1, "hw_1": 1,
}
SIMULATION_TIME = 3182.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ---------------------------------------------------------------------------
# Service-time parameters: (activity, resource) -> (mean, std) seconds.
# Fitted to the observed service times (end - start).
# ---------------------------------------------------------------------------
_SERVICE = {
    ("unload", "hbw_2"): (37.0, 10.7),
    ("store_empty_bucket", "hbw_2"): (41.1, 7.3),
    ("get_empty_bucket", "hbw_1"): (37.1, 4.8),
    ("store", "hbw_1"): (38.0, 3.2),
    ("pick_up_and_transport", "vgr_1"): (40.2, 16.0),
    ("pick_up_and_transport", "vgr_2"): (40.8, 3.6),
    ("pick_up_and_transport", "wt_1"): (26.1, 0.2),
    ("pick_up_and_transport", "wt_2"): (29.1, 0.2),
    ("burn", "ov_1"): (27.2, 5.3),
    ("burn", "ov_2"): (34.9, 5.1),
    ("temper", "ov_1"): (51.5, 0.1),
    ("mill", "mm_1"): (5.1, 0.1),
    ("mill", "mm_2"): (14.4, 0.5),
    ("deburr", "mm_1"): (14.5, 0.4),
    ("deburr", "mm_2"): (14.2, 0.5),
    ("drill", "mm_1"): (20.9, 1.0),
    ("drill", "mm_2"): (12.3, 5.0),
    ("sort", "sm_1"): (11.7, 2.0),
    ("sort", "sm_2"): (12.0, 2.0),
    ("transport", "sm_1"): (19.9, 1.3),
    ("transport", "sm_2"): (14.5, 0.1),
    ("lower", "dm_2"): (14.0, 0.1),
    ("cylindrical_drill", "dm_2"): (24.0, 2.0),
    ("transport_from_to", "mm_2"): (12.9, 0.3),
    ("punch_recesses", "pm_1"): (23.6, 0.2),
    ("punch_ribbing", "pm_1"): (27.4, 3.8),
    ("punch_gill", "pm_1"): (27.5, 1.0),
    ("human_review", "hw_1"): (14.0, 18.5),
}

# Failure probability per (activity, resource).  Observed failures are rare.
_FAIL_P = {
    ("sort", "sm_2"): 0.10,
    ("human_review", "hw_1"): 0.05,
}
_DEFAULT_FAIL_P = 0.01

# ---------------------------------------------------------------------------
# Routing per variant: list of phases; each phase is a list of
# (activity, resource) executed in parallel.  The case waits for every step
# in a phase to finish before starting the next phase.
# ---------------------------------------------------------------------------
P = "pick_up_and_transport"
ROUTING = {
    "WF_101": [
        [("unload", "hbw_2")],
        [(P, "vgr_2")],
        [("store_empty_bucket", "hbw_2"), (P, "vgr_1")],
        [("burn", "ov_1")],
        [("temper", "ov_1")],
        [("mill", "mm_1")],
        [("deburr", "mm_1")],
        [("sort", "sm_1")],
        [(P, "vgr_1")],
        [("human_review", "hw_1")],
        [(P, "vgr_1")],
        [("get_empty_bucket", "hbw_1")],
        [(P, "vgr_1")],
        [("store", "hbw_1")],
    ],
    "WF_102": [
        [("unload", "hbw_2")],
        [(P, "vgr_2")],
        [(P, "wt_2")],
        [("drill", "mm_2")],
        [("transport", "sm_2")],
        [("lower", "dm_2")],
        [("store_empty_bucket", "hbw_2")],
        [(P, "vgr_1")],
        [("human_review", "hw_1")],
        [(P, "vgr_1")],
        [("get_empty_bucket", "hbw_1")],
        [(P, "vgr_1")],
        [("store", "hbw_1")],
    ],
    "WF_103": [
        [("unload", "hbw_2")],
        [(P, "vgr_2")],
        [("store_empty_bucket", "hbw_2"), (P, "vgr_1")],
        [("burn", "ov_1")],
        [("temper", "ov_1")],
        [(P, "wt_1")],
        [("mill", "mm_1")],
        [("deburr", "mm_1")],
        [("transport", "sm_1")],
        [("punch_recesses", "pm_1")],
        [(P, "vgr_1")],
        [("human_review", "hw_1")],
        [(P, "vgr_1")],
        [("get_empty_bucket", "hbw_1")],
        [(P, "vgr_1")],
        [("store", "hbw_1")],
    ],
    "WF_104": [
        [("unload", "hbw_2")],
        [(P, "vgr_2")],
        [("store_empty_bucket", "hbw_2"), ("burn", "ov_2")],
        [(P, "wt_2")],
        [("mill", "mm_2")],
        [("sort", "sm_2")],
        [(P, "vgr_2")],
        [(P, "vgr_1")],
        [(P, "wt_1")],
        [("deburr", "mm_1")],
        [("transport", "sm_1")],
        [("punch_gill", "pm_1")],
        [(P, "vgr_1")],
        [("human_review", "hw_1")],
        [(P, "vgr_1")],
        [("get_empty_bucket", "hbw_1")],
        [(P, "vgr_1")],
        [("store", "hbw_1")],
    ],
    "WF_105": [
        [("unload", "hbw_2")],
        [(P, "vgr_2")],
        [("store_empty_bucket", "hbw_2"), (P, "vgr_1")],
        [("burn", "ov_1")],
        [(P, "wt_1")],
        [("deburr", "mm_1")],
        [("sort", "sm_1")],
        [(P, "vgr_1")],
        [("human_review", "hw_1")],
        [(P, "vgr_1")],
        [("get_empty_bucket", "hbw_1")],
        [(P, "vgr_1")],
        [("store", "hbw_1")],
    ],
    "WF_108": [
        [("unload", "hbw_2")],
        [(P, "vgr_2")],
        [("store_empty_bucket", "hbw_2"), ("burn", "ov_2")],
        [(P, "wt_2")],
        [("drill", "mm_2")],
        [("deburr", "mm_2")],
        [("sort", "sm_2")],
        [(P, "vgr_2")],
        [(P, "vgr_1")],
        [("human_review", "hw_1")],
        [(P, "vgr_1")],
        [("get_empty_bucket", "hbw_1")],
        [(P, "vgr_1")],
        [("store", "hbw_1")],
    ],
    "WF_109": [
        [("unload", "hbw_2")],
        [(P, "vgr_2")],
        [("store_empty_bucket", "hbw_2"), (P, "vgr_1")],
        [("burn", "ov_1")],
        [("temper", "ov_1")],
        [(P, "wt_1")],
        [("mill", "mm_1")],
        [("deburr", "mm_1")],
        [("transport", "sm_1")],
        [("punch_ribbing", "pm_1")],
        [(P, "vgr_1")],
        [("human_review", "hw_1")],
        [(P, "vgr_1")],
        [("get_empty_bucket", "hbw_1")],
        [(P, "vgr_1")],
        [("store", "hbw_1")],
    ],
    "WF_1106": [
        [("unload", "hbw_2")],
        [(P, "vgr_2")],
        [("burn", "ov_2")],
        [(P, "wt_2")],
        [("get_empty_bucket", "hbw_1")],
        [("transport_from_to", "mm_2")],
        [("transport", "sm_2")],
        [("cylindrical_drill", "dm_2")],
        [(P, "vgr_1")],
        [("human_review", "hw_1")],
        [(P, "vgr_1")],
        [("get_empty_bucket", "hbw_1")],
        [(P, "vgr_1")],
        [("store", "hbw_1")],
    ],
    "WF_1107": [
        [("unload", "hbw_2")],
        [(P, "vgr_2")],
        [("store_empty_bucket", "hbw_2"), (P, "vgr_1")],
        [("burn", "ov_1")],
        [(P, "wt_1")],
        [("drill", "mm_1")],
        [("transport", "sm_1")],
        [("punch_ribbing", "pm_1")],
        [(P, "vgr_1")],
        [("human_review", "hw_1")],
        [(P, "vgr_1")],
        [("get_empty_bucket", "hbw_1")],
        [(P, "vgr_1")],
        [("store", "hbw_1")],
    ],
}
VARIANTS = list(ROUTING.keys())

# Mean inter-arrival time (seconds).  ~18 cases in a 3182 s window.
_MEAN_IAT = 185.0


def _service_time(rng, activity, resource):
    mean, std = _SERVICE.get((activity, resource), (20.0, 5.0))
    t = rng.gauss(mean, std)
    return max(0.05, t)


def _fail_prob(activity, resource):
    return _FAIL_P.get((activity, resource), _DEFAULT_FAIL_P)


def run_single_replication(seed: int) -> pd.DataFrame:
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)

    # Read knobs at call time.
    capacities = dict(RESOURCE_CAPACITIES)
    horizon = float(SIMULATION_TIME)
    scale = float(ARRIVAL_RATE_SCALE) if ARRIVAL_RATE_SCALE > 0 else 1.0
    failures_on = bool(FAILURES_ENABLED)

    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=c)
                 for name, c in capacities.items()}

    rows = []
    case_counter = [0]

    def record(case_id, variant, activity, resource, case_arrival,
               queue_enter, start, end, state):
        rows.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource,
            "case_arrival": float(case_arrival),
            "queue_enter": float(queue_enter),
            "time:timestamp": float(start),
            "operation_end_time": float(end),
            "lifecycle:state": state,
        })

    def run_step(env, case_id, variant, activity, resource, case_arrival):
        """Execute one (activity, resource) step; record a row (and a retry)."""
        res = resources[resource]
        queue_enter = env.now
        req = res.request()
        yield env.timeout(0)  # ensure queue_enter ordering
        yield req
        start = env.now
        dur = _service_time(rng, activity, resource)
        yield env.timeout(dur)
        end = env.now
        res.release(req)
        failed = failures_on and (rng.random() < _fail_prob(activity, resource))
        state = "failure" if failed else "success"
        record(case_id, variant, activity, resource, case_arrival,
               queue_enter, start, end, state)
        if failed:
            # Retry the same step (new attempt row).
            yield run_step(env, case_id, variant, activity, resource,
                           case_arrival)

    def run_case(env, case_id, variant, case_arrival):
        phases = ROUTING[variant]
        for phase in phases:
            if not phase:
                continue
            if len(phase) == 1:
                act, res = phase[0]
                yield run_step(env, case_id, variant, act, res, case_arrival)
            else:
                # Parallel steps: run concurrently, wait for all.
                procs = [env.process(run_step(env, case_id, variant, a, r,
                                              case_arrival))
                         for (a, r) in phase]
                for pr in procs:
                    yield pr

    def arrivals():
        i = 0
        while True:
            iat = rng.exponential(_MEAN_IAT / scale)
            yield env.timeout(iat)
            i += 1
            case_id = f"case_{i}"
            variant = VARIANTS[int(rng.integers(len(VARIANTS)))]
            env.process(run_case(env, case_id, variant, env.now))

    env.process(arrivals())
    env.run(until=horizon)

    df = pd.DataFrame(rows, columns=[
        "case_id", "variant", "activity", "resource", "case_arrival",
        "queue_enter", "time:timestamp", "operation_end_time",
        "lifecycle:state"])
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print("rows:", len(df))
    print("completed cases (have store):",
          df[df["activity"] == "store"]["case_id"].nunique())
    ft = (df[df["activity"] == "store"]["operation_end_time"]
          - df[df["activity"] == "store"]["case_arrival"])
    print("flow time mean:", round(float(ft.mean()), 1))
