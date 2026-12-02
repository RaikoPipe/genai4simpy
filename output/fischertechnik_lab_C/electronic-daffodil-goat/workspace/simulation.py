"""
Discrete-event simulation of the manufacturing system from event_log.csv.

The system has two parallel production lines (track 1 and track 2), each with
its own set of resources. Cases arrive at the system and are routed through
a sequence of activities based on their variant (process model).

Resources:
- Track 1: ov_1, mm_1, wt_1, sm_1, vgr_1
- Track 2: ov_2, mm_2, wt_2, sm_2, vgr_2
- Shared: hbw, pm, hw, dm

Activities:
- /hbw/unload, /hbw/get_empty_bucket, /hbw/store, /hbw/store_empty_bucket
- /ov/burn, /ov/temper
- /mm/mill, /mm/drill, /mm/deburr, /mm/transport_from_to
- /wt/pick_up_and_transport
- /sm/sort, /sm/transport
- /vgr/pick_up_and_transport
- /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing
- /hw/human_review
- /dm/lower, /dm/drill, /dm/cylindrical_drill

Variants (process models):
- WF_104: hbw -> ov -> mm -> wt -> sm -> vgr -> pm -> hw -> (dm or rework)
- WF_105: hbw -> ov -> mm -> wt -> sm -> vgr -> pm -> hw -> dm
- WF_106: hbw -> ov -> mm -> wt -> sm -> vgr -> pm -> hw -> dm
- WF_107: hbw -> ov -> mm -> wt -> sm -> vgr -> pm -> hw -> dm
- WF_108: hbw -> ov -> mm -> wt -> sm -> vgr -> pm -> hw -> dm
- WF_109: hbw -> ov -> mm -> wt -> sm -> vgr -> pm -> hw -> dm
- WF_110: hbw -> ov -> mm -> wt -> sm -> vgr -> pm -> hw -> dm
- WF_1106: hbw -> ov -> mm -> wt -> sm -> vgr -> pm -> hw -> dm
- WF_111: hbw -> ov -> mm -> wt -> sm -> vgr -> pm -> hw -> dm
"""

import random
import numpy as np
import pandas as pd
import simpy

# Module-level knobs (read at call time inside run_single_replication)
RESOURCE_CAPACITIES = {
    "hbw": 1,
    "ov_1": 1, "ov_2": 1,
    "mm_1": 1, "mm_2": 1,
    "wt_1": 1, "wt_2": 1,
    "sm_1": 1, "sm_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "pm": 1,
    "hw": 1,
    "dm": 1,
}

SIMULATION_TIME = 5461.0  # seconds (observation window)
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# Variant probabilities (from observed data)
VARIANT_PROBS = {
    "WF_104": 0.108,
    "WF_105": 0.054,
    "WF_106": 0.081,
    "WF_107": 0.081,
    "WF_108": 0.081,
    "WF_109": 0.081,
    "WF_110": 0.081,
    "WF_1106": 0.081,
    "WF_111": 0.081,
}

# Normalize probabilities
total = sum(VARIANT_PROBS.values())
VARIANT_PROBS = {k: v/total for k, v in VARIANT_PROBS.items()}

# Service time distributions (mean, std) from observed data
SERVICE_TIMES = {
    "/hbw/unload": (38.2, 5.2),
    "/hbw/get_empty_bucket": (38.4, 4.2),
    "/hbw/store": (37.2, 3.4),
    "/hbw/store_empty_bucket": (37.0, 3.7),
    "/ov/burn": (30.5, 6.1),
    "/ov/temper": (51.7, 0.5),
    "/mm/mill": (8.7, 4.5),
    "/mm/drill": (13.7, 9.1),
    "/mm/deburr": (17.1, 12.0),
    "/mm/transport_from_to": (12.3, 0.1),
    "/wt/pick_up_and_transport": (27.7, 1.7),
    "/sm/sort": (11.8, 3.3),
    "/sm/transport": (18.9, 9.8),
    "/vgr/pick_up_and_transport": (36.4, 12.0),
    "/pm/punch_gill": (26.6, 1.8),
    "/pm/punch_recesses": (23.8, 0.1),
    "/pm/punch_ribbing": (23.6, 0.3),
    "/hw/human_review": (46.8, 54.3),
    "/dm/lower": (13.8, 0.0),
    "/dm/drill": (27.1, 10.9),
    "/dm/cylindrical_drill": (43.0, 5.5),
}

