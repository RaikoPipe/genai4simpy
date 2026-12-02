"""
Discrete-event simulation of a manufacturing system with 9 process models,
15 resources, and 21 activities.  Two parallel production lines (1 and 2)
share some resources; pm and dm are single-instance.
"""

import simpy
import pandas as pd
import numpy as np
import random

# =============================================================================
# Module-level knobs (read at call time inside run_single_replication)
# =============================================================================

RESOURCE_CAPACITIES = {
    'hbw_1': 1, 'hbw_2': 1,
    'ov_1': 1, 'ov_2': 1,
    'mm_1': 1, 'mm_2': 1,
    'wt_1': 1, 'wt_2': 1,
    'sm_1': 1, 'sm_2': 1,
    'pm_1': 1,
    'dm_2': 1,
    'hw_1': 1,
    'vgr_1': 1, 'vgr_2': 1,
}

SIMULATION_TIME = 5462.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# =============================================================================
# Service time parameters (mean, std) per activity -- fitted from data
# =============================================================================
SERVICE_PARAMS = {
    '/hbw/unload': (36.2, 10.1),
    '/hbw/store_empty_bucket': (37.0, 3.7),
    '/hbw/get_empty_bucket': (38.4, 4.2),
    '/hbw/store': (37.2, 3.4),
    '/ov/burn': (30.5, 6.1),
    '/ov/temper': (51.7, 0.5),
    '/mm/mill': (8.7, 4.5),
    '/mm/deburr': (17.1, 12.0),
    '/mm/drill': (13.7, 9.1),
    '/mm/transport_from_to': (12.3, 0.1),
    '/wt/pick_up_and_transport': (27.7, 1.7),
    '/sm/sort': (11.8, 3.3),
    '/sm/transport': (18.9, 9.8),
    '/pm/punch_gill': (26.6, 1.8),
    '/pm/punch_recesses': (23.8, 0.1),
    '/pm/punch_ribbing': (23.6, 0.3),
    '/dm/lower': (13.8, 0.0),
    '/dm/drill': (27.1, 10.9),
    '/dm/cylindrical_drill': (43.0, 5.5),
    '/hw/human_review': (41.3, 53.1),
    '/vgr/pick_up_and_transport': (36.4, 12.0),
}

# Failure rates per activity (from observed data: 5 failures / 17 hw reviews)
FAILURE_RATES = {
    '/hw/human_review': 5.0 / 17.0,
}

# Resource assignment per activity
RESOURCE_ASSIGNMENT = {
    '/hbw/unload': 'hbw_2',
    '/hbw/store_empty_bucket': 'hbw_2',
    '/hbw/get_empty_bucket': 'hbw_1',
    '/hbw/store': 'hbw_1',
    '/ov/burn': ('ov_1', 'ov_2'),
    '/ov/temper': 'ov_1',
    '/mm/mill': ('mm_1', 'mm_2'),
    '/mm/deburr': ('mm_1', 'mm_2'),
    '/mm/drill': 'mm_2',
    '/mm/transport_from_to': ('mm_1', 'mm_2'),
    '/wt/pick_up_and_transport': ('wt_1', 'wt_2'),
    '/sm/sort': ('sm_1', 'sm_2'),
    '/sm/transport': ('sm_1', 'sm_2'),
    '/pm/punch_gill': 'pm_1',
    '/pm/punch_recesses': 'pm_1',
    '/pm/punch_ribbing': 'pm_1',
    '/dm/lower': 'dm_2',
    '/dm/drill': 'dm_2',
    '/dm/cylindrical_drill': 'dm_2',
    '/hw/human_review': 'hw_1',
    '/vgr/pick_up_and_transport': ('vgr_1', 'vgr_2'),
}

# Process model definitions (canonical full paths)
PROCESS_MODELS = {
    'WF_101': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/vgr/pick_up_and_transport', '/ov/burn', '/ov/temper',
        '/wt/pick_up_and_transport', '/mm/mill', '/mm/deburr', '/sm/sort',
        '/vgr/pick_up_and_transport', '/hw/human_review',
        '/vgr/pick_up_and_transport', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_102': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/ov/burn', '/wt/pick_up_and_transport', '/mm/drill',
        '/sm/transport', '/dm/lower', '/vgr/pick_up_and_transport',
        '/hw/human_review', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_103': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/vgr/pick_up_and_transport', '/ov/burn', '/ov/temper',
        '/wt/pick_up_and_transport', '/mm/mill', '/mm/deburr',
        '/sm/transport', '/pm/punch_recesses', '/vgr/pick_up_and_transport',
        '/hw/human_review', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_104': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/ov/burn', '/wt/pick_up_and_transport', '/mm/mill', '/sm/sort',
        '/vgr/pick_up_and_transport', '/wt/pick_up_and_transport', '/mm/deburr',
        '/sm/transport', '/pm/punch_gill', '/vgr/pick_up_and_transport',
        '/hw/human_review', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_105': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/vgr/pick_up_and_transport', '/ov/burn', '/wt/pick_up_and_transport',
        '/mm/deburr', '/sm/sort', '/vgr/pick_up_and_transport',
        '/hw/human_review', '/vgr/pick_up_and_transport', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_108': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/ov/burn', '/wt/pick_up_and_transport', '/mm/drill', '/mm/deburr',
        '/sm/sort', '/vgr/pick_up_and_transport', '/vgr/pick_up_and_transport',
        '/hw/human_review', '/vgr/pick_up_and_transport', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_109': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/vgr/pick_up_and_transport', '/ov/burn', '/ov/temper',
        '/wt/pick_up_and_transport', '/mm/mill', '/mm/deburr',
        '/sm/transport', '/pm/punch_ribbing', '/vgr/pick_up_and_transport',
        '/hw/human_review', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_1106': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/ov/burn', '/wt/pick_up_and_transport', '/mm/transport_from_to',
        '/sm/transport', '/dm/drill', '/vgr/pick_up_and_transport',
        '/hw/human_review', '/vgr/pick_up_and_transport', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/hbw/store',
    ],
    'WF_1107': [
        '/hbw/unload', '/vgr/pick_up_and_transport', '/hbw/store_empty_bucket',
        '/vgr/pick_up_and_transport', '/ov/burn', '/wt/pick_up_and_transport',
        '/sm/transport', '/pm/punch_gill', '/vgr/pick_up_and_transport',
        '/hw/human_review', '/hbw/get_empty_bucket',
        '/vgr/pick_up_and_transport', '/vgr/pick_up_and_transport', '/hbw/store',
    ],
}

