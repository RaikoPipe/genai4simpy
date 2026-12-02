"""
Discrete-event simulation of a manufacturing system producing workpieces
through a sequence of machining, heat-treatment, and logistics steps.

Derived from event-log analysis of data/event_log.csv.
"""

import random
import numpy as np
import pandas as pd
import simpy

# Module-level knobs (read at call time)
RESOURCE_CAPACITIES = {
    'hbw_1': 1,
    'hbw_2': 1,
    'vgr_1': 1,
    'vgr_2': 1,
    'wt_1': 1,
    'wt_2': 1,
    'mm_1': 1,
    'mm_2': 1,
    'ov_1': 1,
    'ov_2': 1,
    'sm_1': 1,
    'sm_2': 1,
    'dm_1': 1,
    'dm_2': 1,
    'pm_1': 1,
    'hw_1': 1,
}

SIMULATION_TIME: float = 2592000.0  # 30 days in seconds
ARRIVAL_RATE_SCALE: float = 1.0
FAILURES_ENABLED: bool = True

# Resource pools: pool_key -> list of concrete resources
RESOURCE_POOLS = {
    'hbw_1': ['hbw_1'],
    'hbw_2': ['hbw_2'],
    'vgr':   ['vgr_1', 'vgr_2'],
    'wt':    ['wt_1', 'wt_2'],
    'mm':    ['mm_1', 'mm_2'],
    'ov':    ['ov_1', 'ov_2'],
    'sm':    ['sm_1', 'sm_2'],
    'dm':    ['dm_1', 'dm_2'],
    'pm':    ['pm_1'],
    'hw':    ['hw_1'],
}

# Variant routing: list of (activity, resource_pool_key)
VARIANT_ROUTES = {
    'WF_101': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/ov/burn', 'ov'),
        ('/ov/temper', 'ov'),
        ('/mm/mill', 'mm'),
        ('/mm/deburr', 'mm'),
        ('/sm/sort', 'sm'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hw/human_review', 'hw'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/store', 'hbw_1'),
    ],
    'WF_102': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/wt/pick_up_and_transport', 'wt'),
        ('/mm/drill', 'mm'),
        ('/sm/transport', 'sm'),
        ('/dm/lower', 'dm'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hw/human_review', 'hw'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/store', 'hbw_1'),
    ],
    'WF_103': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/ov/burn', 'ov'),
        ('/ov/temper', 'ov'),
        ('/wt/pick_up_and_transport', 'wt'),
        ('/mm/mill', 'mm'),
        ('/mm/deburr', 'mm'),
        ('/sm/transport', 'sm'),
        ('/pm/punch_recesses', 'pm'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hw/human_review', 'hw'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
    ],
    'WF_104': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/ov/burn', 'ov'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/wt/pick_up_and_transport', 'wt'),
        ('/mm/mill', 'mm'),
        ('/sm/sort', 'sm'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/wt/pick_up_and_transport', 'wt'),
        ('/mm/deburr', 'mm'),
        ('/sm/transport', 'sm'),
        ('/pm/punch_gill', 'pm'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hw/human_review', 'hw'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
    ],
    'WF_105': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/ov/burn', 'ov'),
        ('/wt/pick_up_and_transport', 'wt'),
        ('/mm/deburr', 'mm'),
        ('/sm/sort', 'sm'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hw/human_review', 'hw'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr'),
    ],
    'WF_108': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/ov/burn', 'ov'),
        ('/wt/pick_up_and_transport', 'wt'),
        ('/mm/drill', 'mm'),
        ('/mm/deburr', 'mm'),
        ('/sm/sort', 'sm'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hw/human_review', 'hw'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
    ],
    'WF_109': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/ov/burn', 'ov'),
        ('/ov/temper', 'ov'),
        ('/wt/pick_up_and_transport', 'wt'),
        ('/mm/mill', 'mm'),
        ('/mm/deburr', 'mm'),
        ('/sm/transport', 'sm'),
        ('/pm/punch_ribbing', 'pm'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hw/human_review', 'hw'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
    ],
    'WF_1106': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/wt/pick_up_and_transport', 'wt'),
        ('/mm/transport_from_to', 'mm'),
        ('/sm/transport', 'sm'),
        ('/dm/cylindrical_drill', 'dm'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hw/human_review', 'hw'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/store', 'hbw_1'),
    ],
    'WF_1107': [
        ('/hbw/unload', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/store_empty_bucket', 'hbw_2'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/ov/burn', 'ov'),
        ('/wt/pick_up_and_transport', 'wt'),
        ('/mm/drill', 'mm'),
        ('/sm/transport', 'sm'),
        ('/pm/punch_ribbing', 'pm'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hw/human_review', 'hw'),
        ('/vgr/pick_up_and_transport', 'vgr'),
        ('/hbw/get_empty_bucket', 'hbw_1'),
    ],
}

