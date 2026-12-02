"""
Discrete-event simulation of the manufacturing system.
"""
import simpy
import pandas as pd
import numpy as np
import random

# Module-level knobs (read at call time inside run_single_replication)
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "wt_1": 1, "wt_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "ov_1": 1, "ov_2": 1,
    "dm_2": 1,
    "pm_1": 1,
    "hw_1": 1,
}

SIMULATION_TIME = 100000.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# Service time parameters: (mean, std) per (activity, resource)
SERVICE_TIMES = {
    ("unload", "hbw_2"): (37.8, 10.5),
    ("store_empty_bucket", "hbw_1"): (37.3, 5.0),
    ("store_empty_bucket", "hbw_2"): (36.9, 5.8),
    ("pick_up_and_transport", "vgr_1"): (36.6, 13.7),
    ("pick_up_and_transport", "vgr_2"): (40.8, 4.2),
    ("pick_up_and_transport", "wt_1"): (26.2, 0.5),
    ("pick_up_and_transport", "wt_2"): (29.5, 0.1),
    ("burn", "ov_1"): (26.8, 5.1),
    ("burn", "ov_2"): (47.0, 52.4),
    ("temper", "ov_1"): (52.7, 1.2),
    ("mill", "mm_1"): (5.8, 2.2),
    ("mill", "mm_2"): (14.4, 0.2),
    ("deburr", "mm_1"): (14.4, 0.6),
    ("deburr", "mm_2"): (14.3, 0.1),
    ("drill", "mm_2"): (11.1, 5.1),
    ("sort", "sm_1"): (16.9, 10.6),
    ("sort", "sm_2"): (9.4, 0.7),
    ("transport", "sm_1"): (23.2, 7.1),
    ("transport", "sm_2"): (14.5, 0.2),
    ("human_review", "hw_1"): (16.7, 27.5),
    ("get_empty_bucket", "hbw_1"): (39.4, 4.9),
    ("store", "hbw_1"): (37.7, 2.7),
    ("lower", "dm_2"): (13.9, 0.1),
    ("cylindrical_drill", "dm_2"): (30.8, 2.3),
    ("punch_gill", "pm_1"): (27.8, 0.4),
    ("punch_recesses", "pm_1"): (23.3, 0.2),
    ("punch_ribbing", "pm_1"): (24.7, 3.3),
    ("transport_from_to", "mm_1"): (23.0, 5.0),
    ("transport_from_to", "mm_2"): (12.0, 0.2),
}

# Failure probabilities per resource (9 failures out of 461 start events = ~2%)
# Failures observed on hbw_2, wt_1, vgr_1
FAILURE_PROBS = {
    "hbw_2": 0.025,
    "wt_1": 0.025,
    "vgr_1": 0.025,
}

# Variant routing definitions
# Each variant is a list of (activity, resource) tuples
# Optional steps are handled probabilistically

