"""
Discrete-event simulation of the manufacturing system from the event log.

The model reproduces:
- Case arrival process (burst + steady-state)
- Routing per variant (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107)
- Resource pools and capacities
- Service-time distributions (empirical from observed data)
- Failures and retries
- Queue discipline (FIFO)
"""

import random
import numpy as np
import pandas as pd
import simpy

# =============================================================================
# Module-level knobs (read at call time inside run_single_replication)
# =============================================================================

RESOURCE_CAPACITIES = {
    "hbw_1": 1,
    "hbw_2": 1,
    "vgr_1": 1,
    "vgr_2": 1,
    "ov_1": 1,
    "ov_2": 1,
    "mm_1": 1,
    "mm_2": 1,
    "sm_1": 1,
    "sm_2": 1,
    "pm_1": 1,
    "wt_1": 1,
    "wt_2": 1,
    "dm_2": 1,
    "hw_1": 1,
}

SIMULATION_TIME: float = 10000.0
ARRIVAL_RATE_SCALE: float = 1.0
FAILURES_ENABLED: bool = True

# =============================================================================
# Service-time distributions (mean, std) fitted from observed data
# =============================================================================

SERVICE_TIMES = {
    "/hbw/unload": (37.0, 11.1),
    "/vgr/pick_up_and_transport": (40.4, 13.4),
    "/hbw/store_empty_bucket": (41.1, 7.6),
    "/hbw/store": (38.0, 4.0),
    "/hbw/get_empty_bucket": (37.1, 5.0),
    "/ov/burn": (30.1, 6.7),
    "/ov/temper": (51.5, 0.06),
    "/mm/mill": (6.7, 3.8),
    "/mm/deburr": (14.5, 0.36),
    "/mm/drill": (14.4, 6.6),
    "/mm/transport_from_to": (12.9, 0.39),
    "/sm/sort": (50.1, 95.8),
    "/sm/transport": (17.5, 3.0),
    "/dm/lower": (14.0, 0.19),
    "/dm/cylindrical_drill": (24.0, 2.9),
    "/pm/punch_gill": (27.5, 0.01),
    "/pm/punch_recesses": (23.6, 0.27),
    "/pm/punch_ribbing": (27.4, 5.4),
    "/hw/human_review": (14.0, 19.2),
    "/wt/pick_up_and_transport": (27.4, 1.5),
}

# =============================================================================
# Failure rates per activity (from observed data)
# =============================================================================

FAILURE_RATES = {
    "/hbw/unload": 0.05,
    "/vgr/pick_up_and_transport": 0.03,
    "/hbw/store_empty_bucket": 0.04,
    "/hbw/store": 0.02,
    "/hbw/get_empty_bucket": 0.03,
    "/ov/burn": 0.04,
    "/ov/temper": 0.01,
    "/mm/mill": 0.03,
    "/mm/deburr": 0.02,
    "/mm/drill": 0.03,
    "/mm/transport_from_to": 0.01,
    "/sm/sort": 0.04,
    "/sm/transport": 0.02,
    "/dm/lower": 0.02,
    "/dm/cylindrical_drill": 0.03,
    "/pm/punch_gill": 0.02,
    "/pm/punch_recesses": 0.02,
    "/pm/punch_ribbing": 0.03,
    "/hw/human_review": 0.04,
    "/wt/pick_up_and_transport": 0.02,
}

# =============================================================================
# Routing per variant
# =============================================================================

