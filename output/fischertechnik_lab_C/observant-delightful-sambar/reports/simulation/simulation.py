"""
Discrete-event simulation of the manufacturing system from the event log.
"""

import random
import numpy as np
import pandas as pd
import simpy

# Module-level knobs (read at call time inside run_single_replication)
RESOURCE_CAPACITIES = {
    "hbw_1": 1,
    "hbw_2": 1,
    "ov_1": 1,
    "ov_2": 1,
    "wt_1": 1,
    "mm_1": 1,
    "mm_2": 1,
    "sm_1": 1,
    "sm_2": 1,
    "dm_1": 1,
    "dm_2": 1,
    "pm_1": 1,
    "pm_2": 1,
    "hw_1": 1,
    "vgr_1": 1,
}

SIMULATION_TIME = 3600.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# --- Routing per variant (derived from complete cases in the log) ---
# Each variant maps to a list of (activity, resource) tuples.
# Resources are chosen based on observed patterns.

VARIANT_ROUTING = {
    "WF_101": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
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
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
        ("/ov/burn", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/drill", "mm_1"),
        ("/sm/transport", "sm_1"),
        ("/dm/lower", "dm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_103": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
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
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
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
    "WF_105": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_108": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
        ("/ov/burn", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/drill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_109": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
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
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
        ("/ov/burn", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/transport_from_to", "mm_1"),
        ("/sm/transport", "sm_1"),
        ("/dm/drill", "dm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_1107": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/mm/transport_from_to", "mm_1"),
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

# Variant probabilities (from observed case counts: 4,5,5,3,4,3,3,6,4 = 37 total)
VARIANT_PROBS = {
    "WF_101": 4/37,
    "WF_102": 5/37,
    "WF_103": 5/37,
    "WF_104": 3/37,
    "WF_105": 4/37,
    "WF_108": 3/37,
    "WF_109": 3/37,
    "WF_1106": 6/37,
    "WF_1107": 4/37,
}

# Service time parameters (lognormal: mean, sigma of underlying normal)
# Fitted from observed service times
SERVICE_PARAMS = {
    "/hbw/unload": (36.18, 0.32),
    "/hbw/store_empty_bucket": (37.01, 0.10),
    "/hbw/get_empty_bucket": (38.38, 0.11),
    "/hbw/store": (37.20, 0.09),
    "/ov/burn": (30.45, 0.20),
    "/ov/temper": (51.72, 0.01),
    "/wt/pick_up_and_transport": (27.71, 0.06),
    "/mm/mill": (8.71, 0.53),
    "/mm/deburr": (17.05, 0.73),
    "/mm/drill": (13.71, 0.70),
    "/mm/transport_from_to": (12.35, 0.01),
    "/sm/sort": (11.78, 0.30),
    "/sm/transport": (18.92, 0.53),
    "/dm/lower": (13.84, 0.001),
    "/dm/drill": (27.13, 0.41),
    "/dm/cylindrical_drill": (42.95, 0.13),
    "/pm/punch_gill": (26.56, 0.07),
    "/pm/punch_recesses": (23.75, 0.005),
    "/pm/punch_ribbing": (23.57, 0.01),
    "/hw/human_review": (41.30, 1.30),
    "/vgr/pick_up_and_transport": (36.37, 0.35),
}

# Failure rates per activity (from observed data)
FAILURE_RATES = {
    "/hbw/unload": 0.0,
    "/hbw/store_empty_bucket": 0.0,
    "/hbw/get_empty_bucket": 0.0,
    "/hbw/store": 0.0,
    "/ov/burn": 0.0,
    "/ov/temper": 0.0,
    "/wt/pick_up_and_transport": 0.0,
    "/mm/mill": 0.0,
    "/mm/deburr": 0.0,
    "/mm/drill": 0.0,
    "/mm/transport_from_to": 0.0,
    "/sm/sort": 0.0,
    "/sm/transport": 0.0,
    "/dm/lower": 0.0,
    "/dm/drill": 0.0,
    "/dm/cylindrical_drill": 0.0,
    "/pm/punch_gill": 0.0,
    "/pm/punch_recesses": 0.0,
    "/pm/punch_ribbing": 0.0,
    "/hw/human_review": 0.0,
    "/vgr/pick_up_and_transport": 0.0,
}

# Resource assignment: which resource pool each activity uses
# Based on observed data, activities are assigned to specific resources
ACTIVITY_RESOURCE = {}
for variant, steps in VARIANT_ROUTING.items():
    for activity, resource in steps:
        ACTIVITY_RESOURCE[activity] = resource


def get_service_time(activity):
    """Generate a service time for the given activity."""
    mean, sigma = SERVICE_PARAMS.get(activity, (30.0, 0.3))
    if sigma < 0.001:
        # Nearly deterministic
        return mean + np.random.normal(0, 0.5)
    return max(0.1, np.random.lognormal(mean=np.log(mean) - 0.5 * sigma**2, sigma=sigma))


def get_failure(activity):
    """Determine if the activity fails."""
    if not FAILURES_ENABLED:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return random.random() < rate


def process_case(env, case_id, variant, resources, event_log, case_arrival_time):
    """Process a single case through the manufacturing system."""
    routing = VARIANT_ROUTING[variant]
    
    for activity, resource_name in routing:
        resource = resources[resource_name]
        
        # Queue enter time
        queue_enter = env.now
        
        # Request resource
        with resource.request() as req:
            yield req
            service_start = env.now
            
            # Generate service time
            service_time = get_service_time(activity)
            
            # Execute service
            yield env.timeout(service_time)
            service_end = env.now
            
            # Check for failure
            failed = get_failure(activity)
            state = "failure" if failed else "success"
            
            # Record event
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
            
            # If failed, retry (add another attempt of the same activity)
            if failed:
                # Retry: re-request the same resource
                queue_enter_retry = env.now
                with resource.request() as req_retry:
                    yield req_retry
                    service_start_retry = env.now
                    
                    service_time_retry = get_service_time(activity)
                    yield env.timeout(service_time_retry)
                    service_end_retry = env.now
                    
                    # Retry always succeeds (based on observed data)
                    event_log.append({
                        "case_id": case_id,
                        "variant": variant,
                        "activity": activity,
                        "resource": resource_name,
                        "case_arrival": case_arrival_time,
                        "queue_enter": queue_enter_retry,
                        "time:timestamp": service_start_retry,
                        "operation_end_time": service_end_retry,
                        "lifecycle:state": "success",
                    })


def generate_arrivals(env, resources, event_log):
    """Generate case arrivals with bursty pattern."""
    # Read knobs at call time
    arrival_scale = ARRIVAL_RATE_SCALE
    sim_time = SIMULATION_TIME
    
    case_count = 0
    variant_names = list(VARIANT_PROBS.keys())
    variant_probs = list(VARIANT_PROBS.values())
    
    # Generate inter-arrival times based on observed pattern
    # Observed: 37 cases in 3600s, with bursty pattern
    # Use a mixture of exponential distributions to capture burstiness
    
    while env.now < sim_time:
        # Choose variant
        variant = random.choices(variant_names, weights=variant_probs, k=1)[0]
        
        case_count += 1
        case_id = f"case_{case_count}"
        case_arrival_time = env.now
        
        # Start processing the case
        env.process(process_case(env, case_id, variant, resources, event_log, case_arrival_time))
        
        # Inter-arrival time: bursty pattern
        # Use a mixture: with prob 0.3, short gap (burst); with prob 0.7, longer gap
        if random.random() < 0.3:
            gap = np.random.exponential(50) / arrival_scale
        else:
            gap = np.random.exponential(150) / arrival_scale
        
        yield env.timeout(gap)


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    capacities = RESOURCE_CAPACITIES
    
    # Create environment
    env = simpy.Environment()
    
    # Create resources
    resources = {}
    for name, cap in capacities.items():
        resources[name] = simpy.Resource(env, capacity=cap)
    
    # Event log
    event_log = []
    
    # Start arrival process
    env.process(generate_arrivals(env, resources, event_log))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Return event log as DataFrame
    return pd.DataFrame(event_log)


if __name__ == "__main__":
    # Demo run
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"\nActivity distribution:")
    print(df['activity'].value_counts())
    print(f"\nVariant distribution:")
    print(df['variant'].value_counts())
    print(f"\nFailures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(f"\nFlow time stats:")
    case_flow = df.groupby('case_id').agg(
        flow_time=('operation_end_time', 'max'),
        arrival=('case_arrival', 'first')
    )
    case_flow['flow'] = case_flow['flow_time'] - case_flow['arrival']
    print(case_flow['flow'].describe())
