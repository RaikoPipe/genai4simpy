"""
Discrete-event simulation of the manufacturing system from event_log.csv.

Produces an event log with columns:
  case_id, variant, activity, resource, case_arrival, queue_enter,
  time:timestamp, operation_end_time, lifecycle:state
"""

import random
import numpy as np
import pandas as pd
import simpy

# ── Module-level knobs (read at call time inside run_single_replication) ──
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

SIMULATION_TIME = 10800.0  # 3 hours in seconds
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ── Variant definitions ──
VARIANTS = {
    "WF_101": [
        ("/hbw/unload", "hbw_2", 52),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/hbw/store_empty_bucket", "hbw_2", 47),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/ov/burn", "ov_2", 222),
        ("/ov/temper", "ov_1", 56),
        ("/wt/pick_up_and_transport", "wt_2", 24),
        ("/mm/mill", "mm_1", 7),
        ("/mm/deburr", "mm_1", 14),
        ("/sm/sort", "sm_1", 12),
        ("/vgr/pick_up_and_transport", "vgr_1", 40),
        ("/hw/human_review", "hw_1", 102),
    ],
    "WF_102": [
        ("/hbw/unload", "hbw_2", 52),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/ov/burn", "ov_2", 222),
        ("/hbw/store_empty_bucket", "hbw_2", 47),
        ("/wt/pick_up_and_transport", "wt_2", 24),
        ("/mm/drill", "mm_2", 18),
        ("/sm/transport", "sm_1", 17),
        ("/dm/lower", "dm_2", 14),
        ("/vgr/pick_up_and_transport", "vgr_1", 40),
        ("/hw/human_review", "hw_1", 102),
    ],
    "WF_103": [
        ("/hbw/unload", "hbw_2", 52),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/hbw/store_empty_bucket", "hbw_2", 47),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/ov/burn", "ov_2", 222),
        ("/ov/temper", "ov_1", 56),
        ("/wt/pick_up_and_transport", "wt_2", 24),
        ("/mm/mill", "mm_1", 7),
        ("/mm/deburr", "mm_1", 14),
        ("/sm/transport", "sm_1", 17),
        ("/pm/punch_recesses", "pm_1", 39),
        ("/vgr/pick_up_and_transport", "vgr_1", 40),
        ("/hw/human_review", "hw_1", 102),
    ],
    "WF_104": [
        ("/hbw/unload", "hbw_2", 52),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/hbw/store_empty_bucket", "hbw_2", 47),
        ("/ov/burn", "ov_2", 222),
        ("/wt/pick_up_and_transport", "wt_2", 24),
        ("/mm/mill", "mm_1", 7),
        ("/sm/sort", "sm_1", 12),
        ("/vgr/pick_up_and_transport", "vgr_1", 40),
        ("/wt/pick_up_and_transport", "wt_2", 24),
        ("/mm/deburr", "mm_1", 14),
        ("/sm/transport", "sm_1", 17),
        ("/pm/punch_gill", "pm_1", 35),
        ("/vgr/pick_up_and_transport", "vgr_1", 40),
        ("/hw/human_review", "hw_1", 102),
    ],
    "WF_105": [
        ("/hbw/unload", "hbw_2", 52),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/hbw/store_empty_bucket", "hbw_2", 47),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/ov/burn", "ov_2", 222),
        ("/wt/pick_up_and_transport", "wt_2", 24),
        ("/mm/deburr", "mm_1", 14),
        ("/sm/sort", "sm_1", 12),
        ("/vgr/pick_up_and_transport", "vgr_1", 40),
        ("/hw/human_review", "hw_1", 102),
    ],
    "WF_108": [
        ("/hbw/unload", "hbw_2", 52),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/hbw/store_empty_bucket", "hbw_2", 47),
        ("/ov/burn", "ov_2", 222),
        ("/wt/pick_up_and_transport", "wt_2", 24),
        ("/mm/drill", "mm_2", 18),
        ("/mm/deburr", "mm_1", 14),
        ("/sm/sort", "sm_1", 12),
        ("/vgr/pick_up_and_transport", "vgr_1", 40),
        ("/hw/human_review", "hw_1", 102),
    ],
    "WF_109": [
        ("/hbw/unload", "hbw_2", 52),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/hbw/store_empty_bucket", "hbw_2", 47),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/ov/burn", "ov_2", 222),
        ("/ov/temper", "ov_1", 56),
        ("/wt/pick_up_and_transport", "wt_2", 24),
        ("/mm/mill", "mm_1", 7),
        ("/mm/deburr", "mm_1", 14),
        ("/sm/transport", "sm_1", 17),
        ("/pm/punch_ribbing", "pm_1", 39),
        ("/vgr/pick_up_and_transport", "vgr_1", 40),
        ("/hw/human_review", "hw_1", 102),
    ],
    "WF_1106": [
        ("/hbw/unload", "hbw_2", 52),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/hbw/store_empty_bucket", "hbw_2", 47),
        ("/ov/burn", "ov_2", 222),
        ("/wt/pick_up_and_transport", "wt_2", 24),
        ("/mm/deburr", "mm_1", 14),
        ("/sm/transport", "sm_1", 17),
        ("/dm/cylindrical_drill", "dm_2", 47),
        ("/vgr/pick_up_and_transport", "vgr_1", 40),
        ("/hw/human_review", "hw_1", 102),
    ],
    "WF_1107": [
        ("/hbw/unload", "hbw_2", 52),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/hbw/store_empty_bucket", "hbw_2", 47),
        ("/vgr/pick_up_and_transport", "vgr_2", 40),
        ("/ov/burn", "ov_2", 222),
        ("/wt/pick_up_and_transport", "wt_2", 24),
        ("/mm/transport_from_to", "mm_1", 12),
        ("/sm/transport", "sm_1", 17),
        ("/pm/punch_ribbing", "pm_1", 39),
        ("/vgr/pick_up_and_transport", "vgr_1", 40),
        ("/hw/human_review", "hw_1", 102),
    ],
}