# Variant proportions (from observed data: 37 cases)
VARIANT_NAMES = ['WF_101','WF_102','WF_103','WF_104','WF_105','WF_108','WF_109','WF_1106','WF_1107']
VARIANT_COUNTS = [4, 5, 5, 3, 4, 3, 3, 6, 4]
VARIANT_PROPORTIONS = [c / sum(VARIANT_COUNTS) for c in VARIANT_COUNTS]

# Arrival process: 37 cases over 5462 s -> mean IAT ~ 147.6 s
ARRIVAL_MEAN = 5462.0 / 37.0


# =============================================================================
# Simulation helpers
# =============================================================================

def _pick_resource(activity):
    r = RESOURCE_ASSIGNMENT[activity]
    if isinstance(r, tuple):
        return random.choice(r)
    return r


def _sample_service_time(activity):
    mean, std = SERVICE_PARAMS[activity]
    if std < 1e-6:
        return mean
    t = np.random.normal(mean, std)
    return max(0.1, t)


def _should_fail(activity, failures_enabled):
    if not failures_enabled:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return random.random() < rate


# =============================================================================
# SimPy processes
# =============================================================================

def _execute_activity(env, case_id, variant, activity, resource_name,
                      case_arrival, events, failures_enabled):
    queue_enter = env.now
    res = env.resources[resource_name]
    with res.request() as req:
        yield req
        service_start = env.now
        duration = _sample_service_time(activity)
        yield env.timeout(duration)
        service_end = env.now
        failed = _should_fail(activity, failures_enabled)
        events.append({
            'case_id': case_id,
            'variant': variant,
            'activity': activity,
            'resource': resource_name,
            'case_arrival': case_arrival,
            'queue_enter': queue_enter,
            'time:timestamp': service_start,
            'operation_end_time': service_end,
            'lifecycle:state': 'failure' if failed else 'success',
        })
        return not failed


def _run_case(env, case_id, variant, activities, case_arrival,
              events, failures_enabled):
    for activity in activities:
        resource_name = _pick_resource(activity)
        ok = yield _execute_activity(
            env, case_id, variant, activity, resource_name,
            case_arrival, events, failures_enabled,
        )
        if not ok:
            break


def _arrival_process(env, case_counter, events, failures_enabled):
    while True:
        iat = np.random.exponential(ARRIVAL_MEAN / ARRIVAL_RATE_SCALE)
        yield env.timeout(iat)
        variant = np.random.choice(VARIANT_NAMES, p=VARIANT_PROPORTIONS)
        case_id = f"case_{case_counter[0]}"
        case_counter[0] += 1
        env.process(_run_case(
            env, case_id, variant, PROCESS_MODELS[variant],
            env.now, events, failures_enabled,
        ))


# =============================================================================
# Public API
# =============================================================================

def run_single_replication(seed):
    random.seed(seed)
    np.random.seed(seed)

    sim_time = SIMULATION_TIME
    failures = FAILURES_ENABLED

    env = simpy.Environment()
    env.resources = {
        name: simpy.Resource(env, capacity=cap)
        for name, cap in RESOURCE_CAPACITIES.items()
    }

    events = []
    case_counter = [0]

    env.process(_arrival_process(env, case_counter, events, failures))
    env.run(until=sim_time)

    return pd.DataFrame(events)


# =============================================================================
# Demo
# =============================================================================

if __name__ == '__main__':
    df = run_single_replication(42)
    n_cases = df['case_id'].nunique()
    print(f"Events: {len(df)}, Cases: {n_cases}")
    if n_cases > 0:
        flow = df.groupby('case_id')['operation_end_time'].max()
        print(f"Mean flow time: {flow.mean():.1f} s")
        print(f"Failure rate: {(df['lifecycle:state']=='failure').mean():.3f}")
        print(f"Events/case: {len(df)/n_cases:.1f}")
