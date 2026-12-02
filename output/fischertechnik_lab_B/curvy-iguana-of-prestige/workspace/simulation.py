"""
Discrete-event simulation of the manufacturing system.
Reproduces throughput, flow times, waiting, utilisation, routing and failures.
"""

import random
import numpy as np
import pandas as pd
import simpy

# ── Module-level knobs (read at call time) ──────────────────────────
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "wt_1": 1, "wt_2": 1,
    "ov_1": 1, "ov_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "pm_1": 1,
    "dm_2": 1,
    "hw_1": 1,
}

SIMULATION_TIME: float = 5944.0  # seconds (observed window)
ARRIVAL_RATE_SCALE: float = 1.0
FAILURES_ENABLED: bool = True

# ── Activity → resource mapping ─────────────────────────────────────
# Each activity maps to a list of possible resources.
# Single-element lists = fixed assignment; multi-element = pool.
ACTIVITY_RESOURCES = {
    "/hbw/unload": ["hbw_2"],
    "/hbw/store_empty_bucket": ["hbw_2", "hbw_1"],
    "/hbw/get_empty_bucket": ["hbw_1"],
    "/hbw/store": ["hbw_1"],
    "/vgr/pick_up_and_transport": ["vgr_1", "vgr_2"],
    "/wt/pick_up_and_transport": ["wt_1", "wt_2"],
    "/ov/burn": ["ov_1", "ov_2"],
    "/ov/temper": ["ov_1"],
    "/mm/mill": ["mm_1", "mm_2"],
    "/mm/deburr": ["mm_1", "mm_2"],
    "/mm/drill": ["mm_2"],
    "/mm/transport_from_to": ["mm_1", "mm_2"],
    "/sm/sort": ["sm_1", "sm_2"],
    "/sm/transport": ["sm_1", "sm_2"],
    "/pm/punch_gill": ["pm_1"],
    "/pm/punch_recesses": ["pm_1"],
    "/pm/punch_ribbing": ["pm_1"],
    "/dm/lower": ["dm_2"],
    "/dm/cylindrical_drill": ["dm_2"],
    "/hw/human_review": ["hw_1"],
}

# ── Service-time parameters (mean, std) per activity ────────────────
SERVICE_TIMES = {
    "/hbw/unload": (39.9, 5.7),
    "/hbw/store_empty_bucket": (36.9, 5.9),
    "/hbw/get_empty_bucket": (39.4, 5.1),
    "/hbw/store": (37.7, 2.8),
    "/vgr/pick_up_and_transport": (38.0, 11.0),
    "/wt/pick_up_and_transport": (27.0, 1.5),
    "/ov/burn": (33.0, 35.0),
    "/ov/temper": (52.7, 1.3),
    "/mm/mill": (7.5, 3.5),
    "/mm/deburr": (14.3, 0.6),
    "/mm/drill": (11.1, 5.5),
    "/mm/transport_from_to": (12.0, 5.2),
    "/sm/sort": (14.5, 9.5),
    "/sm/transport": (20.0, 8.0),
    "/pm/punch_gill": (27.8, 0.5),
    "/pm/punch_recesses": (23.3, 0.2),
    "/pm/punch_ribbing": (24.7, 3.7),
    "/dm/lower": (13.9, 0.1),
    "/dm/cylindrical_drill": (30.8, 2.7),
    "/hw/human_review": (16.7, 28.0),
}

# ── Failure rates per activity ──────────────────────────────────────
FAILURE_RATES = {
    "/hbw/unload": 0.053,
    "/hbw/store_empty_bucket": 0.054,
    "/vgr/pick_up_and_transport": 0.008,
    "/wt/pick_up_and_transport": 0.098,
}

# ── Retry delay (exponential, mean=15s) ─────────────────────────────
RETRY_DELAY_MEAN = 15.0

# ── IAT parameters (gamma distribution fitted to observed data) ─────
IAT_SHAPE = 0.17
IAT_LOC = 0.6
IAT_SCALE = 999.1

# ── Variant mix (from observed data, 34 valid cases) ────────────────
VARIANT_NAMES = ["WF_101", "WF_102", "WF_103", "WF_104", "WF_105",
                 "WF_108", "WF_109", "WF_1106", "WF_1107", "WF_106"]
VARIANT_PROBS = [6/38, 4/38, 5/38, 4/38, 4/38,
                 3/38, 4/38, 4/38, 2/38, 2/38]

# ── Routing per variant ─────────────────────────────────────────────
# Each variant has a canonical routing (required steps) and optional steps.
# Optional steps are probabilistic.

