"""
Discrete-Event Simulation of a two-line manufacturing system.

Reproduces the behaviour of the system that produced data/event_log.csv:
throughput, flow times, waiting, utilisation, routing and failures.

System overview
---------------
Two parallel production lines share a set of resources (all capacity 1):
  hbw_1, hbw_2 : bucket handling workstations
  ov_1, ov_2   : ovens (burn, temper)
  mm_1, mm_2   : milling machines (mill, deburr, drill, transport_from_to)
  sm_1, sm_2   : sorters (sort, transport)
  dm_2         : drilling machine (lower, cylindrical_drill)
  pm_1         : punching machine (punch_recesses, punch_ribbing, punch_gill)
  hw_1         : human review workstation
  vgr_1, vgr_2 : vertical gantry robots (pick_up_and_transport)
  wt_1, wt_2   : workpiece transports (pick_up_and_transport)

Cases arrive in a two-phase process: an initial near-simultaneous burst of
8 cases, followed by steady-state (exponential) arrivals.

Each case follows a variant-specific route. Some steps (store_empty_bucket,
get_empty_bucket) are fire-and-forget side-branches that run in parallel
with the main flow.

Service times are drawn from empirical distributions (resampled from the
observed log). Burn durations are deterministic per variant.

Failures are retryable: a failed attempt is followed by a retry (new attempt,
same activity) that eventually succeeds.
"""

import random
import numpy as np
import pandas as pd
import simpy

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time inside run_single_replication)
# ---------------------------------------------------------------------------

RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "ov_1": 1, "ov_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "dm_2": 1,
    "pm_1": 1,
    "hw_1": 1,
    "vgr_1": 1, "vgr_2": 1,
    "wt_1": 1, "wt_2": 1,
}

SIMULATION_TIME = 3200.0   # seconds (harness overrides)
ARRIVAL_RATE_SCALE = 1.0   # divide inter-arrival times by this
FAILURES_ENABLED = True    # when False, no attempt fails

# ---------------------------------------------------------------------------
# Empirical service-time samples (resampled from the observed log)
# ---------------------------------------------------------------------------

_SVC_SAMPLES = {
    "VGR": [46.37, 47.43, 41.13, 41.26, 16.33, 45.55, 52.71, 43.83, 36.61, 71.68,
            24.87, 28.74, 36.05, 60.32, 45.54, 46.48, 49.52, 24.71, 43.76, 48.26,
            53.87, 51.27, 36.9, 43.43, 51.07, 58.12, 23.9, 36.83, 45.66, 92.49,
            42.59, 36.54, 46.35, 51.72, 40.68, 41.32, 43.76, 39.97, 27.15, 45.36,
            54.86, 42.61, 52.47, 40.83, 43.25, 45.12, 36.39, 47.88, 23.15, 25.99,
            38.26, 62.86, 46.4, 25.33, 44.69],
    "WT": [30.26, 34.1, 29.24, 29.73, 30.66, 32.28, 30.3, 29.43, 29.47, 33.62,
           26.0, 32.27, 32.32, 35.6],
    "burn@ov_1": [22.44, 22.44, 32.99, 32.82, 28.73, 27.38, 21.44, 40.52],
    "burn@ov_2": [27.67, 37.74, 37.72, 43.07, 32.6],
    "cylindrical_drill@dm_2": [27.07, 23.71],
    "deburr": [16.21, 15.61, 15.6, 16.89, 14.9, 15.32, 15.66, 15.15, 20.9],
    "drill": [17.21, 17.72, 6.15, 22.06],
    "get_empty_bucket@hbw_1": [50.01, 37.71, 35.98, 37.47, 32.44, 32.04, 38.01,
                               38.71, 46.88, 37.71, 40.32],
    "human_review@hw_1": [63.08, 2.78, 3.49, 13.99, 1.29, 3.91, 4.21, 3.04, 48.85,
                          3.05, 33.21, 11.38, 19.08, 5.13],
    "lower@dm_2": [15.32, 15.16],
    "mill": [6.24, 6.35, 6.34, 8.13, 15.6, 12.87],
    "punch_gill@pm_1": [28.27],
    "punch_recesses@pm_1": [43.05, 24.24],
    "punch_ribbing@pm_1": [40.91, 32.72],
    "sort": [10.07, 15.3, 9.68, 14.52, 15.46, 246.97],
    "store@hbw_1": [42.34, 35.44, 38.27],
    "store_empty_bucket@hbw_2": [41.97, 41.77, 37.73, 37.49, 65.16, 34.18, 43.65,
                                 43.71, 39.51, 41.58, 41.94, 39.83, 35.74, 45.9, 46.03],
    "temper@ov_1": [52.57, 55.19, 54.05, 52.88, 52.66],
    "transport": [15.69, 18.34, 22.51, 21.0, 22.4, 25.22, 16.35, 19.38, 22.68],
    "transport_from_to@mm_2": [13.48, 13.9],
    "unload@hbw_2": [53.55, 52.26, 39.82, 40.21, 36.37, 44.21, 40.71, 37.76, 41.44,
                     36.27, 0.02, 33.8, 39.71, 34.37, 35.35, 47.43, 45.63],
}

