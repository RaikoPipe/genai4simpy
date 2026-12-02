"""
Discrete-event simulation of a manufacturing system with 9 product variants,
15 resources, and probabilistic failures on specific activities.

Derived from event log analysis of data/event_log.csv.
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
    'hw_1': 1,
    'mm_1': 1, 'mm_2': 1,
    'ov_1': 1, 'ov_2': 1,
    'pm_1': 1,
    'sm_1': 1, 'sm_2': 1,
    'vgr_1': 1, 'vgr_2': 1,
    'wt_1': 1, 'wt_2': 1,
    'dm_2': 1,
}

SIMULATION_TIME = 5500.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ==============================================================================
# Service time distribution parameters per activity
# Format: (dist_name, params_for_scipy_rvs)
# ==============================================================================
SERVICE_TIME_PARAMS = {
    '/hbw/unload': ('norm', (36.18, 9.98)),
    '/vgr/pick_up_and_transport': ('norm', (36.37, 11.97)),
    '/hbw/store_empty_bucket': ('lognorm', (0.0977, 0, 36.84)),
    '/ov/burn': ('gamma', (25.90, 0, 1.176)),
    '/ov/temper': ('lognorm', (0.0093, 0, 51.71)),
    '/mm/mill': ('lognorm', (0.464, 0, 7.79)),
    '/mm/deburr': ('lognorm', (0.345, 0, 15.50)),
    '/sm/sort': ('lognorm', (0.237, 0, 11.42)),
    '/sm/transport': ('lognorm', (0.311, 0, 17.71)),
    '/mm/drill': ('norm', (13.71, 8.47)),
    '/dm/lower': ('norm', (13.84, 0.007)),
    '/pm/punch_recesses': ('norm', (23.75, 0.1)),
    '/pm/punch_ribbing': ('norm', (23.55, 0.3)),
    '/pm/punch_gill': ('norm', (26.56, 1.57)),
    '/mm/transport_from_to': ('norm', (12.35, 0.11)),
    '/hw/human_review': ('norm', (41.30, 51.49)),
    '/hbw/get_empty_bucket': ('lognorm', (0.103, 0, 38.17)),
    '/hbw/store': ('norm', (37.20, 3.30)),
    '/dm/drill': ('lognorm', (0.348, 0, 25.54)),
    '/dm/cylindrical_drill': ('norm', (43.0, 5.5)),
    '/wt/pick_up_and_transport': ('norm', (27.71, 1.66)),
}

# Failure rates per activity
FAILURE_RATES = {
    '/hbw/unload': 0.054,
    '/vgr/pick_up_and_transport': 0.029,
}

# ==============================================================================
# Routing definitions per variant
# Each step: (activity_name, resource_name) or (activity, resource, prob) for optional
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
        ('/hbw/get_empty_bucket', 'hbw_1', 0.5),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/store', 'hbw_1'),
    ],
    'WF_102': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2', 0.5),
        ('/ov/burn', 'ov_2'),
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
        ('/pm/punch_recesses', 'pm_1', 0.5),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/store', 'hbw_1'),
    ],
    'WF_104': [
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
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/store', 'hbw_1'),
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
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/get_empty_bucket', 'hbw_1', 0.5),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/store', 'hbw_1'),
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
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/store', 'hbw_1'),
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
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/store', 'hbw_1'),
    ],
    'WF_1106': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr_2'),
        ('/ov/burn', 'ov_2'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/wt/pick_up_and_transport', 'wt_2'),
        ('/mm/transport_from_to', 'mm_2'),
        ('/sm/transport', 'sm_2'),
        ('/dm/cylindrical_drill', 'dm_2', 0.5),
        ('/dm/drill', 'dm_2', 0.5),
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
        ('/mm/transport_from_to', 'mm_1'),
        ('/sm/transport', 'sm_1'),
        ('/pm/punch_gill', 'pm_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hw/human_review', 'hw_1'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/vgr/pick_up_and_transport', 'vgr_1'),
        ('/hbw/store', 'hbw_1'),
    ],
}

# Variant probabilities (normalized to sum to 1.0)
VARIANT_PROBS = {
    'WF_101': 0.1081081081081081,
    'WF_102': 0.13513513513513514,
    'WF_103': 0.13513513513513514,
    'WF_104': 0.08108108108108109,
    'WF_105': 0.1081081081081081,
    'WF_108': 0.08108108108108109,
    'WF_109': 0.08108108108108109,
    'WF_1106': 0.16216216216216217,
    'WF_1107': 0.1081081081081081,
}

# Inter-arrival time distribution (from observed data)
IAT_PARAMS = ('norm', (145.1, 75.8))


def sample_service_time(activity, rng):
    """Sample a service time for the given activity."""
    dist_name, params = SERVICE_TIME_PARAMS.get(activity, ('norm', (30, 10)))
    if dist_name == 'norm':
        loc, scale = params
        t = rng.normal(loc, scale)
        return max(t, 0.1)
    elif dist_name == 'lognorm':
        s, loc, scale = params
        t = rng.lognormal(loc, s, 1)[0] * scale
        return max(t, 0.1)
    elif dist_name == 'gamma':
        shape, loc, scale = params
        t = rng.gamma(shape, scale)
        return max(t, 0.1)
    else:
        return max(rng.normal(30, 10), 0.1)


def sample_inter_arrival(rng):
    """Sample an inter-arrival time."""
    dist_name, params = IAT_PARAMS
    if dist_name == 'norm':
        loc, scale = params
        t = rng.normal(loc, scale)
        return max(t, 1.0)
    return max(t, 1.0)


def resolve_routing(variant, rng):
    """Resolve optional steps in the routing for a given variant."""
    base_routing = ROUTING[variant]
    resolved = []
    for step in base_routing:
        if len(step) == 3:
            activity, resource, prob = step
            if rng.random() < prob:
                resolved.append((activity, resource))
        else:
            resolved.append(step)
    return resolved


def should_fail(activity, rng):
    """Determine if an activity attempt should fail."""
    if not FAILURES_ENABLED:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return rng.random() < rate


def execute_step(env, case_id, variant, activity, resource, sim_resource, event_log, case_arrival, rng):
    """Execute a single step, handling failures and retries."""
    queue_enter = env.now
    
    with sim_resource.request() as req:
        yield req
        service_start = env.now
        service_time = sample_service_time(activity, rng)
        yield env.timeout(service_time)
        service_end = env.now
        
        failed = should_fail(activity, rng)
        state = 'failure' if failed else 'success'
        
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
        
        return not failed


def process_case(env, case_id, variant, resources, event_log, rng):
    """Process a single case through its routing."""
    case_arrival = env.now
    routing = resolve_routing(variant, rng)
    
    for activity, resource in routing:
        sim_resource = resources[resource]
        success = False
        while not success:
            success = yield from execute_step(
                env, case_id, variant, activity, resource, 
                sim_resource, event_log, case_arrival, rng
            )


def generate_arrivals(env, resources, event_log, rng):
    """Generate case arrivals."""
    case_counter = 0
    variant_names = list(VARIANT_PROBS.keys())
    variant_probs = list(VARIANT_PROBS.values())
    
    while True:
        variant = rng.choice(variant_names, p=variant_probs)
        case_id = f"case_{case_counter}"
        case_counter += 1
        
        env.process(process_case(env, case_id, variant, resources, event_log, rng))
        
        iat = sample_inter_arrival(rng) / ARRIVAL_RATE_SCALE
        yield env.timeout(iat)


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    random.seed(seed)
    rng = np.random.default_rng(seed)
    
    sim_time = SIMULATION_TIME
    
    env = simpy.Environment()
    
    resources = {}
    for name, capacity in RESOURCE_CAPACITIES.items():
        resources[name] = simpy.Resource(env, capacity=capacity)
    
    event_log = []
    
    env.process(generate_arrivals(env, resources, event_log, rng))
    
    env.run(until=sim_time)
    
    df = pd.DataFrame(event_log)
    
    cols = ['case_id', 'variant', 'activity', 'resource', 'case_arrival',
            'queue_enter', 'time:timestamp', 'operation_end_time', 'lifecycle:state']
    df = df[cols]
    
    return df


if __name__ == '__main__':
    df = run_single_replication(42)
    print(f"Simulation completed: {len(df)} events")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Failures: {len(df[df['lifecycle:state'] == 'failure'])}")
    print(f"\nFirst 10 rows:")
    print(df.head(10).to_string(index=False))
