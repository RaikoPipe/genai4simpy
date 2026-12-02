"""
Discrete-event simulation of the manufacturing system from event_log.csv.

System structure:
- Two production lines: Line 1 (ov_1, wt_1, mm_1, sm_1) and Line 2 (ov_2, wt_2, mm_2, sm_2)
- Shared resources: hbw_1, hbw_2, vgr_1, vgr_2, hw_1, dm_2, pm_1
- 9 product variants (WF_101..WF_1107) with different process flows
- All cases start at hbw_2 (/hbw/unload), then route to Line 1 or Line 2
- Failures cause cases to be scrapped (no retries)
- 5 failures observed: 3 on vgr_1, 2 on hbw_2
"""

import random
import numpy as np
import pandas as pd
import simpy

# Module-level knobs (read at call time inside run_single_replication)
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "ov_1": 1, "ov_2": 1,
    "wt_1": 1, "wt_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "hw_1": 1,
    "dm_2": 1,
    "pm_1": 1,
}

SIMULATION_TIME = 5226.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# Variant proportions (from observed case counts: 4,5,5,3,4,3,3,6,4 = 37 total)
VARIANT_NAMES = ["WF_101", "WF_102", "WF_103", "WF_104", "WF_105", "WF_108", "WF_109", "WF_1106", "WF_1107"]
VARIANT_PROPS = [4/37, 5/37, 5/37, 3/37, 4/37, 3/37, 3/37, 6/37, 4/37]

# Service time parameters (mean, std) per activity - from observed data
SERVICE_PARAMS = {
    "/hbw/unload": (36.18, 10.12),
    "/hbw/store_empty_bucket": (37.01, 3.70),
    "/hbw/get_empty_bucket": (38.38, 4.23),
    "/hbw/store": (37.20, 3.44),
    "/vgr/pick_up_and_transport": (36.37, 12.03),
    "/ov/burn": (30.45, 6.05),
    "/ov/temper": (51.72, 0.52),
    "/wt/pick_up_and_transport": (27.72, 1.69),
    "/mm/mill": (8.71, 4.45),
    "/mm/deburr": (17.05, 12.00),
    "/mm/drill": (13.71, 9.06),
    "/mm/transport_from_to": (12.35, 0.13),
    "/sm/sort": (11.78, 3.35),
    "/sm/transport": (18.92, 9.82),
    "/hw/human_review": (41.30, 53.08),
    "/dm/lower": (13.84, 0.01),
    "/dm/drill": (27.13, 10.93),
    "/dm/cylindrical_drill": (42.95, 5.48),
    "/pm/punch_gill": (26.56, 1.81),
    "/pm/punch_recesses": (23.75, 0.11),
    "/pm/punch_ribbing": (23.57, 0.32),
}

# Failure rates per activity (from observed: 5 failures / 379 events = 1.3%)
FAILURE_RATES = {
    "/hbw/unload": 2/37,
    "/vgr/pick_up_and_transport": 3/104,
}

# Process flows per variant
PROCESS_FLOWS = {
    "WF_101": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/mill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_102": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_2"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/drill", "mm_2"),
        ("/sm/transport", "sm_2"),
        ("/dm/lower", "dm_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_103": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/mill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/transport", "sm_1"),
        ("/pm/punch_recesses", "pm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_104": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_2"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/mill", "mm_2"),
        ("/sm/sort", "sm_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/transport", "sm_1"),
        ("/pm/punch_gill", "pm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
    ],
    "WF_105": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_108": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_2"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/drill", "mm_2"),
        ("/mm/deburr", "mm_2"),
        ("/sm/sort", "sm_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_109": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/mill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/transport", "sm_1"),
        ("/pm/punch_ribbing", "pm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_1106": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_2"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/drill", "mm_2"),
        ("/sm/transport", "sm_2"),
        ("/dm/drill", "dm_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_1107": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/sm/transport", "sm_1"),
        ("/pm/punch_gill", "pm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
}


def sample_service_time(activity, rng):
    """Sample service time from gamma distribution fitted to observed data."""
    mean, std = SERVICE_PARAMS[activity]
    if std < 0.01:
        return max(0.1, rng.normal(mean, 0.5))
    shape = (mean / std) ** 2
    scale = std ** 2 / mean
    return max(0.1, rng.gamma(shape, scale))


def should_fail(activity, rng):
    """Determine if an activity fails based on observed failure rates."""
    if not FAILURES_ENABLED:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return rng.random() < rate


def execute_step(env, case_id, variant, activity, resource, case_arrival, resources, event_log, rng):
    """Execute a single step: request resource, process, log result."""
    res = resources[resource]
    queue_enter = env.now

    with res.request() as req:
        yield req
        service_start = env.now
        duration = sample_service_time(activity, rng)
        yield env.timeout(duration)
        service_end = env.now

        failed = should_fail(activity, rng)
        state = "failure" if failed else "success"

        event_log.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource,
            "case_arrival": case_arrival,
            "queue_enter": queue_enter,
            "time:timestamp": service_start,
            "operation_end_time": service_end,
            "lifecycle:state": state,
        })

        return failed


def process_case(env, case_id, variant, case_arrival, resources, event_log, rng):
    """Process a single case through its workflow."""
    flow = PROCESS_FLOWS[variant]

    for activity, resource in flow:
        failed = yield execute_step(env, case_id, variant, activity, resource, case_arrival, resources, event_log, rng)
        if failed:
            break


def arrival_process(env, resources, event_log, rng):
    """Generate cases according to observed inter-arrival distribution."""
    case_idx = 0

    # First arrival at observed time
    yield env.timeout(3.5)

    while True:
        variant = rng.choice(VARIANT_NAMES, p=VARIANT_PROPS)
        case_id = f"case_{case_idx}"
        case_arrival = env.now

        env.process(process_case(env, case_id, variant, case_arrival, resources, event_log, rng))
        case_idx += 1

        # Next inter-arrival time
        iat = rng.gamma(2.28, 63.75) / ARRIVAL_RATE_SCALE
        yield env.timeout(iat)


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    random.seed(seed)
    np.random.seed(seed)

    sim_time = SIMULATION_TIME
    capacities = dict(RESOURCE_CAPACITIES)

    env = simpy.Environment()
    resources = {name: simpy.Resource(env, cap) for name, cap in capacities.items()}
    event_log = []

    rng = np.random.default_rng(seed)
    env.process(arrival_process(env, resources, event_log, rng))
    env.run(until=sim_time)

    return pd.DataFrame(event_log)


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variant distribution:")
    print(df.groupby("variant")["case_id"].nunique())
    print(f"Activity distribution:")
    print(df.groupby("activity")["case_id"].count())
    print(f"Failure rate: {(df['lifecycle:state'] == 'failure').mean():.3f}")
