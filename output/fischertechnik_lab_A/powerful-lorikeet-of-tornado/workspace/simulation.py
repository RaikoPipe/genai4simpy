"""
Discrete-event simulation of the manufacturing system from the event log.
"""

import random
import numpy as np
import pandas as pd
import simpy
from typing import List, Dict, Tuple, Optional

# Module-level knobs (read at call time inside run_single_replication)
RESOURCE_CAPACITIES: Dict[str, int] = {
    "hbw_1": 1,
    "ov_1": 1,
    "mm_1": 1,
    "dm_1": 1,
    "pm_1": 1,
    "sm_1": 1,
    "wt_1": 1,
    "vgr_1": 1,
    "vgr_2": 1,
    "hw_1": 1,
}

SIMULATION_TIME: float = 3183.0
ARRIVAL_RATE_SCALE: float = 1.0
FAILURES_ENABLED: bool = True

# Variant routing: list of (activity, resource) tuples
# Based on observed data analysis
VARIANT_ROUTING: Dict[str, List[Tuple[str, str]]] = {
    "WF_101": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/ov/burn", "ov_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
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
    "WF_102": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/ov/burn", "ov_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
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
    "WF_103": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/ov/burn", "ov_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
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
    "WF_104": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/ov/burn", "ov_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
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
    "WF_105": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/ov/burn", "ov_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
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
    "WF_108": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/ov/burn", "ov_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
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
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/ov/burn", "ov_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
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
    "WF_1106": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/ov/burn", "ov_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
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
    "WF_1107": [
        ("/hbw/unload", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/ov/burn", "ov_1"),
        ("/hbw/store_empty_bucket", "hbw_1"),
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
}

# Service time distributions: (distribution_type, params)
# Based on observed data analysis
SERVICE_TIME_PARAMS: Dict[str, Tuple[str, Tuple]] = {
    "/hbw/unload": ("uniform", (20.0, 55.0)),
    "/vgr/pick_up_and_transport": ("uniform", (15.0, 65.0)),
    "/ov/burn": ("uniform", (22.0, 42.0)),
    "/hbw/store_empty_bucket": ("uniform", (33.0, 55.0)),
    "/wt/pick_up_and_transport": ("uniform", (25.0, 30.0)),
    "/mm/drill": ("uniform", (5.0, 21.0)),
    "/mm/deburr": ("uniform", (13.5, 15.5)),
    "/sm/sort": ("uniform", (8.0, 22.0)),
    "/hw/human_review": ("uniform", (0.5, 65.0)),
    "/hbw/get_empty_bucket": ("uniform", (31.0, 49.0)),
    "/hbw/store": ("uniform", (35.0, 43.0)),
}

# Failure rates per activity (based on observed data)
FAILURE_RATES: Dict[str, float] = {
    "/hbw/unload": 0.0,
    "/vgr/pick_up_and_transport": 0.0,
    "/ov/burn": 0.0,
    "/hbw/store_empty_bucket": 0.0,
    "/wt/pick_up_and_transport": 0.0,
    "/mm/drill": 0.0,
    "/mm/deburr": 0.0,
    "/sm/sort": 0.0,
    "/hw/human_review": 0.0,
    "/hbw/get_empty_bucket": 0.0,
    "/hbw/store": 0.0,
}

# Variant distribution (based on observed data)
VARIANT_WEIGHTS = {
    "WF_101": 2,
    "WF_102": 2,
    "WF_103": 2,
    "WF_104": 2,
    "WF_105": 2,
    "WF_108": 2,
    "WF_109": 2,
    "WF_1106": 2,
    "WF_1107": 2,
}

# Arrival times (based on observed data)
# First batch: 8 cases near-simultaneous
# Second batch: 6 cases
# Third batch: 4 cases
ARRIVAL_TIMES = [
    0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,  # First batch: 8 cases
    100.0, 200.0, 300.0, 400.0, 500.0, 600.0,  # Second batch: 6 cases
    700.0, 800.0, 900.0, 1000.0,  # Third batch: 4 cases
]


def sample_service_time(activity: str, rng: np.random.Generator) -> float:
    """Sample a service time for the given activity."""
    if activity not in SERVICE_TIME_PARAMS:
        return 10.0
    dist_type, params = SERVICE_TIME_PARAMS[activity]
    if dist_type == "uniform":
        return rng.uniform(params[0], params[1])
    elif dist_type == "deterministic":
        return params[0]
    else:
        return 10.0


def sample_failure(activity: str, rng: np.random.Generator, failures_enabled: bool) -> bool:
    """Sample whether the activity fails."""
    if not failures_enabled:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return rng.random() < rate


def generate_arrivals(env: simpy.Environment, rng: np.random.Generator, 
                      rate_scale: float) -> List[Tuple[float, str]]:
    """Generate arrival times and variants."""
    arrivals = []
    variants = list(VARIANT_WEIGHTS.keys())
    weights = list(VARIANT_WEIGHTS.values())
    total_weight = sum(weights)
    probs = [w / total_weight for w in weights]
    
    # Use observed arrival pattern
    for t in ARRIVAL_TIMES:
        t_scaled = t / rate_scale
        variant = rng.choice(variants, p=probs)
        arrivals.append((t_scaled, variant))
    
    return arrivals


def process_case(env: simpy.Environment, case_id: str, variant: str, 
                 case_arrival: float, resources: Dict[str, simpy.Resource],
                 event_log: List[Dict], rng: np.random.Generator,
                 failures_enabled: bool):
    """Process a single case through the manufacturing system."""
    routing = VARIANT_ROUTING.get(variant, [])
    
    for step_idx, (activity, resource_name) in enumerate(routing):
        resource = resources[resource_name]
        
        # Queue enter time
        queue_enter = env.now
        
        # Request resource
        with resource.request() as req:
            yield req
            service_start = env.now
            
            # Sample service time
            service_time = sample_service_time(activity, rng)
            
            # Check for failure
            failed = sample_failure(activity, rng, failures_enabled)
            
            # Execute service
            yield env.timeout(service_time)
            service_end = env.now
            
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
                "lifecycle:state": "failure" if failed else "success",
            })
            
            # If failed, retry
            if failed:
                # Retry with same activity
                retry_queue_enter = env.now
                with resource.request() as req2:
                    yield req2
                    retry_service_start = env.now
                    retry_service_time = sample_service_time(activity, rng)
                    yield env.timeout(retry_service_time)
                    retry_service_end = env.now
                    
                    event_log.append({
                        "case_id": case_id,
                        "variant": variant,
                        "activity": activity,
                        "resource": resource_name,
                        "case_arrival": case_arrival,
                        "queue_enter": retry_queue_enter,
                        "time:timestamp": retry_service_start,
                        "operation_end_time": retry_service_end,
                        "lifecycle:state": "success",
                    })


