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
    "vgr_1": 1,
    "vgr_2": 1,
    "ov_1": 1,
    "ov_2": 1,
    "wt_1": 1,
    "wt_2": 1,
    "mm_1": 1,
    "mm_2": 1,
    "sm_1": 1,
    "sm_2": 1,
    "pm_1": 1,
    "dm_2": 1,
    "hw_1": 1,
}

SIMULATION_TIME = 5461.5  # seconds (matches observation window)
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# Activity -> resource mapping (primary resource, with alternatives for some)
# For activities that use multiple resources, we pick one randomly
ACTIVITY_RESOURCES = {
    "/hbw/unload": ["hbw_2"],
    "/hbw/store_empty_bucket": ["hbw_2"],
    "/hbw/get_empty_bucket": ["hbw_1"],
    "/hbw/store": ["hbw_1"],
    "/vgr/pick_up_and_transport": ["vgr_1", "vgr_2"],
    "/ov/burn": ["ov_1", "ov_2"],
    "/ov/temper": ["ov_1"],
    "/wt/pick_up_and_transport": ["wt_1", "wt_2"],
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
    "/dm/drill": ["dm_2"],
    "/dm/cylindrical_drill": ["dm_2"],
    "/hw/human_review": ["hw_1"],
}

# Service time parameters (mean, std) fitted from data
SERVICE_PARAMS = {
    "/dm/cylindrical_drill": (44.1, 5.8),
    "/dm/drill": (27.9, 10.9),
    "/dm/lower": (14.9, 0.2),
    "/hbw/get_empty_bucket": (39.8, 4.6),
    "/hbw/store": (38.6, 3.6),
    "/hbw/store_empty_bucket": (38.6, 3.6),
    "/hbw/unload": (40.0, 5.4),
    "/hw/human_review": (42.5, 53.0),
    "/mm/deburr": (18.1, 12.0),
    "/mm/drill": (14.9, 9.2),
    "/mm/mill": (9.9, 4.8),
    "/mm/transport_from_to": (14.2, 1.9),
    "/ov/burn": (31.8, 6.0),
    "/ov/temper": (53.7, 2.7),
    "/pm/punch_gill": (27.8, 1.9),
    "/pm/punch_recesses": (24.7, 0.1),
    "/pm/punch_ribbing": (24.4, 0.3),
    "/sm/sort": (13.2, 3.4),
    "/sm/transport": (20.3, 10.0),
    "/vgr/pick_up_and_transport": (39.8, 13.9),
    "/wt/pick_up_and_transport": (31.7, 2.3),
}

# Failure rates by activity
FAILURE_RATES = {
    "/hbw/unload": 0.054,
    "/vgr/pick_up_and_transport": 0.029,
}

# Variant routing (from complete cases analysis)
VARIANT_ROUTING = {
    "WF_101": [
        "/hbw/unload",
        "/vgr/pick_up_and_transport",
        "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/ov/burn",
        "/ov/temper",
        "/wt/pick_up_and_transport",
        "/mm/mill",
        "/mm/deburr",
        "/sm/sort",
        "/vgr/pick_up_and_transport",
        "/hw/human_review",
        "/hbw/get_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/hbw/store",
    ],
    "WF_102": [
        "/hbw/unload",
        "/vgr/pick_up_and_transport",
        "/hbw/store_empty_bucket",
        "/ov/burn",
        "/wt/pick_up_and_transport",
        "/mm/drill",
        "/sm/transport",
        "/dm/lower",
        "/vgr/pick_up_and_transport",
        "/hw/human_review",
        "/hbw/get_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/hbw/store",
    ],
    "WF_103": [
        "/hbw/unload",
        "/vgr/pick_up_and_transport",
        "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/ov/burn",
        "/ov/temper",
        "/wt/pick_up_and_transport",
        "/mm/mill",
        "/mm/deburr",
        "/sm/transport",
        "/pm/punch_recesses",
        "/vgr/pick_up_and_transport",
        "/hw/human_review",
        "/hbw/get_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/hbw/store",
    ],
    "WF_104": [
        "/hbw/unload",
        "/vgr/pick_up_and_transport",
        "/hbw/store_empty_bucket",
        "/ov/burn",
        "/wt/pick_up_and_transport",
        "/mm/mill",
        "/sm/sort",
        "/vgr/pick_up_and_transport",
        "/wt/pick_up_and_transport",
        "/mm/deburr",
        "/sm/transport",
        "/pm/punch_gill",
        "/vgr/pick_up_and_transport",
        "/hw/human_review",
        "/hbw/get_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/hbw/store",
    ],
    "WF_105": [
        "/hbw/unload",
        "/vgr/pick_up_and_transport",
        "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/ov/burn",
        "/wt/pick_up_and_transport",
        "/mm/deburr",
        "/sm/sort",
        "/vgr/pick_up_and_transport",
        "/hw/human_review",
        "/hbw/get_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/hbw/store",
    ],
    "WF_108": [
        "/hbw/unload",
        "/vgr/pick_up_and_transport",
        "/hbw/store_empty_bucket",
        "/ov/burn",
        "/wt/pick_up_and_transport",
        "/mm/drill",
        "/mm/deburr",
        "/sm/sort",
        "/vgr/pick_up_and_transport",
        "/hw/human_review",
        "/hbw/get_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/hbw/store",
    ],
    "WF_109": [
        "/hbw/unload",
        "/vgr/pick_up_and_transport",
        "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/ov/burn",
        "/ov/temper",
        "/wt/pick_up_and_transport",
        "/mm/mill",
        "/mm/deburr",
        "/sm/transport",
        "/pm/punch_ribbing",
        "/vgr/pick_up_and_transport",
        "/hw/human_review",
        "/hbw/get_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/hbw/store",
    ],
    "WF_1106": [
        "/hbw/unload",
        "/vgr/pick_up_and_transport",
        "/hbw/store_empty_bucket",
        "/ov/burn",
        "/wt/pick_up_and_transport",
        "/mm/drill",
        "/sm/transport",
        "/dm/drill",
        "/vgr/pick_up_and_transport",
        "/hw/human_review",
        "/hbw/get_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/hbw/store",
    ],
    "WF_1107": [
        "/hbw/unload",
        "/vgr/pick_up_and_transport",
        "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/ov/burn",
        "/wt/pick_up_and_transport",
        "/sm/transport",
        "/pm/punch_gill",
        "/vgr/pick_up_and_transport",
        "/hw/human_review",
        "/hbw/get_empty_bucket",
        "/vgr/pick_up_and_transport",
        "/hbw/store",
    ],
}