VARIANT_PROBS = {
    "WF_101": 6/38, "WF_102": 5/38, "WF_103": 5/38, "WF_104": 5/38,
    "WF_105": 4/38, "WF_108": 3/38, "WF_109": 4/38, "WF_1106": 4/38, "WF_1107": 2/38,
}

FAILURE_PROBS = {
    "/hbw/unload": 2/38,
    "/hbw/store_empty_bucket": 2/37,
    "/vgr/pick_up_and_transport": 1/127,
    "/wt/pick_up_and_transport": 4/41,
}

SERVICE_TIME_PARAMS = {
    "/hbw/unload": (52, 5.2),
    "/hbw/store_empty_bucket": (47, 4.7),
    "/hbw/get_empty_bucket": (46, 4.6),
    "/hbw/store": (46, 4.6),
    "/vgr/pick_up_and_transport": (36.5, 10.7),
    "/wt/pick_up_and_transport": (23.7, 2.4),
    "/ov/burn": (222, 22.2),
    "/ov/temper": (56, 5.6),
    "/mm/mill": (7.4, 4.1),
    "/mm/deburr": (14.2, 1.4),
    "/mm/drill": (17.7, 5.3),
    "/mm/transport_from_to": (12, 1.2),
    "/sm/sort": (11.6, 0.5),
    "/sm/transport": (16.9, 1.5),
    "/pm/punch_gill": (35, 3.5),
    "/pm/punch_recesses": (39, 3.9),
    "/pm/punch_ribbing": (39, 3.9),
    "/dm/cylindrical_drill": (47, 4.7),
    "/dm/lower": (14, 1.4),
    "/hw/human_review": (102, 10.2),
}


def get_service_time(activity, rng):
    mean, std = SERVICE_TIME_PARAMS.get(activity, (30, 5))
    mu = np.log(mean**2 / np.sqrt(std**2 + mean**2))
    sigma = np.sqrt(np.log(1 + std**2 / mean**2))
    return max(0.1, rng.lognormal(mu, sigma))