# Canonical routing (required steps for each variant)
CANONICAL_ROUTING = {
    "WF_101": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport", "/ov/burn", "/ov/temper",
        "/wt/pick_up_and_transport", "/mm/mill", "/mm/deburr", "/sm/sort",
        "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_102": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/wt/pick_up_and_transport", "/mm/drill", "/sm/transport", "/dm/lower",
        "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_103": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport", "/ov/burn",
    ],
    "WF_104": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/wt/pick_up_and_transport", "/mm/mill", "/sm/sort",
        "/vgr/pick_up_and_transport", "/vgr/pick_up_and_transport",
        "/wt/pick_up_and_transport", "/mm/deburr", "/sm/transport", "/pm/punch_gill",
        "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_105": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport", "/ov/burn",
        "/wt/pick_up_and_transport", "/mm/deburr", "/sm/sort",
    ],
    "WF_108": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/wt/pick_up_and_transport", "/mm/drill", "/mm/deburr", "/sm/sort",
        "/vgr/pick_up_and_transport", "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_109": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport", "/ov/burn", "/ov/temper",
        "/wt/pick_up_and_transport", "/mm/mill", "/mm/deburr", "/sm/transport",
        "/pm/punch_ribbing", "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_1106": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/ov/burn", "/wt/pick_up_and_transport",
        "/sm/transport", "/dm/cylindrical_drill",
        "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_1107": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport", "/ov/burn",
        "/wt/pick_up_and_transport",
        "/sm/transport",
        "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_106": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport", "/ov/burn", "/ov/temper",
        "/wt/pick_up_and_transport", "/mm/mill", "/mm/deburr", "/sm/transport",
        "/pm/punch_recesses", "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
}

# Optional steps per variant (inserted after specific positions)
# Format: (insert_after_step_index, activity, probability)
OPTIONAL_STEPS = {
    "WF_101": [
        (12, "/hbw/get_empty_bucket", 0.5),
        (13, "/vgr/pick_up_and_transport", 0.5),
        (14, "/vgr/pick_up_and_transport", 0.5),
        (15, "/hbw/store", 0.5),
    ],
    "WF_102": [
        (3, "/ov/burn", 0.25),
        (10, "/vgr/pick_up_and_transport", 0.25),
        (11, "/hbw/get_empty_bucket", 0.25),
        (12, "/vgr/pick_up_and_transport", 0.25),
        (13, "/hbw/store", 0.25),
    ],
    "WF_103": [
        (5, "/ov/temper", 0.2),
        (6, "/wt/pick_up_and_transport", 0.2),
        (7, "/mm/mill", 0.2),
        (8, "/mm/deburr", 0.2),
        (9, "/sm/transport", 0.2),
        (10, "/pm/punch_recesses", 0.2),
        (11, "/vgr/pick_up_and_transport", 0.2),
        (12, "/hw/human_review", 0.2),
    ],
    "WF_104": [
        (3, "/ov/burn", 0.25),
        (14, "/vgr/pick_up_and_transport", 0.25),
        (15, "/hbw/get_empty_bucket", 0.25),
        (16, "/vgr/pick_up_and_transport", 0.25),
        (17, "/hbw/store", 0.25),
    ],
    "WF_105": [
        (8, "/vgr/pick_up_and_transport", 0.25),
        (9, "/hw/human_review", 0.25),
        (10, "/vgr/pick_up_and_transport", 0.25),
        (11, "/hbw/get_empty_bucket", 0.25),
        (12, "/vgr/pick_up_and_transport", 0.25),
        (13, "/hbw/store", 0.25),
    ],
    "WF_108": [
        (3, "/ov/burn", 0.2),
        (10, "/hbw/get_empty_bucket", 0.2),
        (11, "/vgr/pick_up_and_transport", 0.2),
        (12, "/vgr/pick_up_and_transport", 0.2),
        (13, "/hbw/store", 0.2),
    ],
    "WF_109": [
        (13, "/hbw/get_empty_bucket", 0.2),
        (14, "/vgr/pick_up_and_transport", 0.2),
        (15, "/vgr/pick_up_and_transport", 0.2),
        (16, "/hbw/store", 0.2),
    ],
    "WF_1106": [
        (5, "/mm/deburr", 0.25),
        (6, "/mm/mill", 0.25),
        (7, "/mm/transport_from_to", 0.25),
        (10, "/hbw/get_empty_bucket", 0.25),
        (11, "/vgr/pick_up_and_transport", 0.25),
        (12, "/vgr/pick_up_and_transport", 0.25),
        (13, "/hbw/store", 0.25),
    ],
    "WF_1107": [
        (6, "/mm/transport_from_to", 0.5),
        (7, "/mm/mill", 0.5),
        (8, "/pm/punch_ribbing", 0.5),
        (9, "/pm/punch_recesses", 0.5),
        (11, "/hbw/get_empty_bucket", 1.0),
        (12, "/vgr/pick_up_and_transport", 1.0),
        (13, "/vgr/pick_up_and_transport", 1.0),
        (14, "/hbw/store", 1.0),
    ],
    "WF_106": [
        (13, "/hbw/get_empty_bucket", 1.0),
        (14, "/vgr/pick_up_and_transport", 1.0),
        (15, "/vgr/pick_up_and_transport", 1.0),
        (16, "/hbw/store", 1.0),
    ],
}


