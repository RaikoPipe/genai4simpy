"""
Discrete-Event Simulation of a manufacturing system with two production lines.

System structure:
- Two parallel tracks (Track 1: ov_1/mm_1/wt_1/sm_1, Track 2: ov_2/mm_2/wt_2/sm_2)
- Shared resources: hbw_1, hbw_2, hw_1, pm_1, vgr_1, vgr_2, dm_2
- 9 process variants (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107)
- Each variant has a fixed routing through a subset of activities
- Track assignment is determined by variant (Track 1 variants use ov_1/mm_1/wt_1/sm_1, etc.)
- WF_104 has a rework loop after human_review
- Failures can occur on any activity; failed cases are scrapped (no retry)

Arrival process:
- Initial burst of 9 cases at t=0 (initial WIP)
- Then Poisson arrivals with rate lambda
"""

import random
import numpy as np
import simpy
import pandas as pd

# ── Module-level knobs (read at call time) ──────────────────────────────────
RESOURCE_CAPACITIES = {
    "ov_1": 1, "ov_2": 1,
    "mm_1": 1, "mm_2": 1,
    "wt_1": 1, "wt_2": 1,
    "sm_1": 1, "sm_2": 1,
    "hbw_1": 1, "hbw_2": 1,
    "hw_1": 1,
    "pm_1": 1,
    "vgr_1": 1, "vgr_2": 1,
    "dm_2": 1,
}

SIMULATION_TIME = 5000.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ── Variant definitions ─────────────────────────────────────────────────────
# Each variant: (track, [list of (activity, resource) in order])
# Track 1: ov_1, mm_1, wt_1, sm_1
# Track 2: ov_2, mm_2, wt_2, sm_2
# Shared: hbw_1, hbw_2, hw_1, pm_1, vgr_1, vgr_2, dm_2

