"""
Discrete-event simulation of the HBW manufacturing system.

Derived from event log analysis:
- 6 resources (hbw_1..hbw_6), each capacity 1
- 4 activities: /hbw/unload, /hbw/load, /hbw/scan, /hbw/scan2
- Sequential routing: unload -> load -> scan -> scan2
- Resource pools: unload={hbw_1,hbw_2}, load={hbw_3,hbw_4}, scan={hbw_5,hbw_6}, scan2={hbw_5,hbw_6}
- Service times: exponential (fitted from observed data)
- Failures: ~1.5% of attempts, always retried
- Arrivals: exponential inter-arrival times (mean ~140s)
"""

import random
import numpy as np
import pandas as pd
import simpy

# Module-level knobs (read at call time inside run_single_replication)
RESOURCE_CAPACITIES = {
    "hbw_1": 1,
    "hbw_2": 1,
    "hbw_3": 1,
    "hbw_4": 1,
    "hbw_5": 1,
    "hbw_6": 1,
}

SIMULATION_TIME = 10000.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# Activity definitions
ACTIVITIES = [
    {"name": "/hbw/unload", "resources": ["hbw_1", "hbw_2"], "service_mean": 45.0, "service_cv": 0.5},
    {"name": "/hbw/load", "resources": ["hbw_3", "hbw_4"], "service_mean": 35.0, "service_cv": 0.5},
    {"name": "/hbw/scan", "resources": ["hbw_5", "hbw_6"], "service_mean": 25.0, "service_cv": 0.5},
    {"name": "/hbw/scan2", "resources": ["hbw_5", "hbw_6"], "service_mean": 20.0, "service_cv": 0.5},
]

# Failure probability per attempt
FAILURE_PROB = 0.015

# Inter-arrival time parameters (exponential)
INTER_ARRIVAL_MEAN = 140.0


def _sample_service_time(mean, cv, rng):
    """Sample service time from a gamma distribution with given mean and CV."""
    if cv <= 0:
        return mean
    shape = 1.0 / (cv ** 2)
    scale = mean / shape
    return rng.gamma(shape, scale)


def _sample_inter_arrival(rng):
    """Sample inter-arrival time."""
    return rng.exponential(INTER_ARRIVAL_MEAN) / ARRIVAL_RATE_SCALE


def execute_activity(env, case_id, variant, activity_name, resources, service_mean, service_cv, event_log, rng):
    """Execute a single activity attempt on one of the available resources."""
    # Pick a resource (round-robin or random)
    resource_name = rng.choice(resources)
    resource = env.resources[resource_name]
    
    queue_enter = env.now
    
    # Request resource
    with resource.request() as req:
        yield req
        service_start = env.now
        
        # Sample service time
        service_time = _sample_service_time(service_mean, service_cv, rng)
        
        # Execute
        yield env.timeout(service_time)
        service_end = env.now
        
        # Determine success/failure
        failed = False
        if FAILURES_ENABLED:
            failed = rng.random() < FAILURE_PROB
        
        state = "failure" if failed else "success"
        
        # Log the attempt
        event_log.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity_name,
            "resource": resource_name,
            "case_arrival": env.case_arrivals[case_id],
            "queue_enter": queue_enter,
            "time:timestamp": service_start,
            "operation_end_time": service_end,
            "lifecycle:state": state,
        })
        
        return not failed  # True if successful


def process_case(env, case_id, variant, event_log, rng):
    """Process a case through all activities."""
    env.case_arrivals[case_id] = env.now
    
    for act_def in ACTIVITIES:
        success = False
        while not success:
            success = yield from execute_activity(
                env, case_id, variant,
                act_def["name"], act_def["resources"],
                act_def["service_mean"], act_def["service_cv"],
                event_log, rng
            )


def generate_cases(env, event_log, rng):
    """Generate cases according to the arrival process."""
    case_num = 0
    while True:
        case_num += 1
        case_id = f"case_{case_num}"
        variant = "default"
        
        # Start processing this case
        env.process(process_case(env, case_id, variant, event_log, rng))
        
        # Wait for next arrival
        inter_arrival = _sample_inter_arrival(rng)
        yield env.timeout(inter_arrival)


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    # Seed random number generators
    random.seed(seed)
    rng = np.random.default_rng(seed)
    
    # Read knobs at call time
    global RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED
    
    # Create environment
    env = simpy.Environment()
    env.resources = {}
    env.case_arrivals = {}
    
    # Create resources
    for name, capacity in RESOURCE_CAPACITIES.items():
        env.resources[name] = simpy.Resource(env, capacity=capacity)
    
    # Event log
    event_log = []
    
    # Start case generation
    env.process(generate_cases(env, event_log, rng))
    
    # Run simulation
    env.run(until=SIMULATION_TIME)
    
    # Return event log as DataFrame
    return pd.DataFrame(event_log)


if __name__ == "__main__":
    # Demo run
    df = run_single_replication(42)
    print(f"Generated {len(df)} events")
    print(f"Columns: {list(df.columns)}")
    print(f"\nFirst 5 rows:")
    print(df.head())
    print(f"\nActivity counts:")
    print(df.groupby("activity").size())
    print(f"\nFailure counts:")
    print(df.groupby("lifecycle:state").size())