def _sample_service_time(activity):
    """Sample a service time for the given activity."""
    mean, std = SERVICE_TIMES[activity]
    t = np.random.normal(mean, std)
    return max(t, 1.0)  # minimum 1 second


def _sample_iat():
    """Sample an inter-arrival time."""
    # Read ARRIVAL_RATE_SCALE at call time
    scale = ARRIVAL_RATE_SCALE
    raw = np.random.gamma(IAT_SHAPE, IAT_SCALE) + IAT_LOC
    return max(raw / scale, 0.1)


def _get_resource(activity, resources):
    """Select a resource for the given activity."""
    possible = ACTIVITY_RESOURCES[activity]
    if len(possible) == 1:
        return possible[0]
    # For pool-based activities, select randomly
    return random.choice(possible)


def _should_fail(activity):
    """Determine if the activity should fail."""
    if not FAILURES_ENABLED:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return random.random() < rate


def _build_routing(variant):
    """Build the full routing for a variant, including optional steps."""
    base = list(CANONICAL_ROUTING[variant])
    opts = OPTIONAL_STEPS.get(variant, [])
    
    # Insert optional steps (process in reverse order to maintain indices)
    for idx, activity, prob in sorted(opts, key=lambda x: x[0], reverse=True):
        if random.random() < prob:
            base.insert(idx, activity)
    
    return base


def _process_step(env, case_id, variant, activity, resources, event_log):
    """Process a single step, handling failures and retries."""
    # Select resource
    resource_name = _get_resource(activity, resources)
    resource = resources[resource_name]
    
    # Sample service time
    service_time = _sample_service_time(activity)
    
    # Record queue entry time
    queue_enter = env.now
    
    # Request resource
    with resource.request() as req:
        yield req
        service_start = env.now
        
        # Check for failure
        failed = _should_fail(activity)
        
        # Service duration
        yield env.timeout(service_time)
        service_end = env.now
        
        # Record event
        event_log.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource_name,
            "case_arrival": 0,  # will be filled in by caller
            "queue_enter": queue_enter,
            "time:timestamp": service_start,
            "operation_end_time": service_end,
            "lifecycle:state": "failure" if failed else "success",
        })
        
        if failed:
            # Retry after delay
            retry_delay = np.random.exponential(RETRY_DELAY_MEAN)
            yield env.timeout(retry_delay)
            
            # Retry the same activity
            retry_service_time = _sample_service_time(activity)
            retry_queue_enter = env.now
            
            with resource.request() as req2:
                yield req2
                retry_start = env.now
                
                yield env.timeout(retry_service_time)
                retry_end = env.now
                
                event_log.append({
                    "case_id": case_id,
                    "variant": variant,
                    "activity": activity,
                    "resource": resource_name,
                    "case_arrival": 0,
                    "queue_enter": retry_queue_enter,
                    "time:timestamp": retry_start,
                    "operation_end_time": retry_end,
                    "lifecycle:state": "success",
                })


def _case_flow(env, case_id, variant, case_arrival, resources, event_log):
    """Process a case through its routing."""
    routing = _build_routing(variant)
    
    for activity in routing:
        yield _process_step(env, case_id, variant, activity, resources, event_log)
    
    # Fill in case_arrival for all events of this case
    for ev in event_log:
        if ev["case_id"] == case_id:
            ev["case_arrival"] = case_arrival


def _arrival_process(env, resources, event_log):
    """Generate cases according to the inter-arrival distribution."""
    case_counter = 0
    
    while True:
        # Sample variant
        variant = np.random.choice(VARIANT_NAMES, p=VARIANT_PROBS)
        
        case_id = f"case_{case_counter}"
        case_arrival = env.now
        
        # Start case processing
        env.process(_case_flow(env, case_id, variant, case_arrival, resources, event_log))
        
        case_counter += 1
        
        # Wait for next arrival
        iat = _sample_iat()
        yield env.timeout(iat)


def run_single_replication(seed):
    """Run a single replication of the simulation.
    
    Args:
        seed: Random seed for reproducibility.
    
    Returns:
        pandas.DataFrame with one row per executed attempt.
    """
    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    capacities = dict(RESOURCE_CAPACITIES)
    
    # Create environment
    env = simpy.Environment()
    
    # Create resources
    resources = {}
    for name, cap in capacities.items():
        resources[name] = simpy.Resource(env, capacity=cap)
    
    # Event log
    event_log = []
    
    # Start arrival process
    env.process(_arrival_process(env, resources, event_log))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Convert to DataFrame
    df = pd.DataFrame(event_log)
    
    # Ensure correct column order
    cols = ["case_id", "variant", "activity", "resource", "case_arrival",
            "queue_enter", "time:timestamp", "operation_end_time", "lifecycle:state"]
    df = df[cols]
    
    return df


if __name__ == "__main__":
    # Demo run
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Total cases: {df['case_id'].nunique()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Resources: {df['resource'].nunique()}")
    print(f"\nFirst 10 events:")
    print(df.head(10).to_string(index=False))