# Service-time distribution parameters
# (dist_name, params)
SERVICE_TIME_PARAMS = {
    '/dm/cylindrical_drill':      ('lognorm', (0.085, 23.91)),
    '/dm/lower':                  ('lognorm', (0.009, 14.01)),
    '/hbw/get_empty_bucket':      ('gamma',   (1.71, 30.24, 3.99)),
    '/hbw/store':                 ('lognorm', (0.084, 37.85)),
    '/hbw/store_empty_bucket':    ('lognorm', (0.155, 40.55)),
    '/hbw/unload':                ('gamma',   (144.14, -106.84, 0.999)),
    '/hw/human_review':           ('lognorm', (1.425, 5.547)),
    '/mm/deburr':                 ('expon',   (14.05, 0.417)),
    '/mm/drill':                  ('gamma',   (260.73, -78.57, 0.357)),
    '/mm/mill':                   ('gamma',   (0.342, 5.05, 2.455)),
    '/mm/transport_from_to':      ('lognorm', (0.021, 12.86)),
    '/ov/burn':                   ('gamma',   (76.78, -25.64, 0.726)),
    '/ov/temper':                 ('lognorm', (0.001, 51.54)),
    '/pm/punch_gill':             ('fixed',   (27.48,)),
    '/pm/punch_recesses':         ('lognorm', (0.008, 23.64)),
    '/pm/punch_ribbing':          ('lognorm', (0.141, 27.12)),
    '/sm/sort':                   ('gamma',   (0.216, 8.36, 124.97)),
    '/sm/transport':              ('gamma',   (176.35, -20.14, 0.214)),
    '/vgr/pick_up_and_transport': ('gamma',   (35.88, -38.75, 2.205)),
    '/wt/pick_up_and_transport':  ('gamma',   (0.587, 25.91, 2.630)),
}

# Failure rates per activity (from observed data)
FAILURE_RATES = {
    '/hbw/store_empty_bucket': 2 / 15,
    '/hbw/unload':              1 / 17,
    '/vgr/pick_up_and_transport': 5 / 55,
}

# Variant mix (uniform - each variant appears equally often)
VARIANT_NAMES = list(VARIANT_ROUTES.keys())
VARIANT_PROBS = np.ones(len(VARIANT_NAMES)) / len(VARIANT_NAMES)

# Observed inter-arrival times (seconds)
_OBSERVED_INTER_ARRIVALS = [
    0.9, 1.7, 1.5, 0.6, 0.8, 0.5, 0.9, 633.5,
    800.0, 317.9, 2.4, 139.1, 0.7, 93.4, 5.5, 2.0, 280.9
]


def _sample_service_time(activity, rng):
    """Sample a service time for the given activity."""
    if activity not in SERVICE_TIME_PARAMS:
        return 10.0
    dist_name, params = SERVICE_TIME_PARAMS[activity]
    if dist_name == 'fixed':
        return params[0]
    elif dist_name == 'lognorm':
        s, scale = params
        return rng.lognormal(mean=np.log(scale), sigma=s)
    elif dist_name == 'gamma':
        a, loc, scale = params
        return rng.gamma(a, scale) + loc
    elif dist_name == 'expon':
        loc, scale = params
        return rng.exponential(scale) + loc
    else:
        return 10.0


def _pick_resource(pool_key, rng):
    """Pick a concrete resource from a pool."""
    resources = RESOURCE_POOLS[pool_key]
    return rng.choice(resources)


