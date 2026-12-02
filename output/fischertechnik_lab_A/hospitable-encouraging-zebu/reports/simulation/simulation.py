"""
Discrete-Event Simulation of a two-floor manufacturing system.

The system has 15 resources (all capacity 1) across two floors:
  Floor 1: hbw_1, hw_1, mm_1, ov_1, pm_1, sm_1, vgr_1, wt_1
  Floor 2: dm_2, hbw_2, mm_2, ov_2, sm_2, vgr_2, wt_2

Cases (workpieces) arrive in bursts, follow variant-specific routing
through a sequence of activities (some in parallel), and may experience
failures (soft failures - the step runs but is flagged at completion).

Bucket operations (store_empty_bucket, get_empty_bucket) are housekeeping
steps that run in parallel with adjacent main-flow steps.
"""

import random
import numpy as np
import pandas as pd
import simpy

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time by run_single_replication)
# ---------------------------------------------------------------------------
RESOURCE_CAPACITIES = {
    "dm_2": 1, "hbw_1": 1, "hbw_2": 1, "hw_1": 1,
    "mm_1": 1, "mm_2": 1, "ov_1": 1, "ov_2": 1,
    "pm_1": 1, "sm_1": 1, "sm_2": 1, "vgr_1": 1,
    "vgr_2": 1, "wt_1": 1, "wt_2": 1,
}

SIMULATION_TIME = 3183.2  # seconds (observation window from the log)
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ---------------------------------------------------------------------------
# Service-time distributions: (activity, resource) -> (dist, params)
# Fitted from the event log.
# ---------------------------------------------------------------------------
SERVICE_FITS = {
    ("burn", "ov_1"): ("normal", [27.2, 5.7]),
    ("burn", "ov_2"): ("normal", [34.8, 5.7]),
    ("cylindrical_drill", "dm_2"): ("const", [24.0]),
    ("deburr", "mm_1"): ("normal", [14.5, 0.4]),
    ("deburr", "mm_2"): ("const", [14.2]),
    ("drill", "mm_1"): ("const", [20.9]),
    ("drill", "mm_2"): ("normal", [12.3, 6.1]),
    ("get_empty_bucket", "hbw_1"): ("lognormal", [0.123, 36.8]),
    ("human_review", "hw_1"): ("lognormal", [1.425, 5.547]),
    ("lower", "dm_2"): ("const", [14.0]),
    ("mill", "mm_1"): ("normal", [5.1, 0.1]),
    ("mill", "mm_2"): ("const", [14.4]),
    ("pick_up_and_transport", "vgr_1"): ("normal", [40.2, 16.2]),
    ("pick_up_and_transport", "vgr_2"): ("normal", [40.8, 3.7]),
    ("pick_up_and_transport", "wt_1"): ("normal", [26.1, 0.5]),
    ("pick_up_and_transport", "wt_2"): ("normal", [29.1, 0.6]),
    ("punch_gill", "pm_1"): ("const", [27.5]),
    ("punch_recesses", "pm_1"): ("const", [23.6]),
    ("punch_ribbing", "pm_1"): ("const", [27.4]),
    ("sort", "sm_1"): ("normal", [11.7, 2.3]),
    ("sort", "sm_2"): ("const", [127.0]),
    ("store_empty_bucket", "hbw_2"): ("lognormal", [0.155, 40.6]),
    ("store", "hbw_1"): ("normal", [38.0, 4.0]),
    ("temper", "ov_1"): ("normal", [51.5, 1.0]),
    ("transport_from_to", "mm_2"): ("const", [12.9]),
    ("transport", "sm_1"): ("normal", [19.9, 1.4]),
    ("transport", "sm_2"): ("normal", [14.5, 0.3]),
    ("unload", "hbw_2"): ("normal", [37.0, 11.1]),
}

# ---------------------------------------------------------------------------
# Failure rates: (activity, resource) -> probability of failure
# From the log: 8 failures out of ~100 attempts.
# ---------------------------------------------------------------------------
FAILURE_RATES = {
    ("pick_up_and_transport", "vgr_1"): 0.07,
    ("store_empty_bucket", "hbw_2"): 0.13,
    ("unload", "hbw_2"): 0.06,
}

