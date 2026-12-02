"""
Discrete-event simulation of a manufacturing system based on event log data.
"""

import random
import numpy as np
import pandas as pd
import simpy

# ==============================================================================
# Module-level knobs (read at call time inside run_single_replication)
# ==============================================================================
RESOURCE_CAPACITIES = {
    'hbw_1': 1,
    'hbw_2': 1,
    'vgr_1': 1,
    'vgr_2': 1,
    'ov_1': 1,
    'ov_2': 1,
    'wt_1': 1,
    'wt_2': 1,
    'mm_1': 1,
    'mm_2': 1,
    'sm_1': 1,
    'sm_2': 1,
    'dm_2': 1,
    'pm_1': 1,
    'hw_1': 1,
}

SIMULATION_TIME = 5944.0  # seconds (observation window)
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ==============================================================================
# Variant definitions: routing, resources, service times, failure rates
# ==============================================================================

# Activity -> (resource, service_time_params, failure_rate)
# Service time: lognormal(shape, scale) fitted from data
ACTIVITY_PARAMS = {
    '/hbw/unload':              ('hbw_2', (1.762, 26.973), 0.053),
    '/vgr/pick_up_and_transport': ('vgr_1', (0.365, 38.557), 0.008),
    '/hbw/store_empty_bucket':  ('hbw_2', (0.239, 38.967), 0.054),
    '/ov/burn':                 ('ov_1',  (0.423, 30.720), 0.000),
    '/ov/temper':               ('ov_1',  (0.023, 53.798), 0.000),
    '/wt/pick_up_and_transport': ('wt_1', (0.192, 32.977), 0.098),
    '/mm/mill':                 ('mm_1',  (0.393, 8.041),  0.000),
    '/mm/deburr':               ('mm_1',  (0.051, 15.657), 0.000),
    '/sm/sort':                 ('sm_1',  (0.377, 14.247), 0.000),
    '/mm/drill':                ('mm_2',  (0.490, 10.935), 0.000),
    '/hw/human_review':         ('hw_1',  (1.507, 5.825),  0.000),
    '/hbw/get_empty_bucket':    ('hbw_1', (0.118, 40.146), 0.000),
    '/sm/transport':            ('sm_1',  (0.272, 20.266), 0.000),
    '/dm/lower':                ('dm_2',  (0.105, 16.009), 0.000),
    '/hbw/store':               ('hbw_1', (0.070, 38.860), 0.000),
    '/pm/punch_recesses':       ('pm_1',  (0.025, 24.732), 0.000),
    '/dm/cylindrical_drill':    ('dm_2',  (0.083, 31.892), 0.000),
    '/pm/punch_gill':           ('pm_1',  (0.052, 29.608), 0.000),
    '/pm/punch_ribbing':        ('pm_1',  (0.121, 25.567), 0.000),
    '/mm/transport_from_to':    ('mm_2',  (0.285, 15.919), 0.000),
}