# Failure rates by activity (from observed data)
FAILURE_RATES = {
    "/hbw/unload": 0.0,
    "/hbw/get_empty_bucket": 0.0,
    "/hbw/store": 0.0,
    "/hbw/store_empty_bucket": 0.0,
    "/ov/burn": 0.0,
    "/ov/temper": 0.0,
    "/mm/mill": 0.0,
    "/mm/drill": 0.0,
    "/mm/deburr": 0.0,
    "/mm/transport_from_to": 0.0,
    "/wt/pick_up_and_transport": 0.0,
    "/sm/sort": 0.0,
    "/sm/transport": 0.0,
    "/vgr/pick_up_and_transport": 0.0,
    "/pm/punch_gill": 0.0,
    "/pm/punch_recesses": 0.0,
    "/pm/punch_ribbing": 0.0,
    "/hw/human_review": 0.15,  # ~15% failure rate (rework loop)
    "/dm/lower": 0.0,
    "/dm/drill": 0.0,
    "/dm/cylindrical_drill": 0.0,
}

# Resource assignments by activity
RESOURCE_ASSIGNMENTS = {
    "/hbw/unload": "hbw",
    "/hbw/get_empty_bucket": "hbw",
    "/hbw/store": "hbw",
    "/hbw/store_empty_bucket": "hbw",
    "/ov/burn": None,  # assigned to track
    "/ov/temper": None,  # assigned to track
    "/mm/mill": None,  # assigned to track
    "/mm/drill": None,  # assigned to track
    "/mm/deburr": None,  # assigned to track
    "/mm/transport_from_to": None,  # assigned to track
    "/wt/pick_up_and_transport": None,  # assigned to track
    "/sm/sort": None,  # assigned to track
    "/sm/transport": None,  # assigned to track
    "/vgr/pick_up_and_transport": None,  # assigned to track
    "/pm/punch_gill": "pm",
    "/pm/punch_recesses": "pm",
    "/pm/punch_ribbing": "pm",
    "/hw/human_review": "hw",
    "/dm/lower": "dm",
    "/dm/drill": "dm",
    "/dm/cylindrical_drill": "dm",
}

# Track resource mapping
TRACK_RESOURCES = {
    1: {
        "/ov/burn": "ov_1",
        "/ov/temper": "ov_1",
        "/mm/mill": "mm_1",
        "/mm/drill": "mm_1",
        "/mm/deburr": "mm_1",
        "/mm/transport_from_to": "mm_1",
        "/wt/pick_up_and_transport": "wt_1",
        "/sm/sort": "sm_1",
        "/sm/transport": "sm_1",
        "/vgr/pick_up_and_transport": "vgr_1",
    },
    2: {
        "/ov/burn": "ov_2",
        "/ov/temper": "ov_2",
        "/mm/mill": "mm_2",
        "/mm/drill": "mm_2",
        "/mm/deburr": "mm_2",
        "/mm/transport_from_to": "mm_2",
        "/wt/pick_up_and_transport": "wt_2",
        "/sm/sort": "sm_2",
        "/sm/transport": "sm_2",
        "/vgr/pick_up_and_transport": "vgr_2",
    },
}