# Variant mix (from observed data)
VARIANT_MIX = {
    "WF_101": 0.10,
    "WF_102": 0.10,
    "WF_103": 0.12,
    "WF_104": 0.05,
    "WF_105": 0.10,
    "WF_108": 0.08,
    "WF_109": 0.05,
    "WF_1106": 0.20,
    "WF_1107": 0.20,
}

# Inter-arrival time parameters (fitted from observed case arrivals)
INTER_ARRIVAL_MEAN = 150.0
INTER_ARRIVAL_STD = 80.0


def sample_service_time(activity):
    """Sample service time for an activity."""
    mean, std = SERVICE_PARAMS[activity]
    t = max(1.0, np.random.normal(mean, std))
    return t


def sample_inter_arrival():
    """Sample inter-arrival time."""
    scale = ARRIVAL_RATE_SCALE
    t = max(1.0, np.random.normal(INTER_ARRIVAL_MEAN / scale, INTER_ARRIVAL_STD / scale))
    return t


def select_resource(activity):
    """Select a resource for an activity (randomly from available options)."""
    resources = ACTIVITY_RESOURCES[activity]
    return random.choice(resources)


def should_fail(activity):
    """Check if an attempt should fail."""
    if not FAILURES_ENABLED:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return random.random() < rate


def process_case(env, case_id, variant, resources, event_log):
    """Process a single case through the manufacturing system."""
    case_arrival = env.now
    routing = VARIANT_ROUTING[variant]
    
    for activity in routing:
        resource_name = select_resource(activity)
        resource = resources[resource_name]
        
        # Queue entry time
        queue_enter = env.now
        
        # Request resource
        with resource.request() as req:
            yield req
            service_start = env.now
            
            # Sample service time
            service_time = sample_service_time(activity)
            
            # Execute service
            yield env.timeout(service_time)
            service_end = env.now
            
            # Check for failure
            failed = should_fail(activity)
            state = "failure" if failed else "success"
            
            # Record event
            event_log.append({
                "case_id": case_id,
                "variant": variant,
                "activity": activity,
                "resource": resource_name,
                "case_arrival": case_arrival,
                "queue_enter": queue_enter,
                "time:timestamp": service_start,
                "operation_end_time": service_end,
                "lifecycle:state": state,
            })
            
            # If failed, retry (same activity again)
            if failed:
                # Retry immediately
                queue_enter_retry = env.now
                resource_name_retry = select_resource(activity)
                resource_retry = resources[resource_name_retry]
                with resource_retry.request() as req_retry:
                    yield req_retry
                    service_start_retry = env.now
                    service_time_retry = sample_service_time(activity)
                    yield env.timeout(service_time_retry)
                    service_end_retry = env.now
                    
                    event_log.append({
                        "case_id": case_id,
                        "variant": variant,
                        "activity": activity,
                        "resource": resource_name_retry,
                        "case_arrival": case_arrival,
                        "queue_enter": queue_enter_retry,
                        "time:timestamp": service_start_retry,
                        "operation_end_time": service_end_retry,
                        "lifecycle:state": "success",
                    })


def generate_cases(env, resources, event_log):
    """Generate cases according to the arrival process."""
    case_counter = 0
    
    # First case arrives at time 0
    variant_names = list(VARIANT_MIX.keys())
    variant_probs = list(VARIANT_MIX.values())
    
    variant = np.random.choice(variant_names, p=variant_probs)
    case_id = f"case_{case_counter}"
    case_counter += 1
    env.process(process_case(env, case_id, variant, resources, event_log))
    
    while True:
        inter_arrival = sample_inter_arrival()
        yield env.timeout(inter_arrival)
        
        if env.now >= SIMULATION_TIME:
            break
        
        variant = np.random.choice(variant_names, p=variant_probs)
        case_id = f"case_{case_counter}"
        case_counter += 1
        env.process(process_case(env, case_id, variant, resources, event_log))


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    
    # Read module-level knobs at call time
    sim_time = SIMULATION_TIME
    capacities = RESOURCE_CAPACITIES
    
    # Create environment
    env = simpy.Environment()
    
    # Create resources
    resources = {}
    for name, capacity in capacities.items():
        resources[name] = simpy.Resource(env, capacity=capacity)
    
    # Event log
    event_log = []
    
    # Generate cases
    env.process(generate_cases(env, resources, event_log))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Return event log as DataFrame
    return pd.DataFrame(event_log)


if __name__ == "__main__":
    # Demo run
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(f"\nFirst few rows:")
    print(df.head(10).to_string(index=False))
