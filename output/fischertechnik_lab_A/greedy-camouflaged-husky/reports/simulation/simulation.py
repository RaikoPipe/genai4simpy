"""
Discrete-event simulation of the manufacturing system from event_log.csv.

Model structure:
- 9 product variants (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107)
- Each variant has a fixed sequence of activities with specific resources
- Resources: hbw_1, hbw_2, vgr_1, vgr_2, ov_1, ov_2, mm_1, mm_2, sm_1, sm_2, dm_2, wt_1, wt_2, pm_1, hw_1
- Service times: lognormal distributions fitted to observed data
- Failures: per-activity failure rates (vgr, hbw/store_empty_bucket, hbw/unload)
- Arrival process: initial burst of 8 cases, then subsequent arrivals with gaps
"""

import random
import numpy as np
import pandas as pd
import simpy

# =============================================================================
# RESOURCE CAPACITIES
# =============================================================================
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "ov_1": 1, "ov_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "dm_2": 1,
    "wt_1": 1, "wt_2": 1,
    "pm_1": 1,
    "hw_1": 1,
}

# =============================================================================
# SIMULATION TIME (seconds)
# =============================================================================
SIMULATION_TIME = 3200.0

# =============================================================================
# ARRIVAL RATE SCALE
# =============================================================================
ARRIVAL_RATE_SCALE = 1.0

# =============================================================================
# FAILURES ENABLED
# =============================================================================
FAILURES_ENABLED = True

# =============================================================================
# VARIANT ROUTES: variant -> list of (activity, resource)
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
    ],
    "WF_104": [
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
        ("/vgr/pick_up_and_transport", "vgr_1"),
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
        ("/ov/burn", "ov_2"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/hbw/get_empty_bucket", "hbw_1"),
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
# SERVICE TIME DISTRIBUTIONS: activity -> (shape, scale) for lognormal
# =============================================================================
SERVICE_DISTRIBUTIONS = {
    "/dm/cylindrical_drill":      (0.085, 23.907),
    "/dm/lower":                  (0.009, 14.007),
    "/hbw/get_empty_bucket":      (0.123, 36.774),
    "/hbw/store":                 (0.084, 37.851),
    "/hbw/store_empty_bucket":    (0.095, 39.252),
    "/hbw/unload":                (0.136, 38.919),
    "/hw/human_review":           (1.425, 5.547),
    "/mm/deburr":                 (0.023, 14.459),
    "/mm/drill":                  (0.527, 12.879),
    "/mm/mill":                   (0.387, 6.084),
    "/mm/transport_from_to":      (0.021, 12.865),
    "/ov/burn":                   (0.216, 29.456),
    "/ov/temper":                 (0.001, 51.537),
    "/pm/punch_gill":             (0.1, 27.5),
    "/pm/punch_recesses":         (0.008, 23.640),
    "/pm/punch_ribbing":          (0.141, 27.122),
    "/sm/sort":                   (1.180, 18.187),
    "/sm/transport":              (0.163, 17.293),
    "/vgr/pick_up_and_transport": (0.333, 39.912),
    "/wt/pick_up_and_transport":  (0.054, 27.337),
}

# =============================================================================
# FAILURE RATES: activity -> failure probability
# =============================================================================
FAILURE_RATES = {
    "/vgr/pick_up_and_transport": 0.091,
    "/hbw/store_empty_bucket": 0.133,
    "/hbw/unload": 0.059,
}

# =============================================================================
# ARRIVAL TIMES (observed, relative to t0)
# =============================================================================
OBSERVED_ARRIVAL_TIMES = [
    0.0, 0.9, 2.6, 4.0, 4.7, 5.5, 6.0, 6.9,  # initial burst of 8
    640.4, 1440.4, 1758.2, 1760.6, 1899.7, 1900.4, 1993.8, 1999.3, 2001.3, 2282.2,
]

# =============================================================================
# VARIANT ASSIGNMENT (observed order)
# =============================================================================
OBSERVED_VARIANTS = [
    "WF_101", "WF_102", "WF_103", "WF_105", "WF_1106", "WF_1107", "WF_108", "WF_109",
    "WF_104", "WF_1106", "WF_103", "WF_105", "WF_101", "WF_102", "WF_1107", "WF_104", "WF_108", "WF_109",
]


def _sample_service_time(activity, rng):
    """Sample a service time from the lognormal distribution for the given activity."""
    if activity in SERVICE_DISTRIBUTIONS:
        shape, scale = SERVICE_DISTRIBUTIONS[activity]
        return rng.lognormal(mean=np.log(scale) - 0.5 * shape**2, sigma=shape)
    else:
        # Default: exponential with mean 30s
        return rng.exponential(30.0)


def _should_fail(activity, rng):
    """Determine if an activity attempt should fail."""
    if not FAILURES_ENABLED:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return rng.random() < rate


def _generate_arrival_times(scale):
    """Generate arrival times based on observed pattern, scaled by ARRIVAL_RATE_SCALE."""
    times = list(OBSERVED_ARRIVAL_TIMES)
    if scale != 1.0:
        times = [t / scale for t in times]
    return times


def _generate_variants():
    """Generate variant assignments based on observed pattern."""
    return list(OBSERVED_VARIANTS)


def run_single_replication(seed):
    """Run a single replication of the simulation.
    
    Args:
        seed: Random seed for reproducibility.
        
    Returns:
        DataFrame with one row per executed attempt.
    """
    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    global FAILURES_ENABLED
    FAILURES_ENABLED = failures_enabled
    
    # Create environment
    env = simpy.Environment()
    
    # Create resources
    resources = {}
    for name, capacity in RESOURCE_CAPACITIES.items():
        resources[name] = simpy.Resource(env, capacity=capacity)
    
    # Event log
    event_log = []
    
    # Generate arrival times and variants
    arrival_times = _generate_arrival_times(arrival_scale)
    variants = _generate_variants()
    
    # Create cases
    for i, (arrival_time, variant) in enumerate(zip(arrival_times, variants)):
        case_id = f"case_{i}"
        route = VARIANT_ROUTES[variant]
        env.process(_run_case(env, case_id, variant, route, arrival_time, resources, event_log, rng))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Convert to DataFrame
    df = pd.DataFrame(event_log)
    if len(df) == 0:
        return pd.DataFrame(columns=[
            "case_id", "variant", "activity", "resource",
            "case_arrival", "queue_enter", "time:timestamp",
            "operation_end_time", "lifecycle:state"
        ])
    
    return df


def _run_case(env, case_id, variant, route, arrival_time, resources, event_log, rng):
    """Run a single case through its route."""
    # Wait for arrival time
    if arrival_time > 0:
        yield env.timeout(arrival_time)
    
    case_arrival = env.now
    
    # Execute each activity in the route
    for activity, resource_name in route:
        resource = resources[resource_name]
        
        # Retry loop
        while True:
            queue_enter = env.now
            
            # Request resource
            with resource.request() as req:
                yield req
                service_start = env.now
                
                # Sample service time
                service_time = _sample_service_time(activity, rng)
                service_end = service_start + service_time
                
                # Wait for service
                yield env.timeout(service_time)
                
                # Determine outcome
                failed = _should_fail(activity, rng)
                outcome = "failure" if failed else "success"
                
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
                    "lifecycle:state": outcome,
                })
                
                # If successful, move to next activity
                if not failed:
                    break