# ---------------------------------------------------------------------------
# Routing per variant: list of stages.
# Each stage is a list of (activity, resource) tuples.
# Steps in the same stage run in parallel.
# The case proceeds through stages sequentially.
# ---------------------------------------------------------------------------
ROUTING = {
    "WF_101": [
        [("unload", "hbw_2")],
        [("pick_up_and_transport", "vgr_2")],
        [("store_empty_bucket", "hbw_2"), ("pick_up_and_transport", "vgr_1")],
        [("burn", "ov_1")],
        [("temper", "ov_1")],
        [("pick_up_and_transport", "wt_1")],  # optional
        [("mill", "mm_1")],
        [("deburr", "mm_1")],
        [("sort", "sm_1")],
        [("pick_up_and_transport", "vgr_1")],
        [("human_review", "hw_1")],
        [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")],
        [("pick_up_and_transport", "vgr_1")],
        [("store", "hbw_1")],
    ],
    "WF_102": [
        [("unload", "hbw_2")],
        [("pick_up_and_transport", "vgr_2")],
        [("store_empty_bucket", "hbw_2")],
        [("burn", "ov_2")],  # optional
        [("pick_up_and_transport", "wt_2")],
        [("drill", "mm_2")],
        [("transport", "sm_2")],
        [("lower", "dm_2")],
        [("pick_up_and_transport", "vgr_1")],
        [("human_review", "hw_1")],
        [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")],
        [("pick_up_and_transport", "vgr_1")],
        [("store", "hbw_1")],
    ],
    "WF_103": [
        [("unload", "hbw_2")],
        [("pick_up_and_transport", "vgr_2")],
        [("store_empty_bucket", "hbw_2"), ("pick_up_and_transport", "vgr_1")],
        [("burn", "ov_1")],
        [("temper", "ov_1")],
        [("pick_up_and_transport", "wt_1")],
        [("mill", "mm_1")],
        [("deburr", "mm_1")],
        [("transport", "sm_1")],
        [("punch_recesses", "pm_1")],
        [("pick_up_and_transport", "vgr_1")],
        [("human_review", "hw_1")],
        [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")],
    ],
    "WF_104": [
        [("unload", "hbw_2")],  # optional
        [("pick_up_and_transport", "vgr_2")],
        [("store_empty_bucket", "hbw_2"), ("burn", "ov_2")],
        [("pick_up_and_transport", "wt_2")],
        [("mill", "mm_2")],
        [("sort", "sm_2")],
        [("pick_up_and_transport", "vgr_2")],
        [("pick_up_and_transport", "vgr_1")],
        [("pick_up_and_transport", "wt_1")],
        [("deburr", "mm_1")],
        [("transport", "sm_1")],
        [("punch_gill", "pm_1")],
        [("pick_up_and_transport", "vgr_1")],
        [("human_review", "hw_1")],
        [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")],
    ],
    "WF_105": [
        [("unload", "hbw_2")],
        [("pick_up_and_transport", "vgr_2")],
        [("store_empty_bucket", "hbw_2"), ("pick_up_and_transport", "vgr_1")],
        [("burn", "ov_1")],
        [("pick_up_and_transport", "wt_1")],
        [("deburr", "mm_1")],
        [("sort", "sm_1")],
        [("pick_up_and_transport", "vgr_1")],
        [("human_review", "hw_1")],
        [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")],
    ],
    "WF_108": [
        [("unload", "hbw_2")],
        [("pick_up_and_transport", "vgr_2")],
        [("store_empty_bucket", "hbw_2"), ("burn", "ov_2")],
        [("pick_up_and_transport", "wt_2")],
        [("drill", "mm_2")],
        [("deburr", "mm_2")],
        [("sort", "sm_2")],
        [("pick_up_and_transport", "vgr_2")],
        [("pick_up_and_transport", "vgr_1")],
        [("human_review", "hw_1")],
        [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")],
    ],
    "WF_109": [
        [("unload", "hbw_2")],
        [("pick_up_and_transport", "vgr_2")],
        [("store_empty_bucket", "hbw_2"), ("pick_up_and_transport", "vgr_1")],
        [("burn", "ov_1")],
        [("temper", "ov_1")],
        [("pick_up_and_transport", "wt_1")],
        [("mill", "mm_1")],
        [("deburr", "mm_1")],
        [("transport", "sm_1")],
        [("punch_ribbing", "pm_1")],
        [("pick_up_and_transport", "vgr_1")],
        [("human_review", "hw_1")],
        [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")],
    ],
    "WF_1106": [
        [("unload", "hbw_2")],
        [("pick_up_and_transport", "vgr_2")],
        [("store_empty_bucket", "hbw_2")],
        [("burn", "ov_2")],  # optional
        [("pick_up_and_transport", "wt_2")],
        [("transport_from_to", "mm_2")],
        [("transport", "sm_2")],
        [("cylindrical_drill", "dm_2")],
        [("pick_up_and_transport", "vgr_1")],
        [("human_review", "hw_1")],
        [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")],
        [("pick_up_and_transport", "vgr_1")],
        [("store", "hbw_1")],
    ],
    "WF_1107": [
        [("unload", "hbw_2")],
        [("pick_up_and_transport", "vgr_2")],
        [("store_empty_bucket", "hbw_2"), ("pick_up_and_transport", "vgr_1")],
        [("burn", "ov_1")],
        [("pick_up_and_transport", "wt_1")],
        [("drill", "mm_1")],
        [("transport", "sm_1")],
        [("punch_ribbing", "pm_1")],
        [("pick_up_and_transport", "vgr_1")],
        [("human_review", "hw_1")],
        [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")],
    ],
}

# Optional steps: (variant, stage_index) -> probability of inclusion
OPTIONAL_STEPS = {
    ("WF_101", 5): 0.5,   # wt_1
    ("WF_102", 3): 0.5,   # burn@ov_2
    ("WF_104", 0): 0.5,   # unload
    ("WF_1106", 3): 0.5,  # burn@ov_2
}

# ---------------------------------------------------------------------------
# Variant mix (from the log: 18 cases)
# WF_101: 2, WF_102: 2, WF_103: 2, WF_104: 2, WF_105: 2,
# WF_108: 2, WF_109: 2, WF_1106: 2, WF_1107: 2
# ---------------------------------------------------------------------------
VARIANTS = list(ROUTING.keys())
VARIANT_PROBS = [1.0 / len(VARIANTS)] * len(VARIANTS)

# ---------------------------------------------------------------------------
# Arrival process
# From the log: 8 initial WIP cases (arriving in first ~7s) + 10 new cases
# arriving in bursts over the remaining ~3176s.
# Mean inter-arrival for new cases: ~182s (highly variable).
# ---------------------------------------------------------------------------
N_INITIAL_WIP = 8
INITIAL_WIP_SPREAD = 7.0  # seconds
NEW_CASE_MEAN_IAT = 182.0  # seconds (mean inter-arrival for new cases)
NEW_CASE_IAT_DIST = "exponential"  # exponential distribution for IAT


def sample_service_time(activity, resource, rng):
    """Sample a service time from the fitted distribution."""
    if (activity, resource) not in SERVICE_FITS:
        return 10.0  # default
    dist, params = SERVICE_FITS[(activity, resource)]
    if dist == "const":
        return max(0.1, params[0])
    elif dist == "normal":
        mean, std = params
        return max(0.1, rng.normal(mean, std))
    elif dist == "lognormal":
        sigma, mu = params
        return max(0.1, rng.lognormal(mu, sigma))
    else:
        return 10.0


def run_single_replication(seed: int) -> pd.DataFrame:
    """Run one replication of the simulation and return an event log DataFrame."""
    # Read knobs at call time
    capacities = dict(RESOURCE_CAPACITIES)
    sim_time = float(SIMULATION_TIME)
    rate_scale = float(ARRIVAL_RATE_SCALE) if ARRIVAL_RATE_SCALE > 0 else 1.0
    failures_enabled = bool(FAILURES_ENABLED)

    # Seed RNGs
    random.seed(seed)
    rng = np.random.default_rng(seed)

    env = simpy.Environment()

    # Create resources
    resources = {name: simpy.Resource(env, capacity=cap) for name, cap in capacities.items()}

    # Event log storage
    events = []
    case_counter = [0]

    def log_event(case_id, variant, activity, resource, case_arrival,
                  queue_enter, start, end, state):
        events.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource,
            "case_arrival": case_arrival,
            "queue_enter": queue_enter,
            "time:timestamp": start,
            "operation_end_time": end,
            "lifecycle:state": state,
        })

    def run_step(env, case_id, variant, activity, resource, case_arrival):
        """Run a single step: request resource, serve, log event."""
        res = resources[resource]
        queue_enter = env.now
        req = res.request()
        yield env.timeout(0)  # ensure queue_enter is set before request
        yield req
        start = env.now

        # Sample service time
        duration = sample_service_time(activity, resource, rng)

        # Determine if this step fails
        fail = False
        if failures_enabled and (activity, resource) in FAILURE_RATES:
            fail = rng.random() < FAILURE_RATES[(activity, resource)]

        yield env.timeout(duration)
        end = env.now
        res.release(req)

        state = "failure" if fail else "success"
        log_event(case_id, variant, activity, resource, case_arrival,
                  queue_enter, start, end, state)

    def run_stage(env, case_id, variant, stage, case_arrival):
        """Run a stage (possibly parallel steps)."""
        if len(stage) == 1:
            act, res = stage[0]
            yield from run_step(env, case_id, variant, act, res, case_arrival)
        else:
            # Parallel steps: run all concurrently
            procs = [env.process(run_step(env, case_id, variant, act, res, case_arrival))
                     for act, res in stage]
            yield env.timeout(0)
            # Wait for all to complete
            for p in procs:
                # simpy doesn't have a direct "wait for process" - use a barrier
                pass
            # Actually, we need to wait for all processes to finish.
            # Use a simple approach: yield until all are done.
            while any(not p.done for p in procs):
                yield env.timeout(0.1)

    def run_case(env, case_id, variant, case_arrival):
        """Run a complete case through its routing."""
        stages = ROUTING[variant]
        for i, stage in enumerate(stages):
            # Check if this is an optional step
            if (variant, i) in OPTIONAL_STEPS:
                if rng.random() > OPTIONAL_STEPS[(variant, i)]:
                    continue
            yield from run_stage(env, case_id, variant, stage, case_arrival)

    def arrival_process():
        """Generate case arrivals."""
        # Initial WIP: 8 cases arriving in the first ~7s
        for i in range(N_INITIAL_WIP):
            t = rng.uniform(0, INITIAL_WIP_SPREAD) / rate_scale
            yield env.timeout(max(0, t - env.now))
            case_counter[0] += 1
            case_id = f"case_{case_counter[0]}"
            variant = VARIANTS[int(rng.choice(len(VARIANTS), p=VARIANT_PROBS))]
            env.process(run_case(env, case_id, variant, env.now))

        # New cases: bursty arrivals
        while True:
            iat = rng.exponential(NEW_CASE_MEAN_IAT) / rate_scale
            yield env.timeout(iat)
            if env.now >= sim_time:
                break
            case_counter[0] += 1
            case_id = f"case_{case_counter[0]}"
            variant = VARIANTS[int(rng.choice(len(VARIANTS), p=VARIANT_PROBS))]
            env.process(run_case(env, case_id, variant, env.now))

    env.process(arrival_process())
    env.run(until=sim_time)

    df = pd.DataFrame(events)
    if not df.empty:
        df = df.sort_values(["case_arrival", "time:timestamp"]).reset_index(drop=True)
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Events: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(df.head(10).to_string())