def run_single_replication(seed: int) -> pd.DataFrame:
    """Run a single replication of the simulation."""
    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
    # Read knobs at call time
    capacities = dict(RESOURCE_CAPACITIES)
    sim_time = float(SIMULATION_TIME)
    rate_scale = float(ARRIVAL_RATE_SCALE)
    failures = bool(FAILURES_ENABLED)
    
    # Create environment
    env = simpy.Environment()
    
    # Create resources
    resources = {}
    for name, cap in capacities.items():
        resources[name] = simpy.Resource(env, capacity=cap)
    
    # Event log
    event_log = []
    
    # Generate arrivals
    arrivals = generate_arrivals(env, rng, rate_scale)
    
    # Schedule cases
    for arrival_time, variant in arrivals:
        case_id = f"case_{len(event_log)}"
        env.process(process_case(env, case_id, variant, arrival_time, 
                                resources, event_log, rng, failures))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Return event log
    return pd.DataFrame(event_log)


if __name__ == "__main__":
    # Demo run
    df = run_single_replication(42)
    print(f"Generated {len(df)} events")
    print(f"Columns: {list(df.columns)}")
    print(f"\nFirst 5 rows:")
    print(df.head())
    print(f"\nLast 5 rows:")
    print(df.tail())
    print(f"\nVariant distribution:")
    print(df["variant"].value_counts())
    print(f"\nActivity distribution:")
    print(df["activity"].value_counts())
    print(f"\nResource utilisation:")
    for resource_name in RESOURCE_CAPACITIES:
        resource_events = df[df["resource"] == resource_name]
        if len(resource_events) > 0:
            total_service = (resource_events["operation_end_time"] - resource_events["time:timestamp"]).sum()
            print(f"  {resource_name}: {total_service:.1f}s service time")
