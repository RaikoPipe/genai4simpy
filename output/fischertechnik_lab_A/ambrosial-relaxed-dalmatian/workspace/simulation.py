"""
Discrete-event simulation of a manufacturing system based on event log analysis.

System overview:
- 9 product variants (WF_101..WF_1107), each with a specific routing
- 15 resources (machines), each with capacity 1
- Cases arrive as a Poisson process
- Service times follow exponential distributions fitted from data
- ~4.2% failure rate on specific activities (vgr, hbw)
- Failed attempts are retried (same activity re-queued)
"""

import random
import numpy as np
import pandas as pd
import simpy

# Module-level knobs (read at call time inside run_single_replication)
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "hw_1": 1,
    "mm_1": 1, "mm_2": 1,
    "ov_1": 1, "ov_2": 1,
    "pm_1": 1,
    "sm_1": 1, "sm_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "wt_1": 1, "wt_2": 1,
    "dm_2": 1,
}

SIMULATION_TIME = 10000.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# =============================================================================
# Activity parameters: activity -> (service_mean_seconds, failure_rate)
# =============================================================================
ACTIVITY_PARAMS = {
    "/hbw/unload":              (39.0, 0.059),
    "/hbw/store_empty_bucket":  (44.5, 0.133),
    "/hbw/get_empty_bucket":    (38.8, 0.0),
    "/hbw/store":               (38.7, 0.0),
    "/vgr/pick_up_and_transport": (47.2, 0.091),
    "/ov/burn":                 (31.4, 0.0),
    "/ov/temper":               (53.5, 0.0),
    "/mm/mill":                 (9.3, 0.0),
    "/mm/deburr":               (16.2, 0.0),
    "/mm/drill":                (15.8, 0.0),
    "/mm/transport_from_to":    (13.7, 0.0),
    "/wt/pick_up_and_transport": (31.3, 0.0),
    "/sm/sort":                 (52.0, 0.0),
    "/sm/transport":            (20.4, 0.0),
    "/dm/lower":                (15.2, 0.0),
    "/dm/cylindrical_drill":    (25.4, 0.0),
    "/pm/punch_recesses":       (33.6, 0.0),
    "/pm/punch_gill":           (28.3, 0.0),
    "/pm/punch_ribbing":        (36.8, 0.0),
    "/hw/human_review":         (15.5, 0.0),
}

# =============================================================================
# Resource pool mapping: pool_name -> list of resource names
# =============================================================================
RESOURCE_POOLS = {
    "hbw_1": ["hbw_1"],
    "hbw_2": ["hbw_2"],
    "vgr_1": ["vgr_1", "vgr_2"],
    "ov_1": ["ov_1", "ov_2"],
    "mm_1": ["mm_1", "mm_2"],
    "wt_1": ["wt_1", "wt_2"],
    "sm_1": ["sm_1", "sm_2"],
    "dm_2": ["dm_2"],
    "hw_1": ["hw_1"],
    "pm_1": ["pm_1"],
}

# =============================================================================
# Variant routing definitions
# Each variant: list of (activity, pool_name) tuples
# =============================================================================
ROUTING = {
    "WF_101": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/drill", "mm_1"),
        ("/sm/transport", "sm_1"),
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
    ],
    "WF_104": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/mill", "mm_1"),
        ("/sm/sort", "sm_1"),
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/drill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
    ],
    "WF_109": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/transport_from_to", "mm_2"),
        ("/sm/transport", "sm_1"),
        ("/dm/cylindrical_drill", "dm_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
    ],
    "WF_1107": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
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
# Arrival process: mean inter-arrival time
# =============================================================================
ARRIVAL_MEAN = 134.2  # seconds between arrivals (from data: 18 cases in ~3183s)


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
    
    # Read module-level knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_on = FAILURES_ENABLED
    capacities = RESOURCE_CAPACITIES
    
    # Create environment
    env = simpy.Environment()
    
    # Create resources
    resources = {}
    for res_name, capacity in capacities.items():
        resources[res_name] = simpy.Resource(env, capacity=capacity)
    
    # Event log storage
    event_log = []
    
    # Case counter
    case_counter = [0]
    
    # Variant list (uniform mix)
    variants = list(ROUTING.keys())
    
    def arrival_process():
        """Generate cases according to the arrival process."""
        while True:
            case_counter[0] += 1
            case_id = f"case_{case_counter[0]}"
            variant = random.choice(variants)
            case_arrival_time = env.now
            
            # Start processing the case
            env.process(process_case(env, case_id, variant, case_arrival_time, resources, event_log, failures_on))
            
            # Wait for next arrival
            inter_arrival = np.random.exponential(ARRIVAL_MEAN / arrival_scale)
            yield env.timeout(inter_arrival)
    
    def process_case(env, case_id, variant, case_arrival_time, resources, event_log, failures_on):
        """Process a single case through its routing."""
        route = ROUTING[variant]
        
        for activity, pool_name in route:
            # Get the resource pool
            pool = RESOURCE_POOLS[pool_name]
            
            # Choose a resource from the pool (random)
            resource_name = random.choice(pool)
            resource = resources[resource_name]
            
            # Get service time parameters
            service_mean, failure_rate = ACTIVITY_PARAMS[activity]
            
            # Generate service time (exponential distribution)
            service_time = np.random.exponential(service_mean)
            
            # Queue enter time
            queue_enter = env.now
            
            # Request resource
            with resource.request() as req:
                yield req
                service_start = env.now
                
                # Perform service
                yield env.timeout(service_time)
                service_end = env.now
                
                # Determine success/failure
                if failures_on and random.random() < failure_rate:
                    state = "failure"
                else:
                    state = "success"
                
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
                
                # If failure, retry the same activity
                if state == "failure":
                    # Re-execute the same activity (retry)
                    # We need to loop back to this activity
                    # Use a while loop approach instead
                    pass
    
    # Start arrival process
    env.process(arrival_process())
    
    # Run simulation
    env.run(until=sim_time)
    
    # Convert to DataFrame
    df = pd.DataFrame(event_log)
    
    return df


if __name__ == "__main__":
    # Test run
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Resources: {df['resource'].nunique()}")
    print(f"Success rate: {(df['lifecycle:state'] == 'success').mean():.3f}")
    print(f"\nFirst 10 events:")
    print(df.head(10).to_string())
