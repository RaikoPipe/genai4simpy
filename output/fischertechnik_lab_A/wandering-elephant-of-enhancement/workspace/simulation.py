"""
Discrete-event simulation of a manufacturing system with 9 product variants.
Derived from event log data/event_log.csv.
"""

import random
import numpy as np
import pandas as pd
import simpy

# ==============================================================================
# Module-level knobs (read at call time inside run_single_replication)
# ==============================================================================

RESOURCE_CAPACITIES = {
    'hbw_1': 1, 'hbw_2': 1,
    'vgr_1': 1, 'vgr_2': 1,
    'wt_1': 1, 'wt_2': 1,
    'ov_1': 1, 'ov_2': 1,
    'mm_1': 1, 'mm_2': 1,
    'sm_1': 1, 'sm_2': 1,
    'dm_2': 1,
    'pm_1': 1,
    'hw_1': 1,
}

SIMULATION_TIME: float = 2500.0  # seconds (covers the observation window)
ARRIVAL_RATE_SCALE: float = 1.0
FAILURES_ENABLED: bool = True

# ==============================================================================
# Routing: variant -> list of (activity, resource) tuples
# ==============================================================================

ROUTING = {
    'WF_101': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/ov/burn', 'ov_1'),
        ('/ov/temper', 'ov_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/mm/mill', 'mm_1'),
        ('/mm/deburr', 'mm_1'),
        ('/sm/sort', 'sm_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/store', 'hbw_1'),
    ],
    'WF_102': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/wt/pick_up_and_transport', 'wt_2'),
        ('/mm/drill', 'mm_2'),
        ('/sm/transport', 'sm_2'),
        ('/dm/lower', 'dm_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/store', 'hbw_1'),
    ],
    'WF_103': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/ov/burn', 'ov_1'),
        ('/ov/temper', 'ov_1'),
        ('/wt/pick_up_and_transport', 'wt_1'),
        ('/mm/mill', 'mm_1'),
        ('/mm/deburr', 'mm_1'),
        ('/sm/transport', 'sm_1'),
        ('/pm/punch_recesses', 'pm_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
    ],
    'WF_104': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/ov/burn', 'ov_2'),
        ('/wt/pick_up_and_transport', 'wt_2'),
        ('/mm/mill', 'mm_2'),
        ('/sm/sort', 'sm_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/wt/pick_up_and_transport', 'wt_1'),
        ('/mm/deburr', 'mm_1'),
        ('/sm/transport', 'sm_1'),
        ('/pm/punch_gill', 'pm_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
    ],
    'WF_105': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/ov/burn', 'ov_1'),
        ('/wt/pick_up_and_transport', 'wt_1'),
        ('/mm/deburr', 'mm_1'),
        ('/sm/sort', 'sm_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
    ],
    'WF_108': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/ov/burn', 'ov_2'),
        ('/wt/pick_up_and_transport', 'wt_2'),
        ('/mm/drill', 'mm_2'),
        ('/mm/deburr', 'mm_2'),
        ('/sm/sort', 'sm_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
    ],
    'WF_109': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/ov/burn', 'ov_1'),
        ('/ov/temper', 'ov_1'),
        ('/wt/pick_up_and_transport', 'wt_1'),
        ('/mm/mill', 'mm_1'),
        ('/mm/deburr', 'mm_1'),
        ('/sm/transport', 'sm_1'),
        ('/pm/punch_ribbing', 'pm_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
    ],
    'WF_1106': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/wt/pick_up_and_transport', 'wt_2'),
        ('/mm/transport_from_to', 'mm_2'),
        ('/sm/transport', 'sm_2'),
        ('/dm/cylindrical_drill', 'dm_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/store', 'hbw_1'),
    ],
    'WF_1107': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/ov/burn', 'ov_1'),
        ('/wt/pick_up_and_transport', 'wt_1'),
        ('/mm/drill', 'mm_1'),
        ('/sm/transport', 'sm_1'),
        ('/pm/punch_ribbing', 'pm_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
    ],
}

# ==============================================================================
# Service time distributions: activity -> (mean, std) for normal distribution
# Fitted from observed service times in the event log.
# ==============================================================================

SERVICE_TIME_PARAMS = {
    '/hbw/unload': (39.0, 11.5),
    '/hbw/store_empty_bucket': (44.5, 10.5),
    '/hbw/get_empty_bucket': (38.8, 5.4),
    '/hbw/store': (38.7, 3.5),
    '/vgr/pick_up_and_transport': (47.2, 12.1),
    '/wt/pick_up_and_transport': (31.3, 2.4),
    '/ov/burn': (31.4, 7.0),
    '/ov/temper': (53.5, 1.1),
    '/mm/mill': (9.3, 4.0),
    '/mm/deburr': (16.2, 1.8),
    '/mm/drill': (15.8, 6.8),
    '/mm/transport_from_to': (13.7, 0.3),
    '/sm/sort': (52.0, 95.6),
    '/sm/transport': (20.4, 3.2),
    '/dm/lower': (15.2, 0.1),
    '/dm/cylindrical_drill': (25.4, 2.4),
    '/pm/punch_recesses': (33.6, 13.3),
    '/pm/punch_gill': (28.3, 0.1),
    '/pm/punch_ribbing': (36.8, 5.8),
    '/hw/human_review': (15.5, 19.4),
}

# ==============================================================================
# Failure rates per resource (from observed data)
# ==============================================================================