# Variant routing (canonical sequences from complete cases)
VARIANT_ROUTING = {
    'WF_101': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/vgr/pick_up_and_transport', '/ov/burn', '/ov/temper',
        '/wt/pick_up_and_transport', '/mm/mill', '/mm/deburr',
        '/sm/sort', '/vgr/pick_up_and_transport', '/hw/human_review',
        '/vgr/pick_up_and_transport', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_102': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/ov/burn',
        '/hbw/store_empty_bucket', '/wt/pick_up_and_transport',
        '/mm/drill', '/sm/transport', '/dm/lower',
        '/vgr/pick_up_and_transport', '/hw/human_review',
        '/vgr/pick_up_and_transport', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_103': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/vgr/pick_up_and_transport', '/ov/burn', '/ov/temper',
        '/wt/pick_up_and_transport', '/mm/mill', '/mm/deburr',
        '/sm/transport', '/pm/punch_recesses',
        '/vgr/pick_up_and_transport', '/hw/human_review',
    ],
    'WF_104': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/ov/burn', '/wt/pick_up_and_transport', '/mm/mill',
        '/sm/sort', '/vgr/pick_up_and_transport',
        '/wt/pick_up_and_transport', '/mm/deburr',
        '/sm/transport', '/pm/punch_gill',
        '/vgr/pick_up_and_transport', '/hw/human_review',
        '/vgr/pick_up_and_transport', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_105': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/vgr/pick_up_and_transport', '/ov/burn',
        '/wt/pick_up_and_transport', '/mm/deburr', '/sm/sort',
        '/vgr/pick_up_and_transport', '/hw/human_review',
        '/vgr/pick_up_and_transport', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_108': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/ov/burn', '/wt/pick_up_and_transport', '/mm/drill',
        '/mm/deburr', '/sm/sort', '/vgr/pick_up_and_transport',
        '/hw/human_review', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_109': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/vgr/pick_up_and_transport', '/ov/burn', '/ov/temper',
        '/wt/pick_up_and_transport', '/mm/mill', '/mm/deburr',
        '/sm/transport', '/pm/punch_ribbing',
        '/vgr/pick_up_and_transport', '/hw/human_review',
    ],
    'WF_1106': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/ov/burn', '/wt/pick_up_and_transport', '/mm/deburr',
        '/sm/transport', '/dm/cylindrical_drill',
        '/vgr/pick_up_and_transport', '/hw/human_review',
        '/vgr/pick_up_and_transport', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_1107': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/vgr/pick_up_and_transport', '/ov/burn',
        '/wt/pick_up_and_transport', '/mm/transport_from_to',
        '/sm/transport', '/pm/punch_ribbing',
        '/vgr/pick_up_and_transport', '/hw/human_review',
        '/vgr/pick_up_and_transport', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/hbw/store',
    ],
}

# Variant mix probabilities (from observed case counts)
VARIANT_MIX = {
    'WF_101': 6/38,
    'WF_102': 5/38,
    'WF_103': 5/38,
    'WF_104': 5/38,
    'WF_105': 4/38,
    'WF_108': 3/38,
    'WF_109': 4/38,
    'WF_1106': 4/38,
    'WF_1107': 2/38,
}

# Resource pools for shared resources
SHARED_RESOURCES = {
    '/vgr/pick_up_and_transport': ['vgr_1', 'vgr_2'],
    '/ov/burn': ['ov_1', 'ov_2'],
    '/wt/pick_up_and_transport': ['wt_1', 'wt_2'],
    '/mm/mill': ['mm_1', 'mm_2'],
    '/mm/deburr': ['mm_1', 'mm_2'],
    '/sm/sort': ['sm_1', 'sm_2'],
    '/sm/transport': ['sm_1', 'sm_2'],
    '/mm/transport_from_to': ['mm_1', 'mm_2'],
    '/hbw/store_empty_bucket': ['hbw_1', 'hbw_2'],
}

# ==============================================================================
# Arrival process parameters (from observed data)
# ==============================================================================
# Bursts: (size, within-burst IAT mean, within-burst IAT std)
# Inter-burst gaps: exponential with mean ~425s
BURST_SIZES = [4, 9, 4, 5, 1, 1, 1, 1, 7, 1, 1, 2, 1]  # observed burst sizes
BURST_SIZE_MEAN = np.mean(BURST_SIZES)
BURST_SIZE_STD = np.std(BURST_SIZES)
WITHIN_BURST_IAT_MEAN = 3.0  # seconds
WITHIN_BURST_IAT_STD = 3.0
INTER_BURST_GAP_MEAN = 425.0  # seconds
INTER_BURST_GAP_STD = 340.0

# ==============================================================================
# Simulation functions
# ==============================================================================

def get_resource_for_activity(activity, rng):
    """Select a resource for an activity, respecting shared resource pools."""
    if activity in SHARED_RESOURCES:
        pool = SHARED_RESOURCES[activity]
        return rng.choice(pool)
    else:
        return ACTIVITY_PARAMS[activity][0]


def sample_service_time(activity, rng):
    """Sample service time from lognormal distribution."""
    shape, scale = ACTIVITY_PARAMS[activity][1]
    return max(0.1, rng.lognormal(np.log(scale) - 0.5 * shape**2, shape))


def should_fail(activity, rng):
    """Determine if an activity fails."""
    if not FAILURES_ENABLED:
        return False
    failure_rate = ACTIVITY_PARAMS[activity][2]
    return rng.random() < failure_rate


