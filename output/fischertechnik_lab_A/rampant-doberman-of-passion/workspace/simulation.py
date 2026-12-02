"""
Discrete-event simulation of the manufacturing system from event_log.csv.

Reproduces: throughput, flow times, waiting, utilisation, routing and failures.
"""

import random
import numpy as np
import pandas as pd
import simpy

# ── Module-level knobs (read at call time inside run_single_replication) ──
RESOURCE_CAPACITIES = {
    "vgr_1": 1, "vgr_2": 1, "sorter_1": 1, "dm_1": 1, "dm_2": 1,
    "pm_1": 1, "hbw_1": 1, "hbw_2": 1, "oven": 1,
    "human_workstation": 1, "waiting_platform": 1,
    "sink_1": 1, "sink_2": 1, "sink_3": 1, "dm_2_sink": 1,
}

SIMULATION_TIME: float = 10000.0
ARRIVAL_RATE_SCALE: float = 1.0
FAILURES_ENABLED: bool = True

# ── Variant definitions ──
# Each variant has a list of steps: (activity_name, resource, service_dist, failure_rate)
# service_dist = (dist_type, params) where dist_type is 'exp', 'norm', 'const', 'uniform'

VARIANT_ROUTES = {
    "WF_101": [
        ("sort", "sorter_1", ("norm", (50.15, 95.83)), 0.0),
        ("transport_to_mill", "vgr_2", ("norm", (17.52, 3.01)), 0.0),
        ("mill", "dm_1", ("norm", (14.46, 0.36)), 0.0),
        ("transport_to_ejection", "vgr_2", ("norm", (12.87, 0.39)), 0.0),
        ("transport_to_hbw", "vgr_1", ("norm", (20.82, 6.68)), 0.05),
        ("store_hbw", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
        ("get_empty_bucket", "vgr_1", ("norm", (38.0, 5.0)), 0.05),
        ("store_empty", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
    ],
    "WF_102": [
        ("sort", "sorter_1", ("norm", (50.15, 95.83)), 0.0),
        ("transport_to_mill", "vgr_2", ("norm", (17.52, 3.01)), 0.0),
        ("mill", "dm_1", ("norm", (14.46, 0.36)), 0.0),
        ("transport_to_ejection", "vgr_2", ("norm", (12.87, 0.39)), 0.0),
        ("transport_to_hbw", "vgr_1", ("norm", (20.82, 6.68)), 0.05),
        ("store_hbw", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
        ("get_empty_bucket", "vgr_1", ("norm", (38.0, 5.0)), 0.05),
        ("store_empty", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
    ],
    "WF_103": [
        ("sort", "sorter_1", ("norm", (50.15, 95.83)), 0.0),
        ("transport_to_mill", "vgr_2", ("norm", (17.52, 3.01)), 0.0),
        ("mill", "dm_1", ("norm", (14.46, 0.36)), 0.0),
        ("transport_to_ejection", "vgr_2", ("norm", (12.87, 0.39)), 0.0),
        ("transport_to_hbw", "vgr_1", ("norm", (20.82, 6.68)), 0.05),
        ("store_hbw", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
        ("get_empty_bucket", "vgr_1", ("norm", (38.0, 5.0)), 0.05),
        ("store_empty", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
    ],
    "WF_104": [
        ("sort", "sorter_1", ("norm", (50.15, 95.83)), 0.0),
        ("transport_to_drill", "vgr_2", ("norm", (17.52, 3.01)), 0.0),
        ("drill", "dm_2", ("norm", (15.79, 0.39)), 0.0),
        ("transport_to_ejection", "vgr_2", ("norm", (12.87, 0.39)), 0.0),
        ("transport_to_hbw", "vgr_1", ("norm", (20.82, 6.68)), 0.05),
        ("store_hbw", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
        ("get_empty_bucket", "vgr_1", ("norm", (38.0, 5.0)), 0.05),
        ("store_empty", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
    ],
    "WF_105": [
        ("sort", "sorter_1", ("norm", (50.15, 95.83)), 0.0),
        ("transport_to_mill", "vgr_2", ("norm", (17.52, 3.01)), 0.0),
        ("mill", "dm_1", ("norm", (14.46, 0.36)), 0.0),
        ("transport_to_drill", "vgr_2", ("norm", (17.52, 3.01)), 0.0),
        ("drill", "dm_2", ("norm", (15.79, 0.39)), 0.0),
        ("transport_to_ejection", "vgr_2", ("norm", (12.87, 0.39)), 0.0),
        ("transport_to_hbw", "vgr_1", ("norm", (20.82, 6.68)), 0.05),
        ("store_hbw", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
        ("get_empty_bucket", "vgr_1", ("norm", (38.0, 5.0)), 0.05),
        ("store_empty", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
    ],
    "WF_108": [
        ("sort", "sorter_1", ("norm", (50.15, 95.83)), 0.0),
        ("transport_to_mill", "vgr_2", ("norm", (17.52, 3.01)), 0.0),
        ("mill", "dm_1", ("norm", (14.46, 0.36)), 0.0),
        ("transport_to_drill", "vgr_2", ("norm", (17.52, 3.01)), 0.0),
        ("drill", "dm_2", ("norm", (15.79, 0.39)), 0.0),
        ("transport_to_ejection", "vgr_2", ("norm", (12.87, 0.39)), 0.0),
        ("transport_to_hbw", "vgr_1", ("norm", (20.82, 6.68)), 0.05),
        ("store_hbw", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
        ("get_empty_bucket", "vgr_1", ("norm", (38.0, 5.0)), 0.05),
        ("store_empty", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
    ],
    "WF_109": [
        ("sort", "sorter_1", ("norm", (50.15, 95.83)), 0.0),
        ("transport_to_mill", "vgr_2", ("norm", (17.52, 3.01)), 0.0),
        ("mill", "dm_1", ("norm", (14.46, 0.36)), 0.0),
        ("transport_to_drill", "vgr_2", ("norm", (17.52, 3.01)), 0.0),
        ("drill", "dm_2", ("norm", (15.79, 0.39)), 0.0),
        ("transport_to_ejection", "vgr_2", ("norm", (12.87, 0.39)), 0.0),
        ("transport_to_hbw", "vgr_1", ("norm", (20.82, 6.68)), 0.05),
        ("store_hbw", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
        ("get_empty_bucket", "vgr_1", ("norm", (38.0, 5.0)), 0.05),
        ("store_empty", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
    ],
    "WF_1106": [
        ("sort", "sorter_1", ("norm", (50.15, 95.83)), 0.0),
        ("transport_to_mill", "vgr_2", ("norm", (17.52, 3.01)), 0.0),
        ("mill", "dm_1", ("norm", (14.46, 0.36)), 0.0),
        ("transport_to_ejection", "vgr_2", ("norm", (12.87, 0.39)), 0.0),
        ("transport_to_hbw", "vgr_1", ("norm", (20.82, 6.68)), 0.05),
        ("store_hbw", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
        ("get_empty_bucket", "vgr_1", ("norm", (38.0, 5.0)), 0.05),
        ("store_empty", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
    ],
    "WF_1107": [
        ("sort", "sorter_1", ("norm", (50.15, 95.83)), 0.0),
        ("transport_to_mill", "vgr_2", ("norm", (17.52, 3.01)), 0.0),
        ("mill", "dm_1", ("norm", (14.46, 0.36)), 0.0),
        ("transport_to_drill", "vgr_2", ("norm", (17.52, 3.01)), 0.0),
        ("drill", "dm_2", ("norm", (15.79, 0.39)), 0.0),
        ("transport_to_ejection", "vgr_2", ("norm", (12.87, 0.39)), 0.0),
        ("transport_to_hbw", "vgr_1", ("norm", (20.82, 6.68)), 0.05),
        ("store_hbw", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
        ("get_empty_bucket", "vgr_1", ("norm", (38.0, 5.0)), 0.05),
        ("store_empty", "hbw_1", ("norm", (38.0, 5.0)), 0.0),
    ],
}

# Variant mix (from observed data: 2 cases each of 9 variants)
VARIANT_NAMES = list(VARIANT_ROUTES.keys())
VARIANT_PROBS = [1.0 / len(VARIANT_NAMES)] * len(VARIANT_NAMES)


def sample_service_time(dist, rng):
    """Sample a service time from the given distribution."""
    dist_type, params = dist
    if dist_type == "exp":
        return max(0.1, rng.exponential(params[0]))
    elif dist_type == "norm":
        return max(0.1, rng.normal(params[0], params[1]))
    elif dist_type == "const":
        return params[0]
    elif dist_type == "uniform":
        return rng.uniform(params[0], params[1])
    else:
        return params[0]


def run_single_replication(seed: int) -> pd.DataFrame:
    """Run a single replication of the simulation."""
    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    
    # Create environment
    env = simpy.Environment()
    
    # Create resources
    resources = {}
    for name, capacity in RESOURCE_CAPACITIES.items():
        resources[name] = simpy.Resource(env, capacity=capacity)
    
    # Event log storage
    event_log = []
    
    def process_case(case_id, variant, arrival_time):
        """Process a single case through its route."""
        route = VARIANT_ROUTES[variant]
        
        for step_idx, (activity, resource_name, dist, failure_rate) in enumerate(route):
            # Determine if this step can fail
            can_fail = failures_enabled and failure_rate > 0
            
            while True:
                # Request resource
                queue_enter = env.now
                
                with resources[resource_name].request() as req:
                    yield req
                    service_start = env.now
                    
                    # Sample service time
                    service_time = sample_service_time(dist, rng)
                    
                    # Execute service
                    yield env.timeout(service_time)
                    service_end = env.now
                    
                    # Record event
                    state = "success"
                    if can_fail and rng.random() < failure_rate:
                        state = "failure"
                    
                    event_log.append({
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
                    
                    # If failure, retry
                    if state == "failure":
                        continue  # Retry the same step
                    else:
                        break  # Success, move to next step
    
    # Arrival process
    def arrival_process():
        case_counter = 0
        
        # Burst of 8 cases at t=0 (within ~10 seconds)
        burst_times = sorted(rng.uniform(0, 10, 8) / arrival_scale)
        for t in burst_times:
            variant = rng.choice(VARIANT_NAMES, p=VARIANT_PROBS)
            case_id = f"case_{case_counter}"
            env.process(process_case(case_id, variant, t))
            case_counter += 1
        
        # Steady-state arrivals (remaining cases)
        # Mean inter-arrival time: ~300 seconds (10 cases over ~3000 seconds)
        mean_iat = 300.0 / arrival_scale
        last_arrival = burst_times[-1] if burst_times else 0
        
        while env.now < sim_time:
            iat = max(10, rng.exponential(mean_iat))
            last_arrival += iat
            if last_arrival >= sim_time:
                break
            
            variant = rng.choice(VARIANT_NAMES, p=VARIANT_PROBS)
            case_id = f"case_{case_counter}"
            env.process(process_case(case_id, variant, last_arrival))
            case_counter += 1
            yield env.timeout(0)  # Yield to allow other processes to run
    
    env.process(arrival_process())
    env.run(until=sim_time)
    
    return pd.DataFrame(event_log)


if __name__ == "__main__":
    # Quick validation
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Resources: {df['resource'].nunique()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    
    # Check flow times
    completed = df[df['lifecycle:state'] == 'success'].groupby('case_id')['operation_end_time'].max()
    arrivals = df.groupby('case_id')['case_arrival'].first()
    flow_times = completed - arrivals
    print(f"\nFlow times: mean={flow_times.mean():.1f}, std={flow_times.std():.1f}")
    print(f"Throughput: {len(completed)} cases in {SIMULATION_TIME}s")
