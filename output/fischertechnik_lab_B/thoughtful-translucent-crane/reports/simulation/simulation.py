"""
Discrete-event simulation of the manufacturing system from the event log.
"""

import random
import numpy as np
import pandas as pd
import simpy

# Module-level knobs (read at call time inside run_single_replication)
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "wt_1": 1, "wt_2": 1,
    "mm_1": 1, "mm_2": 1,
    "ov_1": 1, "ov_2": 1,
    "sm_1": 1, "sm_2": 1,
    "pm_1": 1,
    "dm_2": 1,
    "hw_1": 1,
}

SIMULATION_TIME: float = 5200.0
ARRIVAL_RATE_SCALE: float = 1.0
FAILURES_ENABLED: bool = True

# --- Routing per variant (most common path) ---
VARIANT_ROUTING = {
    "WF_101": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport", "/ov/burn", "/ov/temper",
        "/wt/pick_up_and_transport", "/mm/mill", "/mm/deburr", "/sm/sort",
        "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_102": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/ov/burn", "/wt/pick_up_and_transport", "/mm/drill",
        "/sm/transport", "/dm/lower",
        "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_103": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport", "/ov/burn", "/ov/temper",
        "/wt/pick_up_and_transport", "/mm/mill", "/mm/deburr",
        "/sm/transport", "/pm/punch_recesses",
        "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_104": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/ov/burn", "/wt/pick_up_and_transport", "/mm/mill", "/sm/sort",
        "/vgr/pick_up_and_transport", "/vgr/pick_up_and_transport",
        "/wt/pick_up_and_transport", "/mm/deburr", "/sm/transport",
        "/pm/punch_gill", "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_105": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport", "/ov/burn",
        "/wt/pick_up_and_transport", "/mm/deburr", "/sm/sort",
        "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_108": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/ov/burn", "/wt/pick_up_and_transport", "/mm/drill", "/mm/deburr",
        "/sm/sort", "/vgr/pick_up_and_transport", "/vgr/pick_up_and_transport",
        "/hw/human_review",
    ],
    "WF_109": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport", "/ov/burn", "/ov/temper",
        "/wt/pick_up_and_transport", "/mm/mill", "/mm/deburr",
        "/sm/transport", "/pm/punch_ribbing",
        "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_1106": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/ov/burn", "/wt/pick_up_and_transport", "/mm/deburr",
        "/sm/transport", "/dm/cylindrical_drill",
        "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
    "WF_1107": [
        "/hbw/unload", "/vgr/pick_up_and_transport", "/hbw/store_empty_bucket",
        "/vgr/pick_up_and_transport", "/ov/burn",
        "/wt/pick_up_and_transport", "/mm/transport_from_to",
        "/sm/transport", "/pm/punch_ribbing",
        "/vgr/pick_up_and_transport", "/hw/human_review",
    ],
}

# Variant mix (from observed data)
VARIANT_MIX = {
    "WF_101": 6/38, "WF_102": 5/38, "WF_103": 5/38, "WF_104": 5/38,
    "WF_105": 4/38, "WF_108": 3/38, "WF_109": 4/38, "WF_1106": 4/38, "WF_1107": 2/38,
}

# Resource allocation per activity (resource -> probability)
RESOURCE_ALLOC = {
    "/hbw/unload": {"hbw_2": 1.0},
    "/hbw/store_empty_bucket": {"hbw_2": 0.97, "hbw_1": 0.03},
    "/hbw/get_empty_bucket": {"hbw_1": 1.0},
    "/hbw/store": {"hbw_1": 1.0},
    "/vgr/pick_up_and_transport": {"vgr_1": 0.67, "vgr_2": 0.33},
    "/wt/pick_up_and_transport": {"wt_1": 0.66, "wt_2": 0.34},
    "/mm/mill": {"mm_1": 0.79, "mm_2": 0.21},
    "/mm/deburr": {"mm_1": 0.84, "mm_2": 0.16},
    "/mm/drill": {"mm_2": 1.0},
    "/mm/transport_from_to": {"mm_2": 0.67, "mm_1": 0.33},
    "/ov/burn": {"ov_1": 0.64, "ov_2": 0.36},
    "/ov/temper": {"ov_1": 1.0},
    "/sm/sort": {"sm_1": 0.63, "sm_2": 0.37},
    "/sm/transport": {"sm_1": 0.62, "sm_2": 0.38},
    "/pm/punch_gill": {"pm_1": 1.0},
    "/pm/punch_recesses": {"pm_1": 1.0},
    "/pm/punch_ribbing": {"pm_1": 1.0},
    "/dm/cylindrical_drill": {"dm_2": 1.0},
    "/dm/lower": {"dm_2": 1.0},
    "/hw/human_review": {"hw_1": 1.0},
}

# Service time distribution parameters (gamma: shape, scale)
SERVICE_PARAMS = {
    "/dm/cylindrical_drill": (170.190, 0.181),
    "/dm/lower": (22963.816, 0.001),
    "/hbw/get_empty_bucket": (69.520, 0.567),
    "/hbw/store": (197.068, 0.191),
    "/hbw/store_empty_bucket": (23.728, 1.557),
    "/hbw/unload": (1.504, 25.124),
    "/hw/human_review": (0.510, 40.989),
    "/mm/deburr": (617.727, 0.023),
    "/mm/drill": (4.027, 2.763),
    "/mm/mill": (4.564, 1.668),
    "/mm/transport_from_to": (10.083, 1.554),
    "/ov/burn": (3.337, 10.233),
    "/ov/temper": (1810.878, 0.029),
    "/pm/punch_gill": (5417.969, 0.005),
    "/pm/punch_recesses": (20325.914, 0.001),
    "/pm/punch_ribbing": (62.792, 0.394),
    "/sm/sort": (4.563, 3.093),
    "/sm/transport": (10.728, 1.852),
    "/vgr/pick_up_and_transport": (7.744, 4.908),
    "/wt/pick_up_and_transport": (286.447, 0.095),
}

