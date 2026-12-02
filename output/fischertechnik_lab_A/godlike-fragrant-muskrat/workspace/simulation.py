"""
Discrete-event simulation of the manufacturing system from event_log.csv.

Structure:
- 9 product variants (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107)
- Each case follows a variant-specific routing with vgr transports between steps
- 15 resources with capacity 1 each
- Failures on specific activities (vgr, hbw/store_empty_bucket, hbw/unload)
- Service times drawn from empirical distributions fitted to observed data
"""

import random
import numpy as np
import pandas as pd
import simpy

# Module-level knobs (read at call time inside run_single_replication)
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "pm_1": 1,
    "sm_1": 1, "sm_2": 1,
    "mm_1": 1, "mm_2": 1,
    "ov_1": 1, "ov_2": 1,
    "dm_2": 1,
    "hw_1": 1,
    "wt_1": 1, "wt_2": 1,
    "vgr_1": 1, "vgr_2": 1,
}

SIMULATION_TIME = 3143.5  # seconds (observed time window)
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# Service time distributions: (mean, std) for each activity
# Fitted from observed data (using planned_operation_time as proxy)
SERVICE_TIMES = {
    "/hbw/get_empty_bucket": (299.88, 311.00),
    "/hbw/unload": (648.24, 411.25),
    "/hbw/store": (43.86, 4.78),
    "/hbw/store_empty_bucket": (47.81, 10.88),
    "/pm/punch_gill": (30.88, 10.0),
    "/pm/punch_recesses": (36.08, 12.22),
    "/pm/punch_ribbing": (41.19, 7.73),
    "/sm/sort": (54.47, 95.18),
    "/sm/transport": (23.27, 3.93),
    "/mm/mill": (16.06, 3.54),
    "/mm/drill": (20.84, 6.70),
    "/mm/deburr": (22.71, 4.14),
    "/mm/transport_from_to": (18.82, 0.23),
    "/ov/burn": (37.74, 6.82),
    "/ov/temper": (59.24, 1.93),
    "/dm/lower": (19.06, 1.79),
    "/dm/cylindrical_drill": (29.71, 0.62),
    "/hw/human_review": (19.34, 20.06),
    "/vgr/pick_up_and_transport": (73.62, 32.70),
    "/wt/pick_up_and_transport": (36.80, 2.65),
}

# Failure rates per activity (from observed data: 8 failures / 192 attempts)
# Failures observed on: vgr (6), hbw/store_empty_bucket (2), hbw/unload (1)
FAILURE_RATES = {
    "/vgr/pick_up_and_transport": 6/55,  # 6 failures out of 55 attempts
    "/hbw/store_empty_bucket": 2/15,     # 2 failures out of 15 attempts
    "/hbw/unload": 1/17,                  # 1 failure out of 17 attempts
}

# Variant routing definitions
# Each variant has a list of steps. Steps are (activity, resource).
# The routing is based on observed patterns.
VARIANT_ROUTING = {
    "WF_101": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/mm/mill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_102": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_2"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/drill", "mm_2"),
        ("/sm/transport", "sm_2"),
        ("/dm/lower", "dm_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
    ],
    "WF_104": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_2"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/mill", "mm_2"),
        ("/sm/sort", "sm_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/transport", "sm_1"),
        ("/pm/punch_gill", "pm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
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
        ("/hbw/get_empty_bucket", "hbw_1"),
    ],
    "WF_108": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
    ],
    "WF_1106": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/transport_from_to", "mm_2"),
        ("/sm/transport", "sm_2"),
        ("/dm/cylindrical_drill", "dm_2"),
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
        ("/mm/drill", "mm_1"),
        ("/sm/transport", "sm_1"),
        ("/pm/punch_ribbing", "pm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
    ],
}

# Variant mix (from observed data: 2 cases per variant)
VARIANT_MIX = list(VARIANT_ROUTING.keys())


def sample_service_time(activity):
    """Sample a service time for the given activity."""
    if activity in SERVICE_TIMES:
        mean, std = SERVICE_TIMES[activity]
        # Use lognormal distribution to ensure positive values
        if std == 0:
            return mean
        cv = std / mean if mean > 0 else 1
        if cv > 0.5:
            # Lognormal
            sigma = np.sqrt(np.log(1 + cv**2))
            mu = np.log(mean) - sigma**2 / 2
            return max(0.1, np.random.lognormal(mu, sigma))
        else:
            # Normal with truncation
            return max(0.1, np.random.normal(mean, std))
    return 10.0  # default


def should_fail(activity):
    """Check if the activity should fail."""
    if not FAILURES_ENABLED:
        return False
    if activity in FAILURE_RATES:
        return random.random() < FAILURE_RATES[activity]
    return False


def execute_step(env, case_id, variant, activity, resource_name, resource, event_log, case_arrival_time):
    """Execute a single step and log the event."""
    queue_enter = env.now
    with resource.request() as req:
        yield req
    service_start = env.now
    service_time = sample_service_time(activity)
    yield env.timeout(service_time)
    service_end = env.now
    
    # Check for failure
    failed = should_fail(activity)
    state = "failure" if failed else "success"
    
    event_log.append({
        "case_id": case_id,
        "variant": variant,
        "activity": activity,
        "resource": resource_name,
        "case_arrival": case_arrival_time,
        "queue_enter": queue_enter,
        "time:timestamp": service_start,
        "operation_end_time": service_end,
        "lifecycle:state": state,
    })
    
    return state


def run_case(env, case_id, variant, resources, event_log, case_arrival_time):
    """Run a single case through the system."""
    routing = VARIANT_ROUTING[variant]
    
    for activity, resource_name in routing:
        resource = resources[resource_name]
        state = yield from execute_step(env, case_id, variant, activity, resource_name, resource, event_log, case_arrival_time)
        # If failed, retry
        retries = 0
        while state == "failure" and retries < 3:
            retries += 1
            state = yield from execute_step(env, case_id, variant, activity, resource_name, resource, event_log, case_arrival_time)


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    # Read knobs at call time
    global RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED
    
    random.seed(seed)
    np.random.seed(seed)
    
    env = simpy.Environment()
    
    # Create resources
    resources = {name: simpy.Resource(env, capacity=cap) for name, cap in RESOURCE_CAPACITIES.items()}
    
    event_log = []
    
    # Generate cases
    # Observed: 18 cases over ~3143 seconds
    # Arrival pattern: roughly uniform with some clustering
    n_cases = 18
    inter_arrival_mean = SIMULATION_TIME / n_cases
    
    # Generate arrival times
    arrival_times = []
    t = 0
    for i in range(n_cases):
        arrival_times.append(t)
        if i < n_cases - 1:
            # Use exponential inter-arrival times scaled by ARRIVAL_RATE_SCALE
            gap = np.random.exponential(inter_arrival_mean) / ARRIVAL_RATE_SCALE
            t += gap
    
    # Assign variants (observed: 2 cases per variant)
    variants = []
    for v in VARIANT_MIX:
        variants.extend([v, v])
    random.shuffle(variants)
    
    # Schedule cases
    for i, (arrival_time, variant) in enumerate(zip(arrival_times, variants)):
        case_id = f"case_{i}"
        env.process(run_case(env, case_id, variant, resources, event_log, arrival_time))
    
    # Run simulation
    env.run(until=SIMULATION_TIME)
    
    return pd.DataFrame(event_log)


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Resources: {df['resource'].nunique()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print()
    print("Activity distribution:")
    print(df.groupby('activity')['case_id'].nunique().sort_index())
    print()
    print("Resource distribution:")
    print(df.groupby('resource')['case_id'].nunique().sort_index())