def get_failure_prob(activity):
    return FAILURE_PROBS.get(activity, 0.0)


def execute_step(env, case_id, variant, activity, resource_name, resources, event_log, case_arrival_time, rng):
    """Execute a single step, with retry on failure."""
    resource = resources[resource_name]
    
    # Queue enter time
    queue_enter = env.now
    
    # Request resource
    with resource.request() as req:
        yield req
        service_start = env.now
        
        # Generate service time
        service_time = get_service_time(activity, rng)
        
        # Execute service
        yield env.timeout(service_time)
        service_end = env.now
        
        # Check for failure
        failed = False
        if FAILURES_ENABLED:
            fail_prob = get_failure_prob(activity)
            if rng.random() < fail_prob:
                failed = True
        
        # Log the event
        event_log.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource_name,
            "case_arrival": case_arrival_time,
            "queue_enter": queue_enter,
            "time:timestamp": service_start,
            "operation_end_time": service_end,
            "lifecycle:state": "failure" if failed else "success",
        })
    
    # If failed, retry (outside the first with block)
    if failed:
        retry_queue_enter = env.now
        with resource.request() as req2:
            yield req2
            retry_start = env.now
            retry_time = get_service_time(activity, rng)
            yield env.timeout(retry_time)
            retry_end = env.now
            
            # Log retry (always succeeds)
            event_log.append({
                "case_id": case_id,
                "variant": variant,
                "activity": activity,
                "resource": resource_name,
                "case_arrival": case_arrival_time,
                "queue_enter": retry_queue_enter,
                "time:timestamp": retry_start,
                "operation_end_time": retry_end,
                "lifecycle:state": "success",
            })


def process_case(env, case_id, variant, routing, resources, event_log, case_arrival_time):
    """Process a single case through the manufacturing system."""
    rng = np.random.default_rng(hash(case_id) & 0xFFFFFFFF)
    
    for activity, resource_name, planned_time in routing:
        yield from execute_step(env, case_id, variant, activity, resource_name, resources, event_log, case_arrival_time, rng)


def generate_arrivals(env, resources, event_log):
    """Generate case arrivals based on observed pattern."""
    rng = np.random.default_rng()
    
    case_id_counter = 0
    variant_names = list(VARIANT_PROBS.keys())
    variant_probs = list(VARIANT_PROBS.values())
    
    # First case arrives at time 0
    t = 0.0
    while t < SIMULATION_TIME:
        # Generate inter-arrival time
        base_rate = 38 / 10800  # cases per second
        rate = base_rate * ARRIVAL_RATE_SCALE
        inter_arrival = rng.exponential(1.0 / rate)
        t += inter_arrival
        
        if t >= SIMULATION_TIME:
            break
        
        # Select variant
        variant = rng.choice(variant_names, p=variant_probs)
        routing = VARIANTS[variant]
        
        # Create case
        case_id = f"case_{case_id_counter}"
        case_id_counter += 1
        
        # Start processing
        env.process(process_case(env, case_id, variant, routing, resources, event_log, t))
        
        # Yield to allow other processes to run
        yield env.timeout(0)


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    random.seed(seed)
    np.random.seed(seed)
    
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures = FAILURES_ENABLED
    
    env = simpy.Environment()
    
    resources = {}
    for name, capacity in RESOURCE_CAPACITIES.items():
        resources[name] = simpy.Resource(env, capacity=capacity)
    
    event_log = []
    
    env.process(generate_arrivals(env, resources, event_log))
    env.run(until=sim_time)
    
    df = pd.DataFrame(event_log)
    
    columns = [
        "case_id", "variant", "activity", "resource",
        "case_arrival", "queue_enter", "time:timestamp",
        "operation_end_time", "lifecycle:state"
    ]
    df = df[columns]
    
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"\nActivity distribution:")
    print(df.groupby('activity').size().sort_values(ascending=False))
    print(f"\nVariant distribution:")
    print(df.groupby('variant').size().sort_values(ascending=False))
    print(f"\nFailure rate: {(df['lifecycle:state'] == 'failure').mean():.3f}")
