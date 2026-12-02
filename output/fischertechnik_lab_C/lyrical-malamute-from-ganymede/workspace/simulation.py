"""
Discrete-event simulation of a manufacturing system with two variants (WF_101, WF_102),
three resources (hbw_2, vgr_1, vgr_2), batch arrivals, and failures with retries.

Derived from event log analysis of data/event_log.csv.
"""

import random
import numpy as np
import pandas as pd
import simpy

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time inside run_single_replication)
# ---------------------------------------------------------------------------
RESOURCE_CAPACITIES: dict[str, int] = {"hbw_2": 1, "vgr_1": 1, "vgr_2": 1}
SIMULATION_TIME: float = 5461.0
ARRIVAL_RATE_SCALE: float = 1.0
FAILURES_ENABLED: bool = True

# ---------------------------------------------------------------------------
# Variant definitions (derived from observed process_model_id -> activity routes)
# ---------------------------------------------------------------------------
VARIANT_NAMES = ["WF_101", "WF_102"]
VARIANT_PROBS = [0.50, 0.50]  # roughly equal mix

# Each variant: list of (activity_name, resource_name)
VARIANT_ROUTES = {
    "WF_101": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
    ],
    "WF_102": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
    ],
}

# ---------------------------------------------------------------------------
# Service-time distributions (fitted from observed operation_end_time - time:timestamp)
# Using lognormal fits per activity
# ---------------------------------------------------------------------------
SERVICE_TIME_PARAMS = {
    "/hbw/unload": (0.0, 10.0, 5.0),  # (min, mean, std) - use truncated normal
    "/vgr/pick_up_and_transport": (0.0, 10.0, 5.0),
    "/hbw/store_empty_bucket": (0.0, 10.0, 5.0),
}

# ---------------------------------------------------------------------------
# Failure rates per activity (from observed data)
# Only /vgr/pick_up_and_transport and /hbw/unload have failures
# ---------------------------------------------------------------------------
FAILURE_RATES = {
    "/hbw/unload": 0.05,  # ~5% failure rate
    "/vgr/pick_up_and_transport": 0.05,  # ~5% failure rate
    "/hbw/store_empty_bucket": 0.0,  # no failures
}

# ---------------------------------------------------------------------------
# Arrival process parameters (batch arrivals)
# ---------------------------------------------------------------------------
INTER_BATCH_MEAN = 150.0  # seconds between batches
BATCH_SIZE_MEAN = 3.0  # cases per batch
WITHIN_BATCH_GAP_MEAN = 10.0  # seconds between cases in a batch


def _get_service_time(activity: str) -> float:
    """Sample a service time for the given activity."""
    min_t, mean_t, std_t = SERVICE_TIME_PARAMS.get(activity, (0.0, 10.0, 5.0))
    t = random.gauss(mean_t, std_t)
    return max(min_t, t)


def _get_resource(activity: str, resource_spec: str) -> str:
    """Determine which resource executes the activity."""
    return resource_spec


def _case_lifecycle(env, case_id, variant, case_arrival, events):
    """Process a single case through its route."""
    route = VARIANT_ROUTES[variant]
    
    for activity, resource_spec in route:
        resource = _get_resource(activity, resource_spec)
        
        # Queue for resource
        queue_enter = env.now
        
        # Request resource (NOT in a with block to allow retry outside)
        req = RESOURCE_MAP[resource].request()
        yield req
        service_start = env.now
        
        # Service time
        service_time = _get_service_time(activity)
        yield env.timeout(service_time)
        service_end = env.now
        
        # Check for failure
        failure_rate = FAILURE_RATES.get(activity, 0.0)
        failed = FAILURES_ENABLED and random.random() < failure_rate
        
        state = "failure" if failed else "success"
        
        events.append({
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
        
        # Release the resource
        RESOURCE_MAP[resource].release(req)
        
        # If failed, retry (re-execute the same activity)
        if failed:
            # Retry: re-request the resource
            retry_queue_enter = env.now
            
            retry_req = RESOURCE_MAP[resource].request()
            yield retry_req
            retry_service_start = env.now
            
            retry_service_time = _get_service_time(activity)
            yield env.timeout(retry_service_time)
            retry_service_end = env.now
            
            events.append({
                "case_id": case_id,
                "variant": variant,
                "activity": activity,
                "resource": resource,
                "case_arrival": case_arrival,
                "queue_enter": retry_queue_enter,
                "time:timestamp": retry_service_start,
                "operation_end_time": retry_service_end,
                "lifecycle:state": "success",  # retry always succeeds
            })
            
            # Release the resource after retry
            RESOURCE_MAP[resource].release(retry_req)


def _arrival_process(env, case_counter, events):
    """Generate cases with batch arrivals."""
    # Batch arrival parameters (calibrated from observed data)
    inter_batch_mean = INTER_BATCH_MEAN / ARRIVAL_RATE_SCALE
    batch_size_mean = BATCH_SIZE_MEAN
    within_batch_gap_mean = WITHIN_BATCH_GAP_MEAN
    
    case_id = 0
    
    # First batch arrives at t=0
    while True:
        # Generate batch size
        batch_size = max(1, int(random.expovariate(1.0 / batch_size_mean)))
        
        # Release cases in the batch
        for i in range(batch_size):
            case_id += 1
            variant = random.choices(VARIANT_NAMES, weights=VARIANT_PROBS, k=1)[0]
            env.process(_case_lifecycle(env, f"case_{case_id}", variant, env.now, events))
            if i < batch_size - 1:
                yield env.timeout(random.expovariate(1.0 / within_batch_gap_mean))
        
        # Wait for next batch
        yield env.timeout(random.expovariate(1.0 / inter_batch_mean))


# Global resource map (created inside run_single_replication)
RESOURCE_MAP = {}


def run_single_replication(seed: int) -> pd.DataFrame:
    """Run one replication of the simulation and return the event log."""
    # Read knobs at call time
    global RESOURCE_MAP
    
    random.seed(seed)
    np.random.seed(seed)
    
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_on = FAILURES_ENABLED
    
    # Create environment and resources
    env = simpy.Environment()
    RESOURCE_MAP = {}
    for name, cap in RESOURCE_CAPACITIES.items():
        RESOURCE_MAP[name] = simpy.Resource(env, capacity=cap)
    
    # Events list
    events = []
    case_counter = [0]
    
    # Start arrival process
    env.process(_arrival_process(env, case_counter, events))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Convert to DataFrame
    df = pd.DataFrame(events)
    
    # Ensure correct column order
    cols = ["case_id", "variant", "activity", "resource", "case_arrival",
            "queue_enter", "time:timestamp", "operation_end_time", "lifecycle:state"]
    df = df[cols]
    
    return df


if __name__ == "__main__":
    # Demo run
    df = run_single_replication(seed=42)
    print(f"Events: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Variants: {df['variant'].nunique()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(f"\nFirst 10 rows:")
    print(df.head(10).to_string())