# Failure rates per activity
FAILURE_RATES = {
    "/hbw/store_empty_bucket": 0.054,
    "/hbw/unload": 0.053,
    "/vgr/pick_up_and_transport": 0.008,
    "/wt/pick_up_and_transport": 0.098,
}

# Inter-arrival time parameters (gamma: shape, scale)
IA_SHAPE = 0.27
IA_SCALE = 527.2


def sample_service_time(activity):
    """Sample a service time for the given activity using gamma distribution."""
    shape, scale = SERVICE_PARAMS.get(activity, (1.0, 10.0))
    return max(0.1, np.random.gamma(shape, scale))


def select_resource(activity):
    """Select a resource for the given activity based on observed proportions."""
    alloc = RESOURCE_ALLOC[activity]
    resources = list(alloc.keys())
    probs = list(alloc.values())
    return np.random.choice(resources, p=probs)


def should_fail(activity):
    """Determine if the activity should fail."""
    if not FAILURES_ENABLED:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return random.random() < rate


def generate_arrivals(env, case_counter):
    """Generate case arrivals."""
    t = 0.0
    while True:
        # Sample inter-arrival time
        ia = np.random.gamma(IA_SHAPE, IA_SCALE)
        ia = max(0.1, ia / ARRIVAL_RATE_SCALE)
        t += ia
        if t > SIMULATION_TIME:
            break
        # Select variant
        variants = list(VARIANT_MIX.keys())
        probs = list(VARIANT_MIX.values())
        variant = np.random.choice(variants, p=probs)
        case_id = f"case_{case_counter[0]}"
        case_counter[0] += 1
        env.process(run_case(env, case_id, variant, t))
        yield env.timeout(ia)


def run_case(env, case_id, variant, arrival_time):
    """Run a case through the system."""
    routing = VARIANT_ROUTING[variant]
    
    for activity in routing:
        resource_name = select_resource(activity)
        resource = env.resources[resource_name]
        
        # Queue for resource
        queue_enter = env.now
        
        with resource.request() as req:
            yield req
            service_start = env.now
            
            # Sample service time
            service_time = sample_service_time(activity)
            
            # Execute service
            yield env.timeout(service_time)
            service_end = env.now
            
            # Determine success/failure
            failed = should_fail(activity)
            state = "failure" if failed else "success"
            
            # Record event
            env.events.append({
                "case_id": case_id,
                "variant": variant,
                "activity": activity,
                "resource": resource_name,
                "case_arrival": arrival_time,
                "queue_enter": queue_enter,
                "time:timestamp": service_start,
                "operation_end_time": service_end,
                "lifecycle:state": state,
            })
            
            # If failed, retry
            if failed:
                # Retry the same activity
                retry_resource = select_resource(activity)
                retry_queue_enter = env.now
                
                with env.resources[retry_resource].request() as req2:
                    yield req2
                    retry_start = env.now
                    
                    retry_time = sample_service_time(activity)
                    yield env.timeout(retry_time)
                    retry_end = env.now
                    
                    # Retry always succeeds (simplification)
                    env.events.append({
                        "case_id": case_id,
                        "variant": variant,
                        "activity": activity,
                        "resource": retry_resource,
                        "case_arrival": arrival_time,
                        "queue_enter": retry_queue_enter,
                        "time:timestamp": retry_start,
                        "operation_end_time": retry_end,
                        "lifecycle:state": "success",
                    })


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    random.seed(seed)
    np.random.seed(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    capacities = dict(RESOURCE_CAPACITIES)
    
    env = simpy.Environment()
    
    # Create resources
    env.resources = {}
    for name, cap in capacities.items():
        env.resources[name] = simpy.Resource(env, capacity=cap)
    
    env.events = []
    case_counter = [0]
    
    # Start arrivals
    env.process(generate_arrivals(env, case_counter))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Return event log
    return pd.DataFrame(env.events)


if __name__ == "__main__":
    # Demo run
    df = run_single_replication(42)
    print(f"Generated {len(df)} events")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Resources: {df['resource'].nunique()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    
    # Compare with observed data
    df_obs = pd.read_csv("data/event_log.csv")
    for col in ['time:timestamp', 'operation_end_time']:
        df_obs[col] = pd.to_datetime(df_obs[col], format='mixed', utc=True)
    
    df_start = df_obs[df_obs['lifecycle:transition'] == 'start'].copy()
    df_start['service_time'] = (df_start['operation_end_time'] - df_start['time:timestamp']).dt.total_seconds()
    
    print(f"\nObserved: {len(df_start)} start events, {df_obs['case'].nunique()} cases")
    print(f"Simulated: {len(df)} events, {df['case_id'].nunique()} cases")
    
    # Compare service times
    print("\n=== Service Time Comparison ===")
    for act in sorted(df['activity'].unique()):
        sim_times = df[df['activity'] == act]['operation_end_time'] - df[df['activity'] == act]['time:timestamp']
        obs_times = df_start[df_start['concept:name'] == act]['service_time']
        if len(obs_times) > 0:
            print(f"{act}: sim={sim_times.mean():.1f}, obs={obs_times.mean():.1f}")