FAILURE_RATES = {
    'hbw_2': 0.094,
    'vgr_1': 0.135,
    'vgr_2': 0.0,
    'wt_1': 0.0,
    'wt_2': 0.0,
    'ov_1': 0.0,
    'ov_2': 0.0,
    'mm_1': 0.0,
    'mm_2': 0.0,
    'sm_1': 0.0,
    'sm_2': 0.0,
    'dm_2': 0.0,
    'pm_1': 0.0,
    'hw_1': 0.0,
    'hbw_1': 0.0,
}

# ==============================================================================
# Variant mix: uniform across 9 variants (2 cases each in observed data)
# ==============================================================================

VARIANTS = list(ROUTING.keys())

# ==============================================================================
# Arrival pattern: two bursts of cases
# Burst 1: 9 cases arriving in ~7 seconds (t=0 to t=7)
# Burst 2: 9 cases arriving in ~300 seconds (t=640 to t=2282)
# ==============================================================================

# Inter-arrival times for burst 1 (from observed data)
BURST1_INTER_ARRIVALS = [0.0, 0.91, 1.66, 1.48, 0.64, 0.81, 0.51, 0.90]
# Inter-arrival times for burst 2 (from observed data)
BURST2_INTER_ARRIVALS = [633.5, 799.96, 317.87, 2.36, 139.11, 0.69, 93.41, 5.53, 2.00, 280.91]


def _sample_service_time(activity, rng):
    """Sample a service time for the given activity."""
    mean, std = SERVICE_TIME_PARAMS.get(activity, (30.0, 10.0))
    t = rng.normal(mean, max(std, 0.5))
    return max(t, 0.5)


def _should_fail(resource, rng, failures_enabled):
    """Determine if an operation on the given resource fails."""
    if not failures_enabled:
        return False
    rate = FAILURE_RATES.get(resource, 0.0)
    return rng.random() < rate


def _generate_arrival_times(rng, scale):
    """Generate case arrival times based on the observed burst pattern."""
    arrivals = []
    
    # Burst 1: 9 cases
    t = 0.0
    arrivals.append(t)
    for iaa in BURST1_INTER_ARRIVALS:
        t += iaa / scale
        arrivals.append(t)
    
    # Burst 2: 9 cases
    for iab in BURST2_INTER_ARRIVALS:
        t += iab / scale
        arrivals.append(t)
    
    return arrivals


def _assign_variant(case_idx, rng):
    """Assign a variant to a case. Uniform across variants."""
    return VARIANTS[case_idx % len(VARIANTS)]


def _execute_step(env, case_id, variant, activity, resource, res, case_arrival, 
                  event_log, rng, failures_enabled):
    """Execute a single step: request resource, serve, possibly fail."""
    queue_enter = env.now
    
    # Request resource
    yield res.request()
    
    service_start = env.now
    service_time = _sample_service_time(activity, rng)
    
    # Hold for service time
    yield env.timeout(service_time)
    
    service_end = env.now
    
    # Determine success/failure
    failed = _should_fail(resource, rng, failures_enabled)
    state = 'failure' if failed else 'success'
    
    # Log the event
    event_log.append({
        'case_id': case_id,
        'variant': variant,
        'activity': activity,
        'resource': resource,
        'case_arrival': case_arrival,
        'queue_enter': queue_enter,
        'time:timestamp': service_start,
        'operation_end_time': service_end,
        'lifecycle:state': state,
    })
    
    return state


def _process_case(env, case_id, variant, case_arrival, event_log, rng, failures_enabled, resources):
    """Process a single case through its routing."""
    routing = ROUTING[variant]
    
    for activity, resource in routing:
        res = resources[resource]
        state = yield from _execute_step(env, case_id, variant, activity, resource, res, 
                                          case_arrival, event_log, rng, failures_enabled)
        
        if state == 'failure':
            # Retry the same step
            state = yield from _execute_step(env, case_id, variant, activity, resource, res,
                                              case_arrival, event_log, rng, failures_enabled)


def run_single_replication(seed):
    """Run a single replication of the simulation and return the event log."""
    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    capacities = RESOURCE_CAPACITIES
    
    # Create environment and resources
    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=cap) 
                 for name, cap in capacities.items()}
    
    # Event log
    event_log = []
    
    # Generate arrival times
    arrival_times = _generate_arrival_times(rng, arrival_scale)
    
    # Schedule cases
    for i, arrival_time in enumerate(arrival_times):
        if arrival_time > sim_time:
            break
        variant = _assign_variant(i, rng)
        case_id = f"case_{i}"
        env.process(_process_case(env, case_id, variant, arrival_time, event_log, 
                                   rng, failures_enabled, resources))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Convert to DataFrame
    df = pd.DataFrame(event_log)
    
    # Ensure correct column order
    cols = ['case_id', 'variant', 'activity', 'resource', 'case_arrival',
            'queue_enter', 'time:timestamp', 'operation_end_time', 'lifecycle:state']
    df = df[cols]
    
    return df


if __name__ == "__main__":
    # Demo run
    df = run_single_replication(seed=42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Resources: {df['resource'].nunique()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(f"Successes: {(df['lifecycle:state'] == 'success').sum()}")
    print(f"Variant distribution:")
    print(df.groupby('variant')['case_id'].nunique())
    print(f"Activity distribution:")
    print(df.groupby('activity')['case_id'].count().sort_values(ascending=False))
    print(f"Resource utilization:")
    print(df.groupby('resource')['case_id'].count().sort_values(ascending=False))
