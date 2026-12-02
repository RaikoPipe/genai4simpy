"""
Discrete-event simulation of the manufacturing system.
Produces an event log matching the structure of data/event_log.csv.
"""

import simpy
import pandas as pd
import numpy as np
import random

# ============================================================================
# Module-level knobs (read at call time inside run_single_replication)
# ============================================================================
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "ov_1": 1, "ov_2": 1,
    "wt_1": 1, "wt_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "pm_1": 1,
    "hw_1": 1,
    "dm_2": 1,
}

SIMULATION_TIME = 5429.17  # seconds (observation window)
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ============================================================================
# Service time distributions (fitted from observed start events)
# Format: (distribution_type, params_for_np.random)
# ============================================================================
SERVICE_DISTRIBUTIONS = {
    "/hbw/unload":            ("lognorm", (0.28, 0, 36.18)),
    "/hbw/store_empty_bucket": ("lognorm", (0.10, 0, 37.01)),
    "/hbw/get_empty_bucket":  ("lognorm", (0.11, 0, 38.38)),
    "/hbw/store":             ("lognorm", (0.09, 0, 37.20)),
    "/ov/burn":               ("lognorm", (0.20, 0, 30.45)),
    "/ov/temper":             ("const",   (51.72,)),
    "/vgr/pick_up_and_transport": ("lognorm", (0.33, 0, 36.37)),
    "/wt/pick_up_and_transport":  ("lognorm", (0.06, 0, 27.71)),
    "/mm/mill":               ("lognorm", (0.51, 0, 8.71)),
    "/mm/deburr":             ("lognorm", (0.70, 0, 17.05)),
    "/mm/drill":              ("lognorm", (0.66, 0, 13.71)),
    "/mm/transport_from_to":  ("const",   (12.35,)),
    "/sm/sort":               ("lognorm", (0.28, 0, 11.78)),
    "/sm/transport":          ("lognorm", (0.52, 0, 18.92)),
    "/pm/punch_gill":         ("const",   (26.56)),
    "/pm/punch_recesses":     ("const",   (23.75)),
    "/pm/punch_ribbing":      ("const",   (23.57)),
    "/hw/human_review":       ("lognorm", (1.28, 0, 41.30)),
    "/dm/lower":              ("const",   (13.84)),
    "/dm/drill":              ("lognorm", (0.40, 0, 27.13)),
    "/dm/cylindrical_drill":  ("lognorm", (0.30, 0, 43.0)),
}

# Failure rates per activity (from observed data: 5 failures / 379 attempts)
# All observed failures: 3x /hw/human_review (WF_104), 2x /mm/drill (WF_102)
FAILURE_RATES = {
    "/hw/human_review": 0.176,  # 3/17 human_review attempts failed
    "/mm/drill": 0.25,          # 2/8 drill attempts failed
}

# Variant proportions (from ALL cases in observed data)
VARIANT_NAMES = ["WF_101", "WF_102", "WF_103", "WF_104", "WF_105",
                 "WF_108", "WF_109", "WF_1106", "WF_1107"]
VARIANT_PROPORTIONS = {
    "WF_101": 4/47, "WF_102": 6/47, "WF_103": 6/47, "WF_104": 3/47,
    "WF_105": 4/47, "WF_108": 3/47, "WF_109": 3/47, "WF_1106": 6/47,
    "WF_1107": 4/47,
}