def _should_fail(activity, rng, failures_enabled):
    """Determine if an attempt should fail."""
    if not failures_enabled:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return rng.random() < rate


def _generate_inter_arrival(rng, scale):
    """Generate an inter-arrival time using empirical distribution."""
    base = rng.choice(_OBSERVED_INTER_ARRIVALS)
    noise = rng.uniform(0.9, 1.1)
    return base * noise / scale


def _execute_step(env, case_id, variant, activity, pool_key, resources,
                  event_log, failures_enabled, rng, case_arrival):
    """Execute a single step, handling failures and retries."""
    while True:
        concrete_resource = _pick_resource(pool_key, rng)
        queue_enter = env.now

        with resources[concrete_resource].request() as req:
            yield req
            service_start = env.now
            service_time = _sample_service_time(activity, rng)
            will_fail = _should_fail(activity, rng, failures_enabled)

            yield env.timeout(service_time)
            service_end = env.now

            state = 'failure' if will_fail else 'success'
            event_log.append({
                'case_id': case_id,
                'variant': variant,
                'activity': activity,
                'resource': concrete_resource,
                'case_arrival': case_arrival,
                'queue_enter': queue_enter,
                'time:timestamp': service_start,
                'operation_end_time': service_end,
                'lifecycle:state': state,
            })

            if not will_fail:
                break


def _run_case(env, case_id, variant, case_arrival, resources, event_log,
              failures_enabled, rng):
    """Run a single case through its variant route."""
    route = VARIANT_ROUTES[variant]

    for activity, pool_key in route:
        yield from _execute_step(env, case_id, variant, activity, pool_key,
                                resources, event_log, failures_enabled, rng, case_arrival)


def _arrival_process(env, resources, event_log, failures_enabled, rng, scale):
    """Generate cases according to the arrival pattern."""
    case_counter = 0
    while True:
        variant = rng.choice(VARIANT_NAMES, p=VARIANT_PROBS)
        case_id = f"case_{case_counter}"
        case_arrival = env.now

        env.process(_run_case(env, case_id, variant, case_arrival,
                             resources, event_log, failures_enabled, rng))

        case_counter += 1
        inter_arrival = _generate_inter_arrival(rng, scale)
        yield env.timeout(inter_arrival)


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    random.seed(seed)
    rng = np.random.default_rng(seed)

    sim_time = SIMULATION_TIME
    scale = ARRIVAL_RATE_SCALE
    failures = FAILURES_ENABLED

    env = simpy.Environment()

    resources = {}
    for name, cap in RESOURCE_CAPACITIES.items():
        resources[name] = simpy.Resource(env, capacity=cap)

    event_log = []

    env.process(_arrival_process(env, resources, event_log, failures, rng, scale))

    env.run(until=sim_time)

    df = pd.DataFrame(event_log)

    if len(df) > 0:
        df = df[[
            'case_id', 'variant', 'activity', 'resource',
            'case_arrival', 'queue_enter', 'time:timestamp',
            'operation_end_time', 'lifecycle:state'
        ]]

    return df


if __name__ == '__main__':
    import time

    print("Running simulation with seed=42...")
    t0 = time.time()
    df = run_single_replication(42)
    elapsed = time.time() - t0

    print(f"Simulation completed in {elapsed:.1f}s")
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Resources: {df['resource'].nunique()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(f"Successes: {(df['lifecycle:state'] == 'success').sum()}")

    print("\nEvents per activity:")
    print(df.groupby('activity').size().sort_values(ascending=False))

    print("\nEvents per variant:")
    print(df.groupby('variant').size().sort_values(ascending=False))

    print("\nService time stats per activity:")
    df['service_time'] = df['operation_end_time'] - df['time:timestamp']
    stats = df.groupby('activity')['service_time'].agg(['mean', 'std', 'count'])
    print(stats.round(2))

    print("\nQueue time stats per activity:")
    df['queue_time'] = df['time:timestamp'] - df['queue_enter']
    stats = df.groupby('activity')['queue_time'].agg(['mean', 'std', 'count'])
    print(stats.round(2))