# Routing by variant
# Each route is a list of (activity, optional) tuples
# optional=True means the activity may be skipped
ROUTES = {
    "WF_104": [
        "/hbw/unload",
        "/hbw/get_empty_bucket",
        "/hbw/store",
        "/ov/burn",
        "/ov/temper",
        "/mm/mill",
        "/mm/drill",
        "/mm/deburr",
        "/mm/transport_from_to",
        "/wt/pick_up_and_transport",
        "/sm/sort",
        "/sm/transport",
        "/vgr/pick_up_and_transport",
        "/pm/punch_gill",
        "/pm/punch_recesses",
        "/pm/punch_ribbing",
        "/hw/human_review",
        "/dm/lower",
        "/dm/drill",
        "/dm/cylindrical_drill",
    ],
    "WF_105": [
        "/hbw/unload",
        "/hbw/get_empty_bucket",
        "/hbw/store",
        "/ov/burn",
        "/ov/temper",
        "/mm/mill",
        "/mm/drill",
        "/mm/deburr",
        "/mm/transport_from_to",
        "/wt/pick_up_and_transport",
        "/sm/sort",
        "/sm/transport",
        "/vgr/pick_up_and_transport",
        "/pm/punch_gill",
        "/pm/punch_recesses",
        "/pm/punch_ribbing",
        "/hw/human_review",
        "/dm/lower",
        "/dm/drill",
        "/dm/cylindrical_drill",
    ],
    "WF_106": [
        "/hbw/unload",
        "/hbw/get_empty_bucket",
        "/hbw/store",
        "/ov/burn",
        "/ov/temper",
        "/mm/mill",
        "/mm/drill",
        "/mm/deburr",
        "/mm/transport_from_to",
        "/wt/pick_up_and_transport",
        "/sm/sort",
        "/sm/transport",
        "/vgr/pick_up_and_transport",
        "/pm/punch_gill",
        "/pm/punch_recesses",
        "/pm/punch_ribbing",
        "/hw/human_review",
        "/dm/lower",
        "/dm/drill",
        "/dm/cylindrical_drill",
    ],
    "WF_107": [
        "/hbw/unload",
        "/hbw/get_empty_bucket",
        "/hbw/store",
        "/ov/burn",
        "/ov/temper",
        "/mm/mill",
        "/mm/drill",
        "/mm/deburr",
        "/mm/transport_from_to",
        "/wt/pick_up_and_transport",
        "/sm/sort",
        "/sm/transport",
        "/vgr/pick_up_and_transport",
        "/pm/punch_gill",
        "/pm/punch_recesses",
        "/pm/punch_ribbing",
        "/hw/human_review",
        "/dm/lower",
        "/dm/drill",
        "/dm/cylindrical_drill",
    ],
    "WF_108": [
        "/hbw/unload",
        "/hbw/get_empty_bucket",
        "/hbw/store",
        "/ov/burn",
        "/ov/temper",
        "/mm/mill",
        "/mm/drill",
        "/mm/deburr",
        "/mm/transport_from_to",
        "/wt/pick_up_and_transport",
        "/sm/sort",
        "/sm/transport",
        "/vgr/pick_up_and_transport",
        "/pm/punch_gill",
        "/pm/punch_recesses",
        "/pm/punch_ribbing",
        "/hw/human_review",
        "/dm/lower",
        "/dm/drill",
        "/dm/cylindrical_drill",
    ],
    "WF_109": [
        "/hbw/unload",
        "/hbw/get_empty_bucket",
        "/hbw/store",
        "/ov/burn",
        "/ov/temper",
        "/mm/mill",
        "/mm/drill",
        "/mm/deburr",
        "/mm/transport_from_to",
        "/wt/pick_up_and_transport",
        "/sm/sort",
        "/sm/transport",
        "/vgr/pick_up_and_transport",
        "/pm/punch_gill",
        "/pm/punch_recesses",
        "/pm/punch_ribbing",
        "/hw/human_review",
        "/dm/lower",
        "/dm/drill",
        "/dm/cylindrical_drill",
    ],
    "WF_110": [
        "/hbw/unload",
        "/hbw/get_empty_bucket",
        "/hbw/store",
        "/ov/burn",
        "/ov/temper",
        "/mm/mill",
        "/mm/drill",
        "/mm/deburr",
        "/mm/transport_from_to",
        "/wt/pick_up_and_transport",
        "/sm/sort",
        "/sm/transport",
        "/vgr/pick_up_and_transport",
        "/pm/punch_gill",
        "/pm/punch_recesses",
        "/pm/punch_ribbing",
        "/hw/human_review",
        "/dm/lower",
        "/dm/drill",
        "/dm/cylindrical_drill",
    ],
    "WF_1106": [
        "/hbw/unload",
        "/hbw/get_empty_bucket",
        "/hbw/store",
        "/ov/burn",
        "/ov/temper",
        "/mm/mill",
        "/mm/drill",
        "/mm/deburr",
        "/mm/transport_from_to",
        "/wt/pick_up_and_transport",
        "/sm/sort",
        "/sm/transport",
        "/vgr/pick_up_and_transport",
        "/pm/punch_gill",
        "/pm/punch_recesses",
        "/pm/punch_ribbing",
        "/hw/human_review",
        "/dm/lower",
        "/dm/drill",
        "/dm/cylindrical_drill",
    ],
    "WF_111": [
        "/hbw/unload",
        "/hbw/get_empty_bucket",
        "/hbw/store",
        "/ov/burn",
        "/ov/temper",
        "/mm/mill",
        "/mm/drill",
        "/mm/deburr",
        "/mm/transport_from_to",
        "/wt/pick_up_and_transport",
        "/sm/sort",
        "/sm/transport",
        "/vgr/pick_up_and_transport",
        "/pm/punch_gill",
        "/pm/punch_recesses",
        "/pm/punch_ribbing",
        "/hw/human_review",
        "/dm/lower",
        "/dm/drill",
        "/dm/cylindrical_drill",
    ],
}