if __name__ == "__main__":
    # Run a single replication for testing
    df = run_single_replication(42)
    print(f"Events: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Success: {(df['lifecycle:state'] == 'success').sum()}")
    print(f"Failure: {(df['lifecycle:state'] == 'failure').sum()}")
    
    # Compare with observed data
    obs = pd.read_csv("data/event_log.csv")
    obs["time:timestamp"] = pd.to_datetime(obs["time:timestamp"])
    obs["operation_end_time"] = pd.to_datetime(obs["operation_end_time"])
    t0 = obs["time:timestamp"].min()
    obs["t_start"] = (obs["time:timestamp"] - t0).dt.total_seconds()
    obs["t_end"] = (obs["operation_end_time"] - t0).dt.total_seconds()
    
    starts = obs[obs["lifecycle:transition"] == "start"]
    completes = obs[obs["lifecycle:transition"] == "complete"]
    merged = starts.merge(completes[["identifier:id", "lifecycle:state"]], on="identifier:id", how="left")
    merged["service_time"] = merged["t_end"] - merged["t_start"]
    merged["queue_time"] = merged["t_start"] - merged.groupby("case")["t_start"].transform("min")
    
    print(f"\n=== COMPARISON ===")
    print(f"Observed events: {len(merged)}")
    print(f"Simulated events: {len(df)}")
    print(f"Observed mean service time: {merged['service_time'].mean():.1f}s")
    print(f"Simulated mean service time: {(df['operation_end_time'] - df['time:timestamp']).mean():.1f}s")
    print(f"Observed mean queue time: {merged['queue_time'].mean():.1f}s")
    print(f"Simulated mean queue time: {(df['time:timestamp'] - df['queue_enter']).mean():.1f}s")
