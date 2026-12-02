"""
Discrete-event simulation of the manufacturing system from event_log.csv.

The system has 15 resources processing cases through a sequence of activities.
Cases arrive in bursts, follow variant-specific routing, and may experience
failures that require retry on the same resource.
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
    "dm_2": 1,
    "pm_1": 1,
    "hw_1": 1,
}

SIMULATION_TIME = 6000.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# Service times (planned_operation_seconds) by (activity, resource)
SERVICE_TIMES = {
    ("/dm/cylindrical_drill", "dm_2"): 47.0,
    ("/dm/lower", "dm_2"): 14.0,
    ("/hbw/get_empty_bucket", "hbw_1"): 46.0,
    ("/hbw/store", "hbw_1"): 46.0,
    ("/hbw/store_empty_bucket", "hbw_1"): 46.0,
    ("/hbw/store_empty_bucket", "hbw_2"): 47.0,
    ("/hbw/unload", "hbw_2"): 52.0,
    ("/hw/human_review", "hw_1"): 102.0,
    ("/mm/deburr", "mm_1"): 14.0,
    ("/mm/deburr", "mm_2"): 15.0,
    ("/mm/drill", "mm_2"): 17.7,
    ("/mm/mill", "mm_1"): 5.6,
    ("/mm/mill", "mm_2"): 14.0,
    ("/mm/transport_from_to", "mm_1"): 12.0,
    ("/mm/transport_from_to", "mm_2"): 12.0,
    ("/ov/burn", "ov_1"): 222.0,
    ("/ov/burn", "ov_2"): 222.0,
    ("/ov/temper", "ov_1"): 56.0,
    ("/pm/punch_gill", "pm_1"): 35.0,
    ("/pm/punch_recesses", "pm_1"): 39.0,
    ("/pm/punch_ribbing", "pm_1"): 39.0,
    ("/sm/sort", "sm_1"): 12.0,
    ("/sm/sort", "sm_2"): 11.0,
    ("/sm/transport", "sm_1"): 18.0,
    ("/sm/transport", "sm_2"): 15.0,
    ("/vgr/pick_up_and_transport", "vgr_1"): 35.7,
    ("/vgr/pick_up_and_transport", "vgr_2"): 38.0,
    ("/wt/pick_up_and_transport", "wt_1"): 22.0,
    ("/wt/pick_up_and_transport", "wt_2"): 27.0,
}

# Failure probabilities by (activity, resource)
FAILURE_PROBS = {
    ("/hbw/store_empty_bucket", "hbw_2"): 0.056,
    ("/hbw/unload", "hbw_2"): 0.053,
    ("/vgr/pick_up_and_transport", "vgr_1"): 0.012,
    ("/wt/pick_up_and_transport", "wt_1"): 0.148,
}

# Variant routing definitions
# Each variant is a list of (activity, resource) tuples
VARIANT_ROUTING = {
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
        ("optional_store", None),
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
        ("optional_store", None),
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
        ("/pm/punch_gill", "pm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
    ],
    "WF_104": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_2"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/mill", "mm_2"),
        ("/sm/sort", "sm_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hw/human_review", "hw_1"),
        ("optional_store", None),
    ],
    "WF_105": [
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
    ],
    "WF_108": [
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
        ("optional_store", None),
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
    ],
    "WF_1106": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_2"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/transport_from_to", "mm_2"),
        ("/sm/transport", "sm_2"),
        ("/dm/cylindrical_drill", "dm_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("optional_store", None),
    ],
    "WF_1107": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/transport_from_to", "mm_1"),
        ("/sm/transport", "sm_1"),
        ("/pm/punch_ribbing", "pm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("optional_store", None),
    ],
}

# Variant probabilities (from observed data)
VARIANT_PROBS = {
    "WF_101": 6/38,
    "WF_102": 6/38,
    "WF_103": 5/38,
    "WF_104": 5/38,
    "WF_105": 4/38,
    "WF_108": 3/38,
    "WF_109": 4/38,
    "WF_1106": 4/38,
    "WF_1107": 1/38,
}

# Optional store sequence
OPTIONAL_STORE_SEQ = [
    ("/hbw/get_empty_bucket", "hbw_1"),
    ("/vgr/pick_up_and_transport", "vgr_1"),
    ("/vgr/pick_up_and_transport", "vgr_1"),
    ("/hbw/store", "hbw_1"),
]

# Probability of optional store (observed: ~10/38 cases have it)
OPTIONAL_STORE_PROB = 10/38


def get_variant_routing(variant_name, rng):
    """Get the routing for a variant, including optional steps."""
    base_variant = variant_name.split("_")[0] + "_" + variant_name.split("_")[1]
    routing = VARIANT_ROUTING[base_variant].copy()
    
    expanded = []
    for step in routing:
        if step[0] == "optional_store":
            if rng.random() < OPTIONAL_STORE_PROB:
                expanded.extend(OPTIONAL_STORE_SEQ)
        else:
            expanded.append(step)
    
    return expanded


def get_service_time(activity, resource, rng):
    """Get service time with some variability."""
    base_time = SERVICE_TIMES.get((activity, resource), 30.0)
    # Add 10% variability
    return base_time * rng.uniform(0.9, 1.1)


def get_failure_prob(activity, resource):
    """Get failure probability for an activity-resource pair."""
    return FAILURE_PROBS.get((activity, resource), 0.0)


def execute_step(env, case_id, variant, activity, resource, resources, event_log, case_arrival, failures_enabled):
    """Execute a single step, handling failures and retries."""
    queue_enter = env.now
    
    # Request resource
    with resources[resource].request() as req:
        yield req
        service_start = env.now
        
        # Determine service time
        service_time = get_service_time(activity, resource, np.random)
        
        # Determine if failure occurs
        failed = False
        if failures_enabled:
            fail_prob = get_failure_prob(activity, resource)
            failed = np.random.random() < fail_prob
        
        # Execute service
        yield env.timeout(service_time)
        service_end = env.now
        
        # Record event
        event_log.append({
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
            # Retry delay
            yield env.timeout(np.random.exponential(5.0))
            
            queue_enter_retry = env.now
            with resources[resource].request() as req:
                yield req
                service_start_retry = env.now
                
                # Retry service time (same as original)
                yield env.timeout(service_time)
                service_end_retry = env.now
                
                # Record retry event (always succeeds)
                event_log.append({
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


def process_case(env, case_id, variant, routing, resources, event_log, case_arrival, failures_enabled):
    """Process a case through its routing."""
    for activity, resource in routing:
        yield from execute_step(env, case_id, variant, activity, resource, resources, event_log, case_arrival, failures_enabled)


def generate_arrivals(env, resources, event_log, failures_enabled):
    """Generate case arrivals in bursts."""
    case_counter = 0
    
    # Arrival pattern: bursts of 4-9 cases per second
    # Observed: t=0:4, t=1:9, t=2:4, t=3:8, t=4:9, t=5:4
    arrival_pattern = [4, 9, 4, 8, 9, 4]
    
    # Variant names
    variant_names = list(VARIANT_PROBS.keys())
    variant_probs = list(VARIANT_PROBS.values())
    
    # Scale arrival rate
    scale = ARRIVAL_RATE_SCALE
    
    for burst_idx, num_cases in enumerate(arrival_pattern):
        t = burst_idx / scale  # Time of this burst
        
        for i in range(num_cases):
            case_counter += 1
            case_id = f"case_{case_counter}"
            
            # Select variant
            variant = np.random.choice(variant_names, p=variant_probs)
            # Add unique suffix
            variant_name = f"{variant}_{case_counter}"
            
            # Get routing
            routing = get_variant_routing(variant_name, np.random)
            
            # Start processing
            env.process(process_case(env, case_id, variant_name, routing, resources, event_log, t, failures_enabled))
        
        # Wait for next burst
        if burst_idx < len(arrival_pattern) - 1:
            yield env.timeout(1.0 / scale)


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    failures_enabled = FAILURES_ENABLED
    
    # Create environment
    env = simpy.Environment()
    
    # Create resources
    resources = {name: simpy.Resource(env, cap) for name, cap in RESOURCE_CAPACITIES.items()}
    
    # Event log
    event_log = []
    
    # Start arrivals
    env.process(generate_arrivals(env, resources, event_log, failures_enabled))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Return event log as DataFrame
    return pd.DataFrame(event_log)


if __name__ == "__main__":
    # Demo run
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Resources: {df['resource'].nunique()}")
    print(f"Failures: {len(df[df['lifecycle:state'] == 'failure'])}")
    print(f"\nFirst 10 events:")
    print(df.head(10).to_string())