# Routing per variant: list of (activity, resource) tuples
# Based on completed cases from observed data
ROUTING = {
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
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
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
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/transport", "sm_1"),
        ("/pm/punch_gill", "pm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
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
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_1106": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_2"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/transport_from_to", "mm_2"),
        ("/sm/transport", "sm_2"),
        ("/dm/drill", "dm_2"),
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

# WF_104 rework routing (after human_review failure)
# Based on WF_104_18 observed rework path
WF_104_REWORK = [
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
]


def _sample_service_time(activity, rng):
    """Sample service time from fitted distribution."""
    if activity not in SERVICE_DISTRIBUTIONS:
        return 30.0
    dist_type, params = SERVICE_DISTRIBUTIONS[activity]
    if dist_type == "const":
        return float(params[0])
    elif dist_type == "lognorm":
        shape, loc, scale = params
        return float(rng.lognormal(mean=np.log(scale), sigma=shape, loc=loc))
    return 30.0


def _should_fail(activity, rng):
    """Determine if an activity fails."""
    if not FAILURES_ENABLED:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return bool(rng.random() < rate)


def run_single_replication(seed):
    """Run a single replication of the simulation.
    
    Args:
        seed: Random seed for reproducibility.
        
    Returns:
        pandas.DataFrame with one row per executed attempt.
    """
    # Seed random number generators
    random.seed(seed)
    rng = np.random.default_rng(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    
    # Create environment
    env = simpy.Environment()
    
    # Create resources from RESOURCE_CAPACITIES
    resources = {}
    for name, capacity in RESOURCE_CAPACITIES.items():
        resources[name] = simpy.Resource(env, capacity=capacity)
    
    # Event log collector
    event_log = []
    
    # Case counter
    case_counter = [0]
    
    def arrival_process():
        """Generate cases with exponential inter-arrival times."""
        while True:
            case_id = f"case_{case_counter[0]}"
            case_counter[0] += 1
            
            # Sample variant
            variants = list(VARIANT_PROPORTIONS.keys())
            probs = list(VARIANT_PROPORTIONS.values())
            variant = variants[rng.choice(len(variants), p=probs)]
            
            # Start case processing
            env.process(case_process(env, case_id, variant, resources, event_log, rng))
            
            # Inter-arrival time (exponential with mean ~145s)
            inter_arrival = float(rng.exponential(145.0)) / arrival_scale
            yield env.timeout(inter_arrival)
    
    def execute_step(env, case_id, variant, activity, resource_name,
                     resources, event_log, rng, case_arrival):
        """Execute a single step and return 'success' or 'failure'."""
        resource = resources[resource_name]
        
        # Queue enter time
        queue_enter = env.now
        
        # Request resource
        with resource.request() as req:
            yield req
            service_start = env.now
            
            # Sample service time
            service_time = _sample_service_time(activity, rng)
            
            # Execute service
            yield env.timeout(service_time)
            service_end = env.now
            
            # Determine success/failure
            failed = _should_fail(activity, rng)
            state = "failure" if failed else "success"
            
            # Log event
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
            
            return state
    
    def case_process(env, case_id, variant, resources, event_log, rng):
        """Process a single case through the system."""
        case_arrival = env.now
        
        # Get routing for this variant
        routing = ROUTING[variant]
        
        # Process each step
        for activity, resource_name in routing:
            result = yield from execute_step(
                env, case_id, variant, activity, resource_name,
                resources, event_log, rng, case_arrival
            )
            
            # Handle WF_104 rework loop
            if variant == "WF_104" and activity == "/hw/human_review" and result == "failure":
                # Rework: go through rework routing
                for rework_activity, rework_resource in WF_104_REWORK:
                    result = yield from execute_step(
                        env, case_id, variant, rework_activity, rework_resource,
                        resources, event_log, rng, case_arrival
                    )
                    if rework_activity == "/hw/human_review" and result == "success":
                        break
                # After rework, continue with remaining steps (get_empty_bucket, vgr, store)
                remaining = [
                    ("/hbw/get_empty_bucket", "hbw_1"),
                    ("/vgr/pick_up_and_transport", "vgr_1"),
                    ("/hbw/store", "hbw_1"),
                ]
                for act, res in remaining:
                    yield from execute_step(
                        env, case_id, variant, act, res,
                        resources, event_log, rng, case_arrival
                    )
                return  # Case complete after rework
            
            # Handle other failures (scrap - case ends)
            if result == "failure":
                return  # Case scrapped
    
    # Start arrival process
    env.process(arrival_process())
    
    # Run simulation
    env.run(until=sim_time)
    
    # Return event log
    return pd.DataFrame(event_log)


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Unique variants: {df['variant'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Resources: {df['resource'].nunique()}")
    print(f"Success rate: {(df['lifecycle:state'] == 'success').mean():.2%}")
    print(f"\nFirst 10 events:")
    print(df.head(10).to_string(index=False))