VARIANTS = {
    "WF_101": {
        "track": 1,
        "steps": [
            ("unload", "hbw_2"),
            ("pick_up_and_transport", "vgr_2"),
            ("store_empty_bucket", "hbw_2"),
            ("pick_up_and_transport", "vgr_1"),
            ("burn", "ov_1"),
            ("temper", "ov_1"),
            ("pick_up_and_transport", "wt_1"),
            ("mill", "mm_1"),
            ("deburr", "mm_1"),
            ("sort", "sm_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("human_review", "hw_1"),
            ("get_empty_bucket", "hbw_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("store", "hbw_1"),
        ],
    },
    "WF_102": {
        "track": 2,
        "steps": [
            ("unload", "hbw_2"),
            ("pick_up_and_transport", "vgr_2"),
            ("store_empty_bucket", "hbw_2"),
            ("burn", "ov_2"),
            ("pick_up_and_transport", "wt_2"),
            ("drill", "mm_2"),
            ("transport", "sm_2"),
            ("lower", "dm_2"),
            ("pick_up_and_transport", "vgr_1"),
            ("human_review", "hw_1"),
            ("get_empty_bucket", "hbw_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("store", "hbw_1"),
        ],
    },
    "WF_103": {
        "track": 1,
        "steps": [
            ("unload", "hbw_2"),
            ("pick_up_and_transport", "vgr_2"),
            ("store_empty_bucket", "hbw_2"),
            ("pick_up_and_transport", "vgr_1"),
            ("burn", "ov_1"),
            ("temper", "ov_1"),
            ("pick_up_and_transport", "wt_1"),
            ("mill", "mm_1"),
            ("deburr", "mm_1"),
            ("transport", "sm_1"),
            ("punch_recesses", "pm_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("human_review", "hw_1"),
            ("get_empty_bucket", "hbw_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("store", "hbw_1"),
        ],
    },
    "WF_104": {
        "track": 2,
        "steps": [
            ("unload", "hbw_2"),
            ("pick_up_and_transport", "vgr_2"),
            ("store_empty_bucket", "hbw_2"),
            ("burn", "ov_2"),
            ("pick_up_and_transport", "wt_2"),
            ("sort", "sm_2"),
            ("pick_up_and_transport", "vgr_2"),
            ("pick_up_and_transport", "vgr_1"),
            ("pick_up_and_transport", "wt_1"),
            ("deburr", "mm_1"),
            ("transport", "sm_1"),
            ("punch_gill", "pm_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("human_review", "hw_1"),
            # Rework loop: if review fails, go back to burn
            # ("pick_up_and_transport", "vgr_2"),
            # ("store_empty_bucket", "hbw_2"),
            # ("burn", "ov_2"),
            # ("pick_up_and_transport", "wt_2"),
            # ("mill", "mm_2"),
            # ("sort", "sm_2"),
            # ("pick_up_and_transport", "vgr_2"),
            # ("pick_up_and_transport", "vgr_1"),
            # ("pick_up_and_transport", "vgr_1"),
        ],
        "rework_steps": [
            ("pick_up_and_transport", "vgr_2"),
            ("store_empty_bucket", "hbw_2"),
            ("burn", "ov_2"),
            ("pick_up_and_transport", "wt_2"),
            ("mill", "mm_2"),
            ("sort", "sm_2"),
            ("pick_up_and_transport", "vgr_2"),
            ("pick_up_and_transport", "vgr_1"),
            ("pick_up_and_transport", "vgr_1"),
        ],
        "rework_prob": 0.3,  # probability of rework after human_review
    },
    "WF_105": {
        "track": 1,
        "steps": [
            ("unload", "hbw_2"),
            ("pick_up_and_transport", "vgr_2"),
            ("store_empty_bucket", "hbw_2"),
            ("pick_up_and_transport", "vgr_1"),
            ("burn", "ov_1"),
            ("pick_up_and_transport", "wt_1"),
            ("deburr", "mm_1"),
            ("sort", "sm_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("human_review", "hw_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("get_empty_bucket", "hbw_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("store", "hbw_1"),
        ],
    },
    "WF_108": {
        "track": 2,
        "steps": [
            ("unload", "hbw_2"),
            ("pick_up_and_transport", "vgr_2"),
            ("store_empty_bucket", "hbw_2"),
            ("burn", "ov_2"),
            ("pick_up_and_transport", "wt_2"),
            ("drill", "mm_2"),
            ("deburr", "mm_2"),
            ("sort", "sm_2"),
            ("pick_up_and_transport", "vgr_2"),
            ("pick_up_and_transport", "vgr_1"),
            ("human_review", "hw_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("get_empty_bucket", "hbw_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("store", "hbw_1"),
        ],
    },
    "WF_109": {
        "track": 1,
        "steps": [
            ("unload", "hbw_2"),
            ("pick_up_and_transport", "vgr_2"),
            ("store_empty_bucket", "hbw_2"),
            ("pick_up_and_transport", "vgr_1"),
            ("burn", "ov_1"),
            ("temper", "ov_1"),
            ("pick_up_and_transport", "wt_1"),
            ("mill", "mm_1"),
            ("deburr", "mm_1"),
            ("transport", "sm_1"),
            ("punch_ribbing", "pm_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("human_review", "hw_1"),
            ("get_empty_bucket", "hbw_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("store", "hbw_1"),
        ],
    },
    "WF_1106": {
        "track": 2,
        "steps": [
            ("unload", "hbw_2"),
            ("pick_up_and_transport", "vgr_2"),
            ("store_empty_bucket", "hbw_2"),
            ("burn", "ov_2"),
            ("pick_up_and_transport", "wt_2"),
            ("transport_from_to", "mm_2"),
            ("transport", "sm_2"),
            ("drill", "dm_2"),
            ("pick_up_and_transport", "vgr_1"),
            ("human_review", "hw_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("get_empty_bucket", "hbw_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("store", "hbw_1"),
        ],
    },
    "WF_1107": {
        "track": 1,
        "steps": [
            ("unload", "hbw_2"),
            ("pick_up_and_transport", "vgr_2"),
            ("store_empty_bucket", "hbw_2"),
            ("pick_up_and_transport", "vgr_1"),
            ("burn", "ov_1"),
            ("transport_from_to", "mm_1"),
            ("transport", "sm_1"),
            ("punch_gill", "pm_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("human_review", "hw_1"),
            ("get_empty_bucket", "hbw_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("pick_up_and_transport", "vgr_1"),
            ("store", "hbw_1"),
        ],
    },
}

# Variant mix (proportional to observed counts)
VARIANT_MIX = {
    "WF_1106": 6/37,
    "WF_102": 5/37,
    "WF_103": 5/37,
    "WF_101": 4/37,
    "WF_105": 4/37,
    "WF_1107": 4/37,
    "WF_104": 3/37,
    "WF_108": 3/37,
    "WF_109": 3/37,
}

# Service time parameters: (activity, resource) -> (mean, std)
# Derived from observed data
SERVICE_TIMES = {
    ("unload", "hbw_2"): (36.2, 10.1),
    ("pick_up_and_transport", "vgr_2"): (40.0, 4.2),
    ("store_empty_bucket", "hbw_2"): (37.0, 3.7),
    ("pick_up_and_transport", "vgr_1"): (34.5, 14.2),
    ("burn", "ov_1"): (27.3, 5.5),
    ("temper", "ov_1"): (51.7, 0.5),
    ("pick_up_and_transport", "wt_1"): (26.0, 0.1),
    ("mill", "mm_1"): (5.5, 0.5),
    ("deburr", "mm_1"): (18.1, 14.0),
    ("sort", "sm_1"): (12.5, 1.0),
    ("human_review", "hw_1"): (41.3, 53.1),
    ("get_empty_bucket", "hbw_1"): (38.4, 4.2),
    ("store", "hbw_1"): (37.2, 3.4),
    ("burn", "ov_2"): (32.9, 5.4),
    ("pick_up_and_transport", "wt_2"): (29.3, 0.1),
    ("drill", "mm_2"): (13.7, 9.1),
    ("transport", "sm_2"): (14.7, 0.3),
    ("lower", "dm_2"): (13.8, 0.0),
    ("transport", "sm_1"): (23.6, 13.0),
    ("punch_recesses", "pm_1"): (23.8, 0.1),
    ("punch_gill", "pm_1"): (26.6, 1.8),
    ("punch_ribbing", "pm_1"): (23.6, 0.3),
    ("deburr", "mm_2"): (14.2, 0.1),
    ("drill", "dm_2"): (27.1, 10.9),
    ("transport_from_to", "mm_2"): (12.3, 0.2),
    ("transport_from_to", "mm_1"): (12.4, 0.0),
    ("cylindrical_drill", "dm_2"): (43.0, 5.5),
}

# Failure rates per activity (from observed data: 5 failures / 379 attempts)
# Most failures are on unload and pick_up_and_transport
FAILURE_RATES = {
    "unload": 0.02,
    "pick_up_and_transport": 0.01,
    "burn": 0.005,
    "human_review": 0.01,
}
DEFAULT_FAILURE_RATE = 0.002

# Initial WIP: number of cases arriving at t=0
INITIAL_WIP = 9

# Batch arrival process after initial WIP:
# - Batches of cases arrive (batch size ~ 1 + Poisson(2), mean ~3)
# - Inter-batch gap ~ lognormal (median ~350s)
# - Overall rate ≈ 0.0068 cases/s (37 cases / 5400s observed)
BATCH_MEAN_SIZE = 3.0
INTER_BATCH_MEDIAN = 350.0  # seconds
# Overall rate target
TARGET_CASE_RATE = 0.0068  # cases per second


def _sample_service_time(activity, resource, rng):
    """Sample a service time from the fitted distribution."""
    key = (activity, resource)
    if key in SERVICE_TIMES:
        mean, std = SERVICE_TIMES[key]
        t = rng.lognormal(mean=np.log(max(mean, 1)), sigma=min(std / max(mean, 1), 1.0))
        return max(t, 0.1)
    # Default: exponential with mean 20s
    return max(rng.exponential(20.0), 0.1)


def _sample_failure(activity, rng, failures_enabled):
    """Sample whether an attempt fails."""
    if not failures_enabled:
        return False
    rate = FAILURE_RATES.get(activity, DEFAULT_FAILURE_RATE)
    return rng.random() < rate


def _pick_variant(rng):
    """Pick a variant according to the observed mix."""
    r = rng.random()
    cumulative = 0.0
    for variant, prob in VARIANT_MIX.items():
        cumulative += prob
        if r <= cumulative:
            return variant
    return list(VARIANT_MIX.keys())[-1]


def run_single_replication(seed: int) -> pd.DataFrame:
    """Run one replication of the simulation and return an event log DataFrame."""
    # Read knobs at call time
    capacities = dict(RESOURCE_CAPACITIES)
    sim_time = float(SIMULATION_TIME)
    arrival_scale = float(ARRIVAL_RATE_SCALE)
    failures_enabled = bool(FAILURES_ENABLED)

    # Seed RNGs
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)

    env = simpy.Environment()

    # Create resources
    resources = {name: simpy.Resource(env, capacity=cap) for name, cap in capacities.items()}

    # Event log
    events = []
    case_counter = [0]

    def execute_step(env, case_id, variant, activity, resource_name, case_arrival):
        """Execute a single step: request resource, service, record event."""
        resource = resources[resource_name]
        queue_enter = env.now

        with resource.request() as req:
            yield req
            service_start = env.now

            # Sample service time
            service_time = _sample_service_time(activity, resource_name, rng)

            # Check for failure
            failed = _sample_failure(activity, rng, failures_enabled)

            yield env.timeout(service_time)
            service_end = env.now

            events.append({
                "case_id": case_id,
                "variant": variant,
                "activity": activity,
                "resource": resource_name,
                "case_arrival": case_arrival,
                "queue_enter": queue_enter,
                "time:timestamp": service_start,
                "operation_end_time": service_end,
                "lifecycle:state": "failure" if failed else "success",
            })

        return failed

    def run_case(env, case_id, variant, case_arrival):
        """Run all steps for a case."""
        vdef = VARIANTS[variant]
        steps = list(vdef["steps"])

        for i, (activity, resource_name) in enumerate(steps):
            failed = yield from execute_step(env, case_id, variant, activity, resource_name, case_arrival)
            if failed:
                # Case is scrapped
                return

            # Check for rework loop (WF_104)
            if variant == "WF_104" and activity == "human_review":
                if rng.random() < vdef.get("rework_prob", 0.0):
                    # Execute rework steps
                    for r_act, r_res in vdef.get("rework_steps", []):
                        failed = yield from execute_step(env, case_id, variant, r_act, r_res, case_arrival)
                        if failed:
                            return

    def arrival_process(env):
        """Generate case arrivals: initial WIP burst + batch Poisson arrivals."""
        # Initial WIP burst
        for i in range(INITIAL_WIP):
            case_counter[0] += 1
            case_id = f"case_{case_counter[0]}"
            variant = _pick_variant(rng)
            case_arrival = env.now
            env.process(run_case(env, case_id, variant, case_arrival))
            # Small gap within the burst
            if i < INITIAL_WIP - 1:
                yield env.timeout(rng.uniform(0.5, 2.0) / arrival_scale)

        # Batch arrivals: inter-batch gap ~ lognormal, batch size ~ 1+Poisson
        # Overall rate = TARGET_CASE_RATE; batch rate = TARGET_CASE_RATE / BATCH_MEAN_SIZE
        batch_rate = TARGET_CASE_RATE * arrival_scale / BATCH_MEAN_SIZE
        # lognormal sigma so that median = INTER_BATCH_MEDIAN
        mu_gap = np.log(INTER_BATCH_MEDIAN)
        sigma_gap = 0.8
        while env.now < sim_time:
            gap = rng.lognormal(mu_gap, sigma_gap) / arrival_scale
            yield env.timeout(gap)
            if env.now >= sim_time:
                break
            # Batch size
            batch_size = max(1, int(rng.poisson(BATCH_MEAN_SIZE - 1)) + 1)
            for _ in range(batch_size):
                if env.now >= sim_time:
                    break
                case_counter[0] += 1
                case_id = f"case_{case_counter[0]}"
                variant = _pick_variant(rng)
                case_arrival = env.now
                env.process(run_case(env, case_id, variant, case_arrival))
                # Small gap within a batch
                yield env.timeout(rng.uniform(0.5, 1.5) / arrival_scale)

    env.process(arrival_process(env))
    env.run(until=sim_time)

    df = pd.DataFrame(events)
    if df.empty:
        df = pd.DataFrame(columns=[
            "case_id", "variant", "activity", "resource",
            "case_arrival", "queue_enter", "time:timestamp",
            "operation_end_time", "lifecycle:state",
        ])
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Events: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"Activities: {df['activity'].value_counts().to_dict()}")
    print(f"Failures: {(df['lifecycle:state']=='failure').sum()}")
    ft = df.groupby('case_id').apply(lambda g: g['operation_end_time'].max() - g['case_arrival'])
    print(f"Flow time: mean={ft.mean():.1f} std={ft.std():.1f}")