# Deterministic burn duration per variant (seconds)
_BURN_PER_VARIANT = {
    "WF_101": 22.44, "WF_102": 27.67, "WF_103": 32.90, "WF_104": 37.73,
    "WF_105": 28.05, "WF_108": 43.07, "WF_109": 21.44, "WF_1106": 32.60,
    "WF_1107": 40.52,
}

# Per-activity failure rates (from the log: 8 failures / 192 attempts)
_FAIL_RATES = {
    "pick_up_and_transport": 0.0725,
    "store_empty_bucket": 0.1333,
    "unload": 0.0588,
}

# ---------------------------------------------------------------------------
# Variant routes: list of (activity, resource, is_parallel)
# ---------------------------------------------------------------------------

def _route(variant):
    P = True   # parallel (fire-and-forget side-branch)
    M = False  # main flow
    routes = {
        "WF_101": [
            ("unload", "hbw_2", M),
            ("pick_up_and_transport", "vgr_2", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("store_empty_bucket", "hbw_2", P),
            ("burn", "ov_1", M),
            ("temper", "ov_1", M),
            ("mill", "mm_1", M),
            ("deburr", "mm_1", M),
            ("sort", "sm_1", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("human_review", "hw_1", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("get_empty_bucket", "hbw_1", P),
            ("pick_up_and_transport", "vgr_1", M),
            ("store", "hbw_1", M),
        ],
        "WF_102": [
            ("unload", "hbw_2", M),
            ("pick_up_and_transport", "vgr_2", M),
            ("pick_up_and_transport", "wt_2", M),
            ("drill", "mm_2", M),
            ("transport", "sm_2", M),
            ("lower", "dm_2", M),
            ("store_empty_bucket", "hbw_2", P),
            ("pick_up_and_transport", "vgr_1", M),
            ("human_review", "hw_1", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("get_empty_bucket", "hbw_1", P),
            ("pick_up_and_transport", "vgr_1", M),
            ("store", "hbw_1", M),
        ],
        "WF_103": [
            ("unload", "hbw_2", M),
            ("pick_up_and_transport", "vgr_2", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("store_empty_bucket", "hbw_2", P),
            ("burn", "ov_1", M),
            ("temper", "ov_1", M),
            ("pick_up_and_transport", "wt_1", M),
            ("mill", "mm_1", M),
            ("deburr", "mm_1", M),
            ("transport", "sm_1", M),
            ("punch_recesses", "pm_1", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("human_review", "hw_1", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("get_empty_bucket", "hbw_1", P),
            ("pick_up_and_transport", "vgr_1", M),
            ("store", "hbw_1", M),
        ],
        "WF_104": [
            ("pick_up_and_transport", "vgr_2", M),
            ("burn", "ov_2", M),
            ("store_empty_bucket", "hbw_2", P),
            ("pick_up_and_transport", "wt_2", M),
            ("mill", "mm_2", M),
            ("sort", "sm_2", M),
            ("pick_up_and_transport", "vgr_2", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("pick_up_and_transport", "wt_1", M),
            ("deburr", "mm_1", M),
            ("transport", "sm_1", M),
            ("punch_gill", "pm_1", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("human_review", "hw_1", M),
            ("get_empty_bucket", "hbw_1", P),
            ("pick_up_and_transport", "vgr_1", M),
            ("store", "hbw_1", M),
        ],
        "WF_105": [
            ("unload", "hbw_2", M),
            ("pick_up_and_transport", "vgr_2", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("store_empty_bucket", "hbw_2", P),
            ("burn", "ov_1", M),
            ("pick_up_and_transport", "wt_1", M),
            ("deburr", "mm_1", M),
            ("sort", "sm_1", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("human_review", "hw_1", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("get_empty_bucket", "hbw_1", P),
            ("pick_up_and_transport", "vgr_1", M),
            ("store", "hbw_1", M),
        ],
        "WF_108": [
            ("unload", "hbw_2", M),
            ("pick_up_and_transport", "vgr_2", M),
            ("burn", "ov_2", M),
            ("store_empty_bucket", "hbw_2", P),
            ("pick_up_and_transport", "wt_2", M),
            ("drill", "mm_2", M),
            ("deburr", "mm_2", M),
            ("sort", "sm_2", M),
            ("pick_up_and_transport", "vgr_2", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("human_review", "hw_1", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("get_empty_bucket", "hbw_1", P),
            ("pick_up_and_transport", "vgr_1", M),
            ("store", "hbw_1", M),
        ],
        "WF_109": [
            ("unload", "hbw_2", M),
            ("pick_up_and_transport", "vgr_2", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("store_empty_bucket", "hbw_2", P),
            ("burn", "ov_1", M),
            ("temper", "ov_1", M),
            ("pick_up_and_transport", "wt_1", M),
            ("mill", "mm_1", M),
            ("deburr", "mm_1", M),
            ("transport", "sm_1", M),
            ("punch_ribbing", "pm_1", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("human_review", "hw_1", M),
            ("get_empty_bucket", "hbw_1", P),
            ("pick_up_and_transport", "vgr_1", M),
            ("store", "hbw_1", M),
        ],
        "WF_1106": [
            ("unload", "hbw_2", M),
            ("pick_up_and_transport", "vgr_2", M),
            ("burn", "ov_2", M),
            ("pick_up_and_transport", "wt_2", M),
            ("transport_from_to", "mm_2", M),
            ("transport", "sm_2", M),
            ("cylindrical_drill", "dm_2", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("human_review", "hw_1", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("get_empty_bucket", "hbw_1", P),
            ("pick_up_and_transport", "vgr_1", M),
            ("store", "hbw_1", M),
        ],
        "WF_1107": [
            ("unload", "hbw_2", M),
            ("pick_up_and_transport", "vgr_2", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("store_empty_bucket", "hbw_2", P),
            ("burn", "ov_1", M),
            ("pick_up_and_transport", "wt_1", M),
            ("drill", "mm_1", M),
            ("transport", "sm_1", M),
            ("punch_ribbing", "pm_1", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("human_review", "hw_1", M),
            ("pick_up_and_transport", "vgr_1", M),
            ("get_empty_bucket", "hbw_1", P),
            ("pick_up_and_transport", "vgr_1", M),
            ("store", "hbw_1", M),
        ],
    }
    return routes[variant]


# ---------------------------------------------------------------------------
# Service-time sampling
# ---------------------------------------------------------------------------

def _sample_service(rng, activity, resource, variant):
    if activity == "burn":
        return _BURN_PER_VARIANT.get(variant, 30.0)
    if activity == "pick_up_and_transport":
        if resource in ("vgr_1", "vgr_2"):
            key = "VGR"
        elif resource in ("wt_1", "wt_2"):
            key = "WT"
        else:
            key = f"{activity}@{resource}"
    elif activity in ("mill", "deburr", "drill"):
        key = activity
    elif activity in ("sort", "transport"):
        key = activity
    else:
        key = f"{activity}@{resource}"
    samples = _SVC_SAMPLES.get(key)
    if samples is None:
        return 20.0
    return float(rng.choice(samples))


# ---------------------------------------------------------------------------
# Main simulation
# ---------------------------------------------------------------------------

def run_single_replication(seed: int) -> pd.DataFrame:
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    capacities = RESOURCE_CAPACITIES

    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)

    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=cap)
                 for name, cap in capacities.items()}

    rows = []

    def _record(case_id, variant, activity, resource, case_arrival,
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

    def _do_step(case_id, variant, activity, resource, case_arrival):
        res = resources[resource]
        while True:
            queue_enter = env.now
            req = res.request()
            yield req
            start = env.now
            svc = _sample_service(rng, activity, resource, variant)
            yield env.timeout(svc)
            end = env.now
            res.release(req)
            if failures_enabled:
                fail_rate = _FAIL_RATES.get(activity, 0.0)
                failed = (rng.random() < fail_rate)
            else:
                failed = False
            state = "failure" if failed else "success"
            _record(case_id, variant, activity, resource, case_arrival,
                    queue_enter, start, end, state)
            if not failed:
                break

    def _case_process(case_id, variant, case_arrival):
        route = _route(variant)
        for activity, resource, is_parallel in route:
            if is_parallel:
                env.process(_do_step(case_id, variant, activity, resource,
                                     case_arrival))
            else:
                yield from _do_step(case_id, variant, activity, resource,
                                    case_arrival)

    variants = list(_BURN_PER_VARIANT.keys())

    def _arrival_process():
        # Phase 1: burst of 8 cases
        t = 0.0
        for i in range(8):
            variant = variants[i % len(variants)]
            case_id = f"case_{i}"
            env.process(_case_process(case_id, variant, t))
            gap = rng.exponential(1.0) / arrival_scale
            t += gap
        # Phase 2: steady-state arrivals
        case_idx = 8
        while True:
            gap = rng.exponential(227.5) / arrival_scale
            t += gap
            if t >= sim_time:
                break
            variant = variants[case_idx % len(variants)]
            case_id = f"case_{case_idx}"
            env.process(_case_process(case_id, variant, t))
            case_idx += 1

    env.process(_arrival_process())
    env.run(until=sim_time)

    df = pd.DataFrame(rows)
    if df.empty:
        df = pd.DataFrame(columns=["case_id", "variant", "activity", "resource",
                                   "case_arrival", "queue_enter",
                                   "time:timestamp", "operation_end_time",
                                   "lifecycle:state"])
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Events: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Completed (has store): {df[df['activity']=='store']['case_id'].nunique()}")
    print(f"Failures: {(df['lifecycle:state']=='failure').sum()}")
    print(df.head(10).to_string())