VARIANT_ROUTES = {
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
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/drill", "mm_2"),
        ("/sm/transport", "sm_2"),
        ("/dm/lower", "dm_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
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
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
    ],
    "WF_104": [
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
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
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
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

# =============================================================================
# Variant mix (from observed data)
# =============================================================================

VARIANT_WEIGHTS = {
    "WF_101": 0.11,
    "WF_102": 0.09,
    "WF_103": 0.12,
    "WF_104": 0.08,
    "WF_105": 0.09,
    "WF_108": 0.06,
    "WF_109": 0.07,
    "WF_1106": 0.10,
    "WF_1107": 0.08,
}

# =============================================================================
# Arrival process
# =============================================================================

def arrival_process(env, case_counter, events, resource_dict):
    """Generate cases with burst + steady-state arrivals."""
    # Initial burst: 8 cases near-simultaneous
    burst_times = [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]
    for t in burst_times:
        yield env.timeout(t)
        case_id = f"case_{case_counter[0]}"
        case_counter[0] += 1
        variant = choose_variant()
        env.process(case_process(env, case_id, variant, events, resource_dict))
    
    # Steady-state arrivals
    while True:
        # Inter-arrival time: exponential with mean ~150 seconds (from observed data)
        inter_arrival = np.random.exponential(150.0) / ARRIVAL_RATE_SCALE
        yield env.timeout(inter_arrival)
        case_id = f"case_{case_counter[0]}"
        case_counter[0] += 1
        variant = choose_variant()
        env.process(case_process(env, case_id, variant, events, resource_dict))


def choose_variant():
    """Choose a variant based on the observed mix."""
    r = random.random()
    if r < 0.11:
        return "WF_101"
    elif r < 0.20:
        return "WF_102"
    elif r < 0.32:
        return "WF_103"
    elif r < 0.40:
        return "WF_104"
    elif r < 0.49:
        return "WF_105"
    elif r < 0.55:
        return "WF_108"
    elif r < 0.62:
        return "WF_109"
    elif r < 0.72:
        return "WF_1106"
    else:
        return "WF_1107"


def case_process(env, case_id, variant, events, resource_dict):
    """Process a single case through its routing."""
    case_arrival = env.now
    route = VARIANT_ROUTES[variant]
    
    for activity, resource in route:
        # Record queue entry time
        queue_enter = env.now
        
        # Request resource
        request = resource_dict[resource].request()
        yield request
        
        # Service start
        service_start = env.now
        
        # Service time
        mean, std = SERVICE_TIMES[activity]
        service_time = max(0.1, np.random.normal(mean, std))
        
        # Check for failure
        failed = False
        if FAILURES_ENABLED:
            failure_rate = FAILURE_RATES.get(activity, 0.03)
            if random.random() < failure_rate:
                failed = True
        
        # Service end
        service_end = service_start + service_time
        
        # Record event
        events.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource,
            "case_arrival": case_arrival,
            "queue_enter": queue_enter,
            "time:timestamp": service_start,
            "operation_end_time": service_end,
            "lifecycle:state": "failure" if failed else "success",
        })
        
        # If failed, retry
        if failed:
            # Wait for service to complete (failed)
            yield env.timeout(service_time)
            
            # Release the resource (it was held during the failed attempt)
            resource_dict[resource].release(request)
            
            # Retry
            queue_enter_retry = env.now
            request_retry = resource_dict[resource].request()
            yield request_retry
            
            service_start_retry = env.now
            service_time_retry = max(0.1, np.random.normal(mean, std))
            service_end_retry = service_start_retry + service_time_retry
            
            events.append({
                "case_id": case_id,
                "variant": variant,
                "activity": activity,
                "resource": resource,
                "case_arrival": case_arrival,
                "queue_enter": queue_enter_retry,
                "time:timestamp": service_start_retry,
                "operation_end_time": service_end_retry,
                "lifecycle:state": "success",
            })
            
            yield env.timeout(service_time_retry)
            resource_dict[resource].release(request_retry)
        else:
            yield env.timeout(service_time)
            resource_dict[resource].release(request)


def run_single_replication(seed: int) -> pd.DataFrame:
    """Run a single replication of the simulation."""
    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    capacities = dict(RESOURCE_CAPACITIES)
    
    # Create environment
    env = simpy.Environment()
    
    # Create resources
    resource_dict = {}
    for name, cap in capacities.items():
        resource_dict[name] = simpy.Resource(env, capacity=cap)
    
    # Event log
    events = []
    case_counter = [0]
    
    # Start arrival process
    env.process(arrival_process(env, case_counter, events, resource_dict))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Return event log
    return pd.DataFrame(events)


if __name__ == "__main__":
    # Demo run
    df = run_single_replication(42)
    print(f"Generated {len(df)} events for {df['case_id'].nunique()} cases")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Variants: {df['variant'].nunique()}")
    print(f"Resources: {df['resource'].nunique()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
