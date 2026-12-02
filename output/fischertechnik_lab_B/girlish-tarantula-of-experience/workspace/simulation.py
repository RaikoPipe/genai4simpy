"""
Discrete-event simulation of a manufacturing system based on event log data.

The system consists of 15 resources (machines) that process workpieces through
a series of activities. Cases arrive in bursts and follow variant-specific
routing patterns. Some activities can fail and be retried.
"""

import random
import numpy as np
import pandas as pd
import simpy
from scipy import stats

# ==============================================================================
# Module-level knobs (read at call time inside run_single_replication)
# ==============================================================================

RESOURCE_CAPACITIES = {
    'hbw_1': 1, 'hbw_2': 1,
    'vgr_1': 1, 'vgr_2': 1,
    'ov_1': 1, 'ov_2': 1,
    'wt_1': 1, 'wt_2': 1,
    'mm_1': 1, 'mm_2': 1,
    'sm_1': 1, 'sm_2': 1,
    'pm_1': 1,
    'dm_2': 1,
    'hw_1': 1,
}

SIMULATION_TIME = 5000.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ==============================================================================
# Routing patterns per variant (activity, resource)
# ==============================================================================

ROUTING = {
    'WF_101': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/ov/burn', 'ov_1'),
        ('/ov/temper', 'ov_1'),
        ('/wt/pick_up_and_transport', 'wt_1'),
        ('/mm/mill', 'mm_1'),
        ('/mm/deburr', 'mm_1'),
        ('/sm/sort', 'sm_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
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
    ],
    'WF_104': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/wt/pick_up_and_transport', 'wt_2'),
        ('/mm/mill', 'mm_2'),
        ('/sm/sort', 'sm_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/wt/pick_up_and_transport', 'wt_1'),
        ('/mm/deburr', 'mm_1'),
        ('/sm/transport', 'sm_1'),
        ('/pm/punch_gill', 'pm_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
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
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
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
    ],
    'WF_1106': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/ov/burn', 'ov_2'),
        ('/wt/pick_up_and_transport', 'wt_2'),
        ('/mm/deburr', 'mm_2'),
        ('/sm/transport', 'sm_2'),
        ('/dm/cylindrical_drill', 'dm_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
    ],
    'WF_1107': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/ov/burn', 'ov_1'),
        ('/wt/pick_up_and_transport', 'wt_1'),
        ('/mm/mill', 'mm_1'),
        ('/sm/transport', 'sm_1'),
        ('/pm/punch_recesses', 'pm_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
    ],
}

# ==============================================================================
# Service time parameters (mean, std) per activity
# ==============================================================================

SERVICE_PARAMS = {
    '/mm/mill': (8.76, 4.11),
    '/mm/drill': (12.21, 5.62),
    '/sm/sort': (15.64, 9.34),
    '/mm/deburr': (15.68, 0.86),
    '/dm/lower': (16.10, 2.05),
    '/mm/transport_from_to': (16.62, 6.24),
    '/hw/human_review': (17.94, 28.16),
    '/sm/transport': (21.12, 7.10),
    '/pm/punch_recesses': (24.74, 0.71),
    '/pm/punch_ribbing': (25.77, 3.79),
    '/pm/punch_gill': (29.65, 1.94),
    '/dm/cylindrical_drill': (32.00, 2.95),
    '/wt/pick_up_and_transport': (33.69, 8.18),
    '/ov/burn': (35.46, 33.76),
    '/hbw/store': (38.95, 2.82),
    '/hbw/unload': (39.02, 10.86),
    '/hbw/store_empty_bucket': (40.02, 9.43),
    '/hbw/get_empty_bucket': (40.44, 5.23),
    '/vgr/pick_up_and_transport': (40.78, 11.84),
    '/ov/temper': (53.81, 1.28),
}

# ==============================================================================
# Failure rates per activity
# ==============================================================================

FAILURE_RATES = {
    '/hbw/unload': 0.053,
    '/hbw/store_empty_bucket': 0.054,
    '/wt/pick_up_and_transport': 0.098,
    '/vgr/pick_up_and_transport': 0.008,
}

# ==============================================================================
# Variant probabilities
# ==============================================================================