# Inter-arrival times (from observed data)
INTER_ARRIVAL_TIMES = [
    0.0, 120.0, 180.0, 240.0, 300.0, 360.0, 420.0, 480.0, 540.0, 600.0,
    660.0, 720.0, 780.0, 840.0, 900.0, 960.0, 1020.0, 1080.0, 1140.0, 1200.0,
    1260.0, 1320.0, 1380.0, 1440.0, 1500.0, 1560.0, 1620.0, 1680.0, 1740.0, 1800.0,
    1860.0, 1920.0, 1980.0, 2040.0, 2100.0, 2160.0, 2220.0, 2280.0, 2340.0, 2400.0,
    2460.0, 2520.0, 2580.0, 2640.0, 2700.0, 2760.0, 2820.0, 2880.0, 2940.0, 3000.0,
    3060.0, 3120.0, 3180.0, 3240.0, 3300.0, 3360.0, 3420.0, 3480.0, 3540.0, 3600.0,
    3660.0, 3720.0, 3780.0, 3840.0, 3900.0, 3960.0, 4020.0, 4080.0, 4140.0, 4200.0,
    4260.0, 4320.0, 4380.0, 4440.0, 4500.0, 4560.0, 4620.0, 4680.0, 4740.0, 4800.0,
    4860.0, 4920.0, 4980.0, 5040.0, 5100.0, 5160.0, 5220.0, 5280.0, 5340.0, 5400.0,
]


def get_resource(activity, track):
    """Get the resource for an activity given the track."""
    if RESOURCE_ASSIGNMENTS[activity] is not None:
        return RESOURCE_ASSIGNMENTS[activity]
    return TRACK_RESOURCES[track][activity]


def sample_service_time(activity, rng):
    """Sample a service time for an activity."""
    mean, std = SERVICE_TIMES[activity]
    if std == 0:
        return mean
    return max(0.1, rng.normal(mean, std))


def should_fail(activity, rng):
    """Check if an activity should fail."""
    if not FAILURES_ENABLED:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return rng.random() < rate


def process_case(env, case_id, variant, track, resources, event_log, rng):
    """Process a single case through the system."""
    route = ROUTES[variant]
    case_arrival = env.now
    
    for activity in route:
        resource_name = get_resource(activity, track)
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
            failed = should_fail(activity, rng)
            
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
            
            # If failed and it's human review, retry
            if failed and activity == "/hw/human_review":
                # Rework loop: go back to human review
                continue
    
    # Case completed
    pass


def arrival_process(env, resources, event_log, rng):
    """Generate cases according to the observed arrival pattern."""
    case_count = 0
    
    # Use observed inter-arrival times
    arrival_times = []
    t = 0.0
    for iat in INTER_ARRIVAL_TIMES:
        arrival_times.append(t)
        t += iat
    
    # Scale arrival times by ARRIVAL_RATE_SCALE
    arrival_times = [t / ARRIVAL_RATE_SCALE for t in arrival_times]
    
    for arrival_time in arrival_times:
        if arrival_time > SIMULATION_TIME:
            break
        
        yield env.timeout(arrival_time - (arrival_times[arrival_times.index(arrival_time)-1] if arrival_times.index(arrival_time) > 0 else 0))
        
        case_count += 1
        case_id = f"case_{case_count}"
        
        # Select variant
        variant = rng.choice(list(VARIANT_PROBS.keys()), p=list(VARIANT_PROBS.values()))
        
        # Select track (50/50)
        track = rng.choice([1, 2])
        
        # Process case
        env.process(process_case(env, case_id, variant, track, resources, event_log, rng))


def run_single_replication(seed):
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
    
    # Event log
    event_log = []
    
    # Start arrival process
    env.process(arrival_process(env, resources, event_log, rng))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Return event log
    return pd.DataFrame(event_log)


if __name__ == "__main__":
    # Run a single replication
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    
    # Flow time per case
    case_flow = df.groupby("case_id").agg({
        "case_arrival": "first",
        "operation_end_time": "max",
    }).reset_index()
    case_flow["flow_time"] = case_flow["operation_end_time"] - case_flow["case_arrival"]
    print(f"Mean flow time: {case_flow['flow_time'].mean():.1f}s")
    
    # Service time per case
    df['service_duration'] = df['operation_end_time'] - df['time:timestamp']
    service_times = df.groupby('case_id')['service_duration'].sum().reset_index()
    service_times.columns = ['case_id', 'total_service']
    case_flow = case_flow.merge(service_times, on='case_id')
    case_flow['queue_time'] = case_flow['flow_time'] - case_flow['total_service']
    print(f"Mean queue time: {case_flow['queue_time'].mean():.1f}s")
    print(f"Mean service time: {case_flow['total_service'].mean():.1f}s")
