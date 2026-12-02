"""
Discrete-event simulation of a manufacturing system based on event log analysis.

System structure:
- 9 product variants (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107)
- 17 resources across 9 machine types (hbw, vgr, ov, wt, mm, sm, dm, pm, hw)
- Activities with lognormal service times
- ~4.2% failure rate concentrated in specific activities
- Parallel execution of some activities within a case
"""

import random
import numpy as np
import pandas as pd
import simpy

# Module-level knobs (read at call time inside run_single_replication)
RESOURCE_CAPACITIES = {
    'hbw_1': 1, 'hbw_2': 1,
    'vgr_1': 1, 'vgr_2': 1,
    'ov_1': 1, 'ov_2': 1,
    'wt_1': 1, 'wt_2': 1,
    'mm_1': 1, 'mm_2': 1,
    'sm_1': 1, 'sm_2': 1,
    'dm_1': 1, 'dm_2': 1,
    'pm_1': 1, 'pm_2': 1,
    'hw_1': 1,
}

SIMULATION_TIME = 86400.0  # 1 day in seconds
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# Variant mix (from observed data)
VARIANT_MIX = {
    'WF_101': 0.111,
    'WF_102': 0.111,
    'WF_103': 0.056,
    'WF_104': 0.111,
    'WF_105': 0.056,
    'WF_108': 0.111,
    'WF_109': 0.056,
    'WF_1106': 0.167,
    'WF_1107': 0.111,
}