VARIANT_NAMES = ['WF_101', 'WF_102', 'WF_103', 'WF_104', 'WF_105',
                 'WF_108', 'WF_109', 'WF_1106', 'WF_1107']
VARIANT_PROBS = [6/38, 5/38, 5/38, 5/38, 4/38, 3/38, 4/38, 4/38, 2/38]

# ==============================================================================
# Arrival process parameters (from empirical analysis)
# ==============================================================================

INTER_ARRIVAL_MEAN = 140.3  # seconds
INTER_ARRIVAL_MIN = 0.6     # seconds


def _sample_service_time(activity, rng):
    """Sample a service time for an activity from a lognormal distribution."""
    mean, std = SERVICE_PARAMS.get(activity, (30.0, 10.0))
    var = std ** 2
    sigma = np.sqrt(np.log(1 + var / mean ** 2))
    mu = np.log(mean) - sigma ** 2 / 2
    return max(0.1, rng.lognormal(mu, sigma))


def _sample_inter_arrival(rng):
    """Sample an inter-arrival time."""
    gap = rng.exponential(INTER_ARRIVAL_MEAN)
    return max(INTER_ARRIVAL_MIN, gap)


def _should_fail(activity, rng):
    """Determine if an activity attempt fails."""
    if not FAILURES_ENABLED:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return rng.random() < rate


# ==============================================================================
# Simulation functions
# ==============================================================================

def _process_case(env, case_id, variant, routing, resources, event_log, rng):
    """Process a single case through its routing."""
    case_arrival = env.now
    
    for activity, resource_key in routing:
        resource = resources[resource_key]
        
        # Record queue entry time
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
            
            # Check for failure
            failed = _should_fail(activity, rng)
            state = 'failure' if failed else 'success'
            
            # Record event
            event_log.append({
                'case_id': case_id,
                'variant': variant,
                'activity': activity,
                'resource': resource_key,
                'case_arrival': case_arrival,
                'queue_enter': queue_enter,
                'time:timestamp': service_start,
                'operation_end_time': service_end,
                'lifecycle:state': state,
            })
            
            # If failed, retry (same activity, same resource)
            if failed:
                retry_queue_enter = env.now
                with resource.request() as req:
                    yield req
                    retry_start = env.now
                    
                    retry_service_time = _sample_service_time(activity, rng)
                    yield env.timeout(retry_service_time)
                    retry_end = env.now
                    
                    # Retry always succeeds (matching observed behavior)
                    event_log.append({
                        'case_id': case_id,
                        'variant': variant,
                        'activity': activity,
                        'resource': resource_key,
                        'case_arrival': case_arrival,
                        'queue_enter': retry_queue_enter,
                        'time:timestamp': retry_start,
                        'operation_end_time': retry_end,
                        'lifecycle:state': 'success',
                    })


def _generate_cases(env, resources, event_log, rng):
    """Generate cases according to the arrival process."""
    case_counter = 0
    
    while True:
        # Sample inter-arrival time
        gap = _sample_inter_arrival(rng) / ARRIVAL_RATE_SCALE
        
        yield env.timeout(gap)
        
        if env.now >= SIMULATION_TIME:
            break
        
        # Select variant
        variant = rng.choice(VARIANT_NAMES, p=VARIANT_PROBS)
        routing = ROUTING[variant]
        
        case_id = f"case_{case_counter}"
        case_counter += 1
        
        # Start processing this case
        env.process(_process_case(env, case_id, variant, routing, resources, event_log, rng))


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
    
    # Event log
    event_log = []
    
    # Run simulation
    env.process(_generate_cases(env, resources, event_log, rng))
    env.run(until=sim_time)
    
    # Convert to DataFrame
    df = pd.DataFrame(event_log)
    
    # Ensure correct column order
    columns = ['case_id', 'variant', 'activity', 'resource', 'case_arrival',
               'queue_enter', 'time:timestamp', 'operation_end_time', 'lifecycle:state']
    df = df[columns]
    
    return df


if __name__ == '__main__':
    # Demo run
    df = run_single_replication(42)
    print(f"Generated {len(df)} events for {df['case_id'].nunique()} cases")
    print(f"Time span: {df['time:timestamp'].min():.1f} - {df['operation_end_time'].max():.1f}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Resources: {df['resource'].nunique()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(f"Variants: {df['variant'].nunique()}")
