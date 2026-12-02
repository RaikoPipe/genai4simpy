"""
Discrete-event simulation of the manufacturing system.
"""
import random
import numpy as np
import pandas as pd
import simpy

# Module-level knobs (read at call time inside run_single_replication)
RESOURCE_CAPACITIES = {
    "hbw_2": 1, "vgr_2": 1, "vgr_1": 1, "ov_1": 1, "mm_1": 1,
    "wt_2": 1, "sm_1": 1, "mm_2": 1, "sm_2": 1, "dm_2": 1,
    "hw_1": 1, "hbw_1": 1, "ov_2": 1, "wt_1": 1, "pm_1": 1,
}
SIMULATION_TIME: float = 3200.0
ARRIVAL_RATE_SCALE: float = 1.0
FAILURES_ENABLED: bool = True

# Variant routing: variant -> list of (activity, resource)
VARIANT_ROUTING = {
    "WF_101": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/mm/mill", "mm_1"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/deburr", "mm_2"),
        ("/sm/sort", "sm_1"),
        ("/sm/transport", "sm_2"),
        ("/dm/lower", "dm_2"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_102": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/mm/mill", "mm_1"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/deburr", "mm_2"),
        ("/sm/sort", "sm_1"),
        ("/sm/transport", "sm_2"),
        ("/dm/lower", "dm_2"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_103": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/mm/mill", "mm_1"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/deburr", "mm_2"),
        ("/sm/sort", "sm_1"),
        ("/sm/transport", "sm_2"),
        ("/dm/lower", "dm_2"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_104": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/mm/mill", "mm_1"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/deburr", "mm_2"),
        ("/sm/sort", "sm_1"),
        ("/sm/transport", "sm_2"),
        ("/dm/lower", "dm_2"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_105": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/mm/mill", "mm_1"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/deburr", "mm_2"),
        ("/sm/sort", "sm_1"),
        ("/sm/transport", "sm_2"),
        ("/dm/lower", "dm_2"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_108": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/mm/mill", "mm_1"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/deburr", "mm_2"),
        ("/sm/sort", "sm_1"),
        ("/sm/transport", "sm_2"),
        ("/dm/lower", "dm_2"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_109": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/mm/mill", "mm_1"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/deburr", "mm_2"),
        ("/sm/sort", "sm_1"),
        ("/sm/transport", "sm_2"),
        ("/dm/lower", "dm_2"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_1106": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/mm/mill", "mm_1"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/deburr", "mm_2"),
        ("/sm/sort", "sm_1"),
        ("/sm/transport", "sm_2"),
        ("/dm/lower", "dm_2"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_1107": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/mm/mill", "mm_1"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/deburr", "mm_2"),
        ("/sm/sort", "sm_1"),
        ("/sm/transport", "sm_2"),
        ("/dm/lower", "dm_2"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
}

# Service time distributions: activity -> (dist_type, params)
# dist_type: "lognorm" -> params = (shape, scale)
# dist_type: "const" -> params = (value,)
SERVICE_TIME_DIST = {
    "/hbw/unload": ("lognorm", (1.844, 24.6)),
    "/vgr/pick_up_and_transport": ("lognorm", (0.361, 38.1)),
    "/hbw/store_empty_bucket": ("lognorm", (0.155, 40.6)),
    "/ov/burn": ("lognorm", (0.216, 29.5)),
    "/ov/temper": ("lognorm", (0.001, 51.5)),
    "/mm/mill": ("lognorm", (0.387, 6.1)),
    "/wt/pick_up_and_transport": ("lognorm", (0.054, 27.3)),
    "/mm/deburr": ("lognorm", (0.023, 14.5)),
    "/sm/sort": ("lognorm", (1.180, 18.2)),
    "/sm/transport": ("lognorm", (0.163, 17.3)),
    "/dm/lower": ("lognorm", (0.009, 14.0)),
    "/hw/human_review": ("lognorm", (1.425, 5.5)),
    "/hbw/get_empty_bucket": ("lognorm", (0.123, 36.8)),
    "/hbw/store": ("lognorm", (0.084, 37.9)),
    "/dm/cylindrical_drill": ("lognorm", (0.085, 23.9)),
    "/mm/drill": ("lognorm", (0.527, 12.9)),
    "/mm/transport_from_to": ("lognorm", (0.021, 12.9)),
    "/pm/punch_recesses": ("lognorm", (0.008, 23.6)),
    "/pm/punch_gill": ("const", (27.5,)),
    "/pm/punch_ribbing": ("lognorm", (0.141, 27.1)),
}

# Failure rates per activity (from observed data)
FAILURE_RATES = {
    "/hbw/unload": 0.0,
    "/vgr/pick_up_and_transport": 0.0,
    "/hbw/store_empty_bucket": 0.0,
    "/ov/burn": 0.0,
    "/ov/temper": 0.0,
    "/mm/mill": 0.0,
    "/wt/pick_up_and_transport": 0.0,
    "/mm/deburr": 0.0,
    "/sm/sort": 0.0,
    "/sm/transport": 0.0,
    "/dm/lower": 0.0,
    "/hw/human_review": 0.0,
    "/hbw/get_empty_bucket": 0.0,
    "/hbw/store": 0.0,
    "/dm/cylindrical_drill": 0.0,
    "/mm/drill": 0.0,
    "/mm/transport_from_to": 0.0,
    "/pm/punch_recesses": 0.0,
    "/pm/punch_gill": 0.0,
    "/pm/punch_ribbing": 0.0,
}

# Inter-arrival times from observed data
# First 8 cases arrive in a burst, then steady-state
INTER_ARRIVAL_TIMES = [
    148.3, 244.8, 246.9, 90.7, 130.9, 126.3, 139.8, 128.8,  # burst
    500.8, 143.8, 204.5, 132.1, 146.3, 126.3, 495.4, 132.8,  # steady-state
]

# Variant sequence (cycling through variants)
VARIANT_SEQUENCE = [
    "WF_101", "WF_102", "WF_103", "WF_104", "WF_105",
    "WF_108", "WF_109", "WF_1106", "WF_1107",
]


def sample_service_time(activity, rng):
    """Sample service time for an activity."""
    if activity not in SERVICE_TIME_DIST:
        return 10.0  # default
    dist_type, params = SERVICE_TIME_DIST[activity]
    if dist_type == "lognorm":
        shape, scale = params
        return rng.lognormal(mean=np.log(scale), sigma=shape)
    elif dist_type == "const":
        return params[0]
    return 10.0


def should_fail(activity, rng):
    """Determine if an activity should fail."""
    if not FAILURES_ENABLED:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return rng.random() < rate


def execute_step(env, resource, resource_name, activity, case_id, variant, event_log, rng):
    """Execute a single step with possible failure and retry."""
    queue_enter = env.now
    with resource.request() as req:
        yield req
        service_start = env.now
        service_time = sample_service_time(activity, rng)
        yield env.timeout(service_time)
        service_end = env.now
        
        # Check for failure
        failed = should_fail(activity, rng)
        state = "failure" if failed else "success"
        
        event_log.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource_name,
            "case_arrival": 0,  # will be filled in by caller
            "queue_enter": queue_enter,
            "time:timestamp": service_start,
            "operation_end_time": service_end,
            "lifecycle:state": state,
        })
        
        if failed:
            # Retry (resource is released by context manager exit)
            yield from execute_step(env, resource, resource_name, activity, case_id, variant, event_log, rng)


def process_case(env, resources, case_id, variant, case_arrival, event_log, rng):
    """Process a single case through its routing."""
    routing = VARIANT_ROUTING[variant]
    for activity, resource_name in routing:
        resource = resources[resource_name]
        yield from execute_step(env, resource, resource_name, activity, case_id, variant, event_log, rng)


def arrival_process(env, resources, event_log, rng):
    """Generate cases according to the observed arrival pattern."""
    case_num = 0
    
    while True:
        # Determine variant
        variant = VARIANT_SEQUENCE[case_num % len(VARIANT_SEQUENCE)]
        case_id = f"case_{case_num + 1}"
        
        # Record arrival
        case_arrival = env.now
        
        # Start processing this case
        env.process(process_case(env, resources, case_id, variant, case_arrival, event_log, rng))
        
        # Update event log with case_arrival
        for row in event_log:
            if row["case_id"] == case_id and row["case_arrival"] == 0:
                row["case_arrival"] = case_arrival
        
        case_num += 1
        
        # Wait for next arrival
        if case_num <= len(INTER_ARRIVAL_TIMES):
            gap = INTER_ARRIVAL_TIMES[case_num - 1] / ARRIVAL_RATE_SCALE
        else:
            # Steady-state: sample from observed inter-arrival distribution
            gap = rng.uniform(100, 200) / ARRIVAL_RATE_SCALE
        
        yield env.timeout(gap)


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    
    # Create environment and resources
    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=cap) for name, cap in RESOURCE_CAPACITIES.items()}
    
    # Event log
    event_log = []
    
    # Start arrival process
    env.process(arrival_process(env, resources, event_log, rng))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Return event log as DataFrame
    return pd.DataFrame(event_log)


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variant mix:")
    print(df.groupby('variant')['case_id'].nunique().to_string())
    print(f"\nFlow times:")
    case_flow = []
    for case in df['case_id'].unique():
        case_events = df[df['case_id'] == case]
        case_start = case_events['case_arrival'].min()
        case_end = case_events['operation_end_time'].max()
        case_flow.append(case_end - case_start)
    print(f"  mean={np.mean(case_flow):.1f}, std={np.std(case_flow):.1f}")
    print(f"\nActivity durations (mean):")
    df['service_time'] = df['operation_end_time'] - df['time:timestamp']
    print(df.groupby('activity')['service_time'].mean().to_string())
    print(f"\nFailure events: {len(df[df['lifecycle:state'] == 'failure'])}")
    print(f"Failure rate: {len(df[df['lifecycle:state'] == 'failure']) / len(df):.3f}")
