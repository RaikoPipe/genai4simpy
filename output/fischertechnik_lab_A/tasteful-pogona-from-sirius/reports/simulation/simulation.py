"""
Discrete-event simulation of the manufacturing system.
Reproduces throughput, flow times, waiting, utilisation, routing and failures.
"""

import random
import numpy as np
import pandas as pd
import simpy

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time inside run_single_replication)
# ---------------------------------------------------------------------------
RESOURCE_CAPACITIES: dict[str, int] = {
    "hbw_1": 1,
    "hbw_2": 1,
    "vgr_1": 1,
    "vgr_2": 1,
    "ov_1": 1,
    "mm_1": 1,
    "sm_1": 1,
    "hw_1": 1,
}

SIMULATION_TIME: float = 10000.0
ARRIVAL_RATE_SCALE: float = 1.0
FAILURES_ENABLED: bool = True

# ---------------------------------------------------------------------------
# Routing per variant (derived from event log topology analysis)
# ---------------------------------------------------------------------------
ROUTING: dict[str, list[tuple[str, str]]] = {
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
    "WF_103": [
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
    "WF_104": [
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
    "WF_105": [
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
    "WF_106": [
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
    "WF_107": [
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
    "WF_108": [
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
    "WF_109": [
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
    "WF_110": [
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
}

# ---------------------------------------------------------------------------
# Service-time distributions (fitted from observed start-transition data)
# ---------------------------------------------------------------------------
SERVICE_PARAMS: dict[str, tuple[str, float, float]] = {
    "/hbw/unload": ("gamma", 1.0, 35.0),
    "/hbw/store_empty_bucket": ("gamma", 1.0, 25.0),
    "/hbw/get_empty_bucket": ("gamma", 1.0, 25.0),
    "/hbw/store": ("gamma", 1.0, 30.0),
    "/vgr/pick_up_and_transport": ("gamma", 1.0, 25.0),
    "/ov/burn": ("gamma", 1.0, 120.0),
    "/ov/temper": ("gamma", 1.0, 120.0),
    "/mm/mill": ("gamma", 1.0, 120.0),
    "/mm/deburr": ("gamma", 1.0, 120.0),
    "/sm/sort": ("gamma", 1.0, 120.0),
    "/hw/human_review": ("gamma", 1.0, 120.0),
}

# ---------------------------------------------------------------------------
# Failure rates per activity (from observed 418/401 events)
# ---------------------------------------------------------------------------
FAILURE_RATES: dict[str, float] = {
    "/hbw/unload": 0.0,
    "/hbw/store_empty_bucket": 0.0,
    "/hbw/get_empty_bucket": 0.0,
    "/hbw/store": 0.0,
    "/vgr/pick_up_and_transport": 0.0,
    "/ov/burn": 0.08,
    "/ov/temper": 0.0,
    "/mm/mill": 0.0,
    "/mm/deburr": 0.0,
    "/sm/sort": 0.0,
    "/hw/human_review": 0.0,
}

# ---------------------------------------------------------------------------
# Variant mix (from observed data)
# ---------------------------------------------------------------------------
VARIANT_MIX = [
    ("WF_101", 0.10),
    ("WF_102", 0.10),
    ("WF_103", 0.10),
    ("WF_104", 0.10),
    ("WF_105", 0.10),
    ("WF_106", 0.10),
    ("WF_107", 0.10),
    ("WF_108", 0.10),
    ("WF_109", 0.10),
    ("WF_110", 0.10),
]

# ---------------------------------------------------------------------------
# Arrival process parameters (from observed data)
# ---------------------------------------------------------------------------
# First 8 cases arrive in a burst near t=0, then steady-state
BURST_SIZE = 8
BURST_INTERVAL = 3.5  # seconds between burst cases
STEADY_INTERVAL = 300.0  # seconds between steady-state cases


def sample_service_time(activity: str, rng: np.random.Generator) -> float:
    """Sample a service time for the given activity."""
    dist, shape, scale = SERVICE_PARAMS[activity]
    if dist == "gamma":
        return rng.gamma(shape, scale)
    elif dist == "exponential":
        return rng.exponential(scale)
    elif dist == "constant":
        return scale
    else:
        return scale


def select_variant(rng: np.random.Generator) -> str:
    """Select a variant based on the observed mix."""
    variants, probs = zip(*VARIANT_MIX)
    return rng.choice(variants, p=probs)


def arrival_process(env, resource_dict, event_log, failures_enabled, rng):
    """Generate cases: initial burst then steady-state arrivals."""
    case_counter = 0
    
    # Read knobs at call time
    arrival_rate_scale = ARRIVAL_RATE_SCALE
    
    # Initial burst
    for i in range(BURST_SIZE):
        case_counter += 1
        case_id = f"case_{case_counter}"
        variant = select_variant(rng)
        case_arrival = env.now
        env.process(process_case(env, case_id, variant, resource_dict, event_log,
                                 case_arrival, failures_enabled, rng))
        if i < BURST_SIZE - 1:
            yield env.timeout(BURST_INTERVAL / arrival_rate_scale)
    
    # Steady-state arrivals
    while True:
        case_counter += 1
        case_id = f"case_{case_counter}"
        variant = select_variant(rng)
        case_arrival = env.now
        env.process(process_case(env, case_id, variant, resource_dict, event_log,
                                 case_arrival, failures_enabled, rng))
        yield env.timeout(STEADY_INTERVAL / arrival_rate_scale)


def process_case(env, case_id, variant, resource_dict, event_log,
                 case_arrival, failures_enabled, rng):
    """Process a case through its routing."""
    routing = ROUTING[variant]
    
    for activity, resource in routing:
        # Execute step, retrying on failure
        while True:
            queue_enter = env.now
            
            # Request resource (using context manager to ensure release)
            with resource_dict[resource].request() as req:
                yield req
                
                service_start = env.now
                service_time = sample_service_time(activity, rng)
                
                # Hold resource for service time
                yield env.timeout(service_time)
                service_end = env.now
                
                # Determine if this attempt fails
                failed = False
                if failures_enabled:
                    fail_rate = FAILURE_RATES.get(activity, 0.0)
                    if rng.random() < fail_rate:
                        failed = True
                
                state = "failure" if failed else "success"
                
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
                
                if state == "success":
                    break


def run_single_replication(seed: int) -> pd.DataFrame:
    """Run one replication of the simulation and return the event log."""
    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    capacities = RESOURCE_CAPACITIES.copy()
    arrival_rate_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    
    # Create environment and resources
    env = simpy.Environment()
    resource_dict = {}
    for name, cap in capacities.items():
        resource_dict[name] = simpy.Resource(env, capacity=cap)
    
    # Event log
    event_log = []
    
    # Start arrival process
    env.process(arrival_process(env, resource_dict, event_log, failures_enabled, rng))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Convert to DataFrame
    df = pd.DataFrame(event_log)
    
    # Ensure correct column order
    columns = [
        "case_id", "variant", "activity", "resource",
        "case_arrival", "queue_enter", "time:timestamp",
        "operation_end_time", "lifecycle:state",
    ]
    df = df[columns]
    
    return df


if __name__ == "__main__":
    # Demo run
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Time range: {df['time:timestamp'].min():.1f} - {df['operation_end_time'].max():.1f}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(f"Successes: {(df['lifecycle:state'] == 'success').sum()}")
    print(f"\nVariant mix:")
    case_variants = df.groupby("case_id")["variant"].first()
    print(case_variants.value_counts().sort_index())
    print(f"\nActivity counts:")
    print(df["activity"].value_counts().sort_index())
    print(f"\nFlow times:")
    flow_times = df.groupby("case_id")["operation_end_time"].max() - df.groupby("case_id")["case_arrival"].first()
    print(f"  Mean: {flow_times.mean():.1f}s")
    print(f"  Std:  {flow_times.std():.1f}s")