def sample_variant(rng):
    """Sample a variant based on observed mix."""
    variants = list(VARIANT_MIX.keys())
    probs = list(VARIANT_MIX.values())
    return rng.choice(variants, p=probs)


def sample_arrival_time(rng):
    """Sample inter-arrival time using burst model."""
    # Within-burst IAT
    iat = rng.normal(WITHIN_BURST_IAT_MEAN, WITHIN_BURST_IAT_STD)
    return max(0.1, iat)


def sample_inter_burst_gap(rng):
    """Sample inter-burst gap."""
    gap = rng.normal(INTER_BURST_GAP_MEAN, INTER_BURST_GAP_STD)
    return max(60.0, gap)


def sample_burst_size(rng):
    """Sample burst size."""
    size = int(round(rng.normal(BURST_SIZE_MEAN, BURST_SIZE_STD)))
    return max(1, min(size, 15))


def arrival_process(env, resources, event_log, rng):
    """Generate cases in bursts."""
    case_counter = [0]
    
    while True:
        # Sample burst size
        burst_size = sample_burst_size(rng)
        
        # Generate cases in burst
        for i in range(burst_size):
            case_id = f"case_{case_counter[0]}"
            case_counter[0] += 1
            variant = sample_variant(rng)
            routing = VARIANT_ROUTING[variant]
            
            # Start case processing
            env.process(process_case(env, case_id, variant, routing, resources, event_log, rng))
            
            # Wait for next case in burst (except last)
            if i < burst_size - 1:
                iat = sample_arrival_time(rng) / ARRIVAL_RATE_SCALE
                yield env.timeout(iat)
        
        # Wait for next burst
        gap = sample_inter_burst_gap(rng) / ARRIVAL_RATE_SCALE
        yield env.timeout(gap)


def process_case(env, case_id, variant, routing, resources, event_log, rng):
    """Process a single case through its routing."""
    case_arrival = env.now
    
    for activity in routing:
        resource_name = get_resource_for_activity(activity, rng)
        resource = resources[resource_name]
        
        # Queue for resource
        queue_enter = env.now
        
        # Request resource
        with resource.request() as req:
            yield req
            service_start = env.now
            
            # Sample service time
            service_time = sample_service_time(activity, rng)
            
            # Execute service
            yield env.timeout(service_time)
            service_end = env.now
            
            # Determine success/failure
            failed = should_fail(activity, rng)
            state = 'failure' if failed else 'success'
            
            # Record event
            event_log.append({
                'case_id': case_id,
                'variant': variant,
                'activity': activity,
                'resource': resource_name,
                'case_arrival': case_arrival,
                'queue_enter': queue_enter,
                'time:timestamp': service_start,
                'operation_end_time': service_end,
                'lifecycle:state': state,
            })
            
            # If failed, retry (repeat this activity)
            if failed:
                # Retry immediately
                queue_enter_retry = env.now
                with resource.request() as req_retry:
                    yield req_retry
                    service_start_retry = env.now
                    
                    service_time_retry = sample_service_time(activity, rng)
                    yield env.timeout(service_time_retry)
                    service_end_retry = env.now
                    
                    # Retry always succeeds (simplification)
                    event_log.append({
                        'case_id': case_id,
                        'variant': variant,
                        'activity': activity,
                        'resource': resource_name,
                        'case_arrival': case_arrival,
                        'queue_enter': queue_enter_retry,
                        'time:timestamp': service_start_retry,
                        'operation_end_time': service_end_retry,
                        'lifecycle:state': 'success',
                    })


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures = FAILURES_ENABLED
    
    # Seed RNGs
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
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
    
    # Convert to DataFrame
    df = pd.DataFrame(event_log)
    
    # Ensure correct column order
    cols = ['case_id', 'variant', 'activity', 'resource', 'case_arrival',
            'queue_enter', 'time:timestamp', 'operation_end_time', 'lifecycle:state']
    df = df[cols]
    
    return df


if __name__ == "__main__":
    # Demo run
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(f"\nFirst 10 events:")
    print(df.head(10).to_string())