# Routing definitions per variant
# Each step: (activity, resource, shop_floor)
ROUTING = {
    'WF_101': [
        ('/hbw/unload', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 2),
        ('/hbw/store_empty_bucket', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/ov/burn', 'ov', 1),
        ('/ov/temper', 'ov', 1),
        ('/mm/mill', 'mm', 1),
        ('/mm/deburr', 'mm', 1),
        ('/sm/sort', 'sm', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hw/human_review', 'hw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/get_empty_bucket', 'hbw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/store', 'hbw', 1),
    ],
    'WF_102': [
        ('/hbw/unload', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 2),
        ('/hbw/store_empty_bucket', 'hbw', 2),
        ('/ov/burn', 'ov', 2),
        ('/wt/pick_up_and_transport', 'wt', 2),
        ('/mm/drill', 'mm', 2),
        ('/sm/transport', 'sm', 2),
        ('/dm/lower', 'dm', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hw/human_review', 'hw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/get_empty_bucket', 'hbw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/store', 'hbw', 1),
    ],
    'WF_103': [
        ('/hbw/unload', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 2),
        ('/hbw/store_empty_bucket', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/ov/burn', 'ov', 1),
        ('/ov/temper', 'ov', 1),
        ('/wt/pick_up_and_transport', 'wt', 1),
        ('/mm/mill', 'mm', 1),
        ('/mm/deburr', 'mm', 1),
        ('/sm/transport', 'sm', 1),
        ('/pm/punch_recesses', 'pm', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hw/human_review', 'hw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/get_empty_bucket', 'hbw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/store', 'hbw', 1),
    ],
    'WF_104': [
        ('/hbw/unload', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 2),
        ('/hbw/store_empty_bucket', 'hbw', 2),
        ('/ov/burn', 'ov', 2),
        ('/wt/pick_up_and_transport', 'wt', 2),
        ('/mm/drill', 'mm', 2),
        ('/sm/transport', 'sm', 2),
        ('/dm/lower', 'dm', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hw/human_review', 'hw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/get_empty_bucket', 'hbw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/store', 'hbw', 1),
    ],
    'WF_105': [
        ('/hbw/unload', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 2),
        ('/hbw/store_empty_bucket', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/ov/burn', 'ov', 1),
        ('/ov/temper', 'ov', 1),
        ('/wt/pick_up_and_transport', 'wt', 1),
        ('/mm/mill', 'mm', 1),
        ('/mm/deburr', 'mm', 1),
        ('/sm/sort', 'sm', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hw/human_review', 'hw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/get_empty_bucket', 'hbw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/store', 'hbw', 1),
    ],
    'WF_108': [
        ('/hbw/unload', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 2),
        ('/hbw/store_empty_bucket', 'hbw', 2),
        ('/ov/burn', 'ov', 2),
        ('/wt/pick_up_and_transport', 'wt', 2),
        ('/mm/drill', 'mm', 2),
        ('/sm/transport', 'sm', 2),
        ('/dm/lower', 'dm', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hw/human_review', 'hw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/get_empty_bucket', 'hbw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/store', 'hbw', 1),
    ],
    'WF_109': [
        ('/hbw/unload', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 2),
        ('/hbw/store_empty_bucket', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/ov/burn', 'ov', 1),
        ('/ov/temper', 'ov', 1),
        ('/wt/pick_up_and_transport', 'wt', 1),
        ('/mm/mill', 'mm', 1),
        ('/mm/deburr', 'mm', 1),
        ('/sm/transport', 'sm', 1),
        ('/pm/punch_ribbing', 'pm', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hw/human_review', 'hw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/get_empty_bucket', 'hbw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/store', 'hbw', 1),
    ],
    'WF_1106': [
        ('/hbw/unload', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 2),
        ('/hbw/store_empty_bucket', 'hbw', 2),
        ('/wt/pick_up_and_transport', 'wt', 2),
        ('/mm/transport_from_to', 'mm', 2),
        ('/sm/transport', 'sm', 2),
        ('/dm/cylindrical_drill', 'dm', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hw/human_review', 'hw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/get_empty_bucket', 'hbw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/store', 'hbw', 1),
    ],
    'WF_1107': [
        ('/hbw/unload', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 2),
        ('/hbw/store_empty_bucket', 'hbw', 2),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/ov/burn', 'ov', 1),
        ('/ov/temper', 'ov', 1),
        ('/wt/pick_up_and_transport', 'wt', 1),
        ('/mm/mill', 'mm', 1),
        ('/mm/deburr', 'mm', 1),
        ('/sm/transport', 'sm', 1),
        ('/pm/punch_ribbing', 'pm', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hw/human_review', 'hw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/get_empty_bucket', 'hbw', 1),
        ('/vgr/pick_up_and_transport', 'vgr', 1),
        ('/hbw/store', 'hbw', 1),
    ],
}

# Service time distribution parameters (lognormal: shape, scale)
SERVICE_PARAMS = {
    '/dm/cylindrical_drill': (0.085, 0.0239),
    '/dm/lower': (0.009, 0.0140),
    '/hbw/get_empty_bucket': (0.123, 0.0368),
    '/hbw/store': (0.084, 0.0379),
    '/hbw/store_empty_bucket': (0.155, 0.0406),
    '/hbw/unload': (0.3, 0.0370),
    '/hw/human_review': (1.425, 0.0055),
    '/mm/deburr': (0.023, 0.0145),
    '/mm/drill': (0.527, 0.0129),
    '/mm/mill': (0.387, 0.0061),
    '/mm/transport_from_to': (0.021, 0.0129),
    '/ov/burn': (0.216, 0.0295),
    '/ov/temper': (0.001, 0.0515),
    '/pm/punch_gill': (0.001, 0.0275),
    '/pm/punch_recesses': (0.008, 0.0236),
    '/pm/punch_ribbing': (0.141, 0.0271),
    '/sm/sort': (1.180, 0.0182),
    '/sm/transport': (0.163, 0.0173),
    '/vgr/pick_up_and_transport': (0.361, 0.0381),
    '/wt/pick_up_and_transport': (0.054, 0.0273),
}

# Failure rates per activity (from observed data)
FAILURE_RATES = {
    '/hbw/store_empty_bucket': 0.133,
    '/vgr/pick_up_and_transport': 0.091,
    '/hbw/unload': 0.059,
}

# Inter-arrival time parameters (gamma: shape, scale)
IAT_SHAPE = 1.586
IAT_SCALE = 0.1165


def get_resource_name(machine, shop_floor):
    return f"{machine}_{shop_floor}"


def sample_service_time(activity, rng):
    """Sample service time from fitted distribution."""
    if activity not in SERVICE_PARAMS:
        return 0.03
    shape, scale = SERVICE_PARAMS[activity]
    return rng.lognormal(mean=np.log(scale), sigma=shape)


def should_fail(activity, rng):
    """Determine if an activity fails."""
    if not FAILURES_ENABLED:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return rng.random() < rate


def sample_inter_arrival(rng):
    """Sample inter-arrival time."""
    return rng.gamma(IAT_SHAPE, IAT_SCALE) / ARRIVAL_RATE_SCALE


def select_variant(rng):
    """Select a variant based on observed mix."""
    variants = list(VARIANT_MIX.keys())
    weights = list(VARIANT_MIX.values())
    return rng.choice(variants, p=weights)


def run_case(env, case_id, variant, case_arrival, resources, event_log, rng):
    """Run a single case through the system."""
    routing = ROUTING[variant]
    
    for activity, machine, shop_floor in routing:
        resource_name = get_resource_name(machine, shop_floor)
        resource = resources[resource_name]
        
        service_time = sample_service_time(activity, rng)
        queue_enter = env.now
        
        with resource.request() as req:
            yield req
            service_start = env.now
            
            failed = should_fail(activity, rng)
            state = 'failure' if failed else 'success'
            
            event_log.append({
                'case_id': case_id,
                'variant': variant,
                'activity': activity,
                'resource': resource_name,
                'case_arrival': case_arrival,
                'queue_enter': queue_enter,
                'time:timestamp': service_start,
                'operation_end_time': service_start + service_time,
                'lifecycle:state': state,
            })
            
            yield env.timeout(service_time)
            
            if failed:
                retry_service_time = sample_service_time(activity, rng)
                retry_queue_enter = env.now
                
                with resource.request() as req2:
                    yield req2
                    retry_service_start = env.now
                    
                    event_log.append({
                        'case_id': case_id,
                        'variant': variant,
                        'activity': activity,
                        'resource': resource_name,
                        'case_arrival': case_arrival,
                        'queue_enter': retry_queue_enter,
                        'time:timestamp': retry_service_start,
                        'operation_end_time': retry_service_start + retry_service_time,
                        'lifecycle:state': 'success',
                    })
                    
                    yield env.timeout(retry_service_time)


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
    sim_time = SIMULATION_TIME
    capacities = RESOURCE_CAPACITIES
    
    env = simpy.Environment()
    
    resources = {}
    for name, cap in capacities.items():
        resources[name] = simpy.Resource(env, capacity=cap)
    
    event_log = []
    case_counter = [0]
    
    def arrival_process():
        t = 0.0
        while True:
            iat = sample_inter_arrival(rng)
            t += iat
            if t >= sim_time:
                break
            
            case_counter[0] += 1
            case_id = f"case_{case_counter[0]}"
            variant = select_variant(rng)
            case_arrival = t
            
            env.process(run_case(env, case_id, variant, case_arrival, resources, event_log, rng))
            
            yield env.timeout(0)
    
    env.process(arrival_process())
    env.run(until=sim_time)
    
    return pd.DataFrame(event_log)


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"Activities: {df['activity'].value_counts().to_dict()}")
    print(f"Failures: {len(df[df['lifecycle:state'] == 'failure'])}")