# Core routing for each variant family
VARIANT_ROUTINGS = {
    "WF_101": [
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
    ],
    "WF_102": [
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
    ],
    "WF_103": [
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
    ],
    "WF_104": [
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
    ],
    "WF_105": [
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
    ],
    "WF_108": [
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
    ],
    "WF_109": [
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
    ],
    "WF_1106": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("store_empty_bucket", "hbw_2"),
        ("burn", "ov_2"),
        ("pick_up_and_transport", "wt_2"),
        ("transport_from_to", "mm_2"),
        ("transport", "sm_2"),
        ("cylindrical_drill", "dm_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
    ],
    "WF_1107": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("store_empty_bucket", "hbw_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("burn", "ov_1"),
        ("pick_up_and_transport", "wt_1"),
        ("transport_from_to", "mm_1"),
        ("transport", "sm_1"),
        ("punch_ribbing", "pm_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
    ],
}

# Variant probabilities (based on observed case counts)
# WF_101: 6 cases, WF_102: 5, WF_103: 5, WF_104: 5, WF_105: 4, WF_108: 3, WF_109: 5, WF_1106: 4, WF_1107: 2
VARIANT_PROBS = {
    "WF_101": 6/38,
    "WF_102": 5/38,
    "WF_103": 5/38,
    "WF_104": 5/38,
    "WF_105": 4/38,
    "WF_108": 3/38,
    "WF_109": 5/38,
    "WF_1106": 4/38,
    "WF_1107": 2/38,
}

# Optional storage step probability (get_empty_bucket + store after human_review)
# Observed in ~10 of 38 cases
STORAGE_STEP_PROB = 0.26

def get_service_time(activity, resource):
    """Generate service time from observed distribution parameters."""
    key = (activity, resource)
    if key in SERVICE_TIMES:
        mean, std = SERVICE_TIMES[key]
        t = np.random.normal(mean, std)
        return max(1.0, t)
    return max(1.0, np.random.normal(20.0, 5.0))

def should_fail(resource):
    """Check if a failure occurs on this resource."""
    if not FAILURES_ENABLED:
        return False
    prob = FAILURE_PROBS.get(resource, 0.0)
    return random.random() < prob

def process_case(env, case_id, variant, resources, event_log):
    """Process a single case through its routing."""
    routing = VARIANT_ROUTINGS[variant]
    case_arrival = env.now
    
    for activity, resource in routing:
        res = resources[resource]
        queue_enter = env.now
        
        # Request resource
        with res.request() as req:
            yield req
            service_start = env.now
            
            # Service time
            service_time = get_service_time(activity, resource)
            yield env.timeout(service_time)
            service_end = env.now
            
            # Check for failure
            failed = should_fail(resource)
            state = "failure" if failed else "success"
            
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
                "lifecycle:state": state,
            })
            
            # If failed, retry
            if failed:
                # Retry delay
                yield env.timeout(np.random.exponential(10.0))
                
                # Retry the same activity
                queue_enter_retry = env.now
                with res.request() as req:
                    yield req
                    service_start_retry = env.now
                    service_time_retry = get_service_time(activity, resource)
                    yield env.timeout(service_time_retry)
                    service_end_retry = env.now
                    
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
    
    # Optional storage step (get_empty_bucket + store)
    if random.random() < STORAGE_STEP_PROB:
        # get_empty_bucket
        res = resources["hbw_1"]
        queue_enter = env.now
        with res.request() as req:
            yield req
            service_start = env.now
            service_time = get_service_time("get_empty_bucket", "hbw_1")
            yield env.timeout(service_time)
            service_end = env.now
            event_log.append({
                "case_id": case_id,
                "variant": variant,
                "activity": "get_empty_bucket",
                "resource": "hbw_1",
                "case_arrival": case_arrival,
                "queue_enter": queue_enter,
                "time:timestamp": service_start,
                "operation_end_time": service_end,
                "lifecycle:state": "success",
            })
        
        # Two pick_up_and_transport steps (vgr_1)
        for _ in range(2):
            res = resources["vgr_1"]
            queue_enter = env.now
            with res.request() as req:
                yield req
                service_start = env.now
                service_time = get_service_time("pick_up_and_transport", "vgr_1")
                yield env.timeout(service_time)
                service_end = env.now
                event_log.append({
                    "case_id": case_id,
                    "variant": variant,
                    "activity": "pick_up_and_transport",
                    "resource": "vgr_1",
                    "case_arrival": case_arrival,
                    "queue_enter": queue_enter,
                    "time:timestamp": service_start,
                    "operation_end_time": service_end,
                    "lifecycle:state": "success",
                })
        
        # store
        res = resources["hbw_1"]
        queue_enter = env.now
        with res.request() as req:
            yield req
            service_start = env.now
            service_time = get_service_time("store", "hbw_1")
            yield env.timeout(service_time)
            service_end = env.now
            event_log.append({
                "case_id": case_id,
                "variant": variant,
                "activity": "store",
                "resource": "hbw_1",
                "case_arrival": case_arrival,
                "queue_enter": queue_enter,
                "time:timestamp": service_start,
                "operation_end_time": service_end,
                "lifecycle:state": "success",
            })

def generate_arrivals(env, resources, event_log):
    """Generate case arrivals."""
    case_count = 0
    variant_names = list(VARIANT_PROBS.keys())
    variant_probs = list(VARIANT_PROBS.values())
    
    while True:
        # Inter-arrival time (exponential with mean ~149 seconds)
        inter_arrival = np.random.exponential(149.0) / ARRIVAL_RATE_SCALE
        yield env.timeout(inter_arrival)
        
        case_count += 1
        case_id = f"case_{case_count}"
        variant = np.random.choice(variant_names, p=variant_probs)
        
        env.process(process_case(env, case_id, variant, resources, event_log))

def run_single_replication(seed):
    """Run a single replication of the simulation."""
    random.seed(seed)
    np.random.seed(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures = FAILURES_ENABLED
    
    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity) for name, capacity in RESOURCE_CAPACITIES.items()}
    event_log = []
    
    env.process(generate_arrivals(env, resources, event_log))
    env.run(until=sim_time)
    
    return pd.DataFrame(event_log)

if __name__ == "__main__":
    result = run_single_replication(42)
    print(f"Total events: {len(result)}")
    print(f"Unique cases: {result['case_id'].nunique()}")
    print(f"Activities: {result['activity'].nunique()}")
    print(f"Resources: {result['resource'].nunique()}")
    print(f"Failures: {(result['lifecycle:state'] == 'failure').sum()}")
    print(f"\nActivity counts:")
    print(result['activity'].value_counts())
    print(f"\nResource utilization:")
    print(result['resource'].value_counts())
