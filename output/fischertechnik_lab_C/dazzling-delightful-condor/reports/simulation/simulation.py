import simpy
import pandas as pd
import numpy as np
from scipy import stats
import random

# =============================================================================
# RESOURCE CAPACITIES
# =============================================================================
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "ov_1": 1, "ov_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "wt_1": 1, "wt_2": 1,
    "dm_2": 1,
    "pm_1": 1,
    "hw_1": 1,
}

SIMULATION_TIME = 6000.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# =============================================================================
# SERVICE TIME DISTRIBUTIONS (lognormal, fitted from observed data)
# =============================================================================
SERVICE_DIST = {
    "/dm/drill":             (3.240, 0.348),
    "/dm/lower":             (2.628, 0.001),
    "/hbw/get_empty_bucket": (3.642, 0.103),
    "/hbw/store":            (3.612, 0.092),
    "/hbw/store_empty_bucket": (3.606, 0.098),
    "/hbw/unload":           (3.263, 0.157),
    "/hw/human_review":      (2.754, 0.500),
    "/mm/deburr":            (2.741, 0.345),
    "/mm/drill":             (2.422, 0.641),
    "/mm/mill":              (2.052, 0.464),
    "/mm/transport_from_to": (2.514, 0.010),
    "/ov/burn":              (3.397, 0.198),
    "/ov/temper":            (3.946, 0.010),
    "/pm/punch_gill":        (3.278, 0.061),
    "/sm/sort":              (2.435, 0.237),
    "/sm/transport":         (2.874, 0.311),
    "/vgr/pick_up_and_transport": (3.519, 0.421),
    "/wt/pick_up_and_transport": (3.320, 0.060),
}

# =============================================================================
# FAILURE PROBABILITIES (estimated from observed data)
# =============================================================================
FAILURE_PROB = {
    "/hbw/unload": 0.054,
    "/vgr/pick_up_and_transport": 0.029,
}

# =============================================================================
# VARIANT MIX (observed proportions)
# =============================================================================
VARIANTS = ["WF_101", "WF_102", "WF_103", "WF_104", "WF_105", "WF_108", "WF_109", "WF_1106", "WF_1107"]
VARIANT_WEIGHTS = [4, 5, 5, 3, 4, 3, 3, 6, 4]
VARIANT_PROBS = [w / sum(VARIANT_WEIGHTS) for w in VARIANT_WEIGHTS]

# =============================================================================
# ROUTING DEFINITIONS
# =============================================================================
ROUTING = {
    "WF_101": [
        ("single", "/hbw/unload", "hbw_2"),
        ("single", "/vgr/pick_up_and_transport", "vgr_2"),
        ("parallel", [("/hbw/store_empty_bucket", "hbw_2"), ("/vgr/pick_up_and_transport", "vgr_1")]),
        ("single", "/ov/burn", "ov_1"),
        ("single", "/ov/temper", "ov_1"),
        ("single", "/wt/pick_up_and_transport", "wt_1"),
        ("single", "/mm/mill", "mm_1"),
        ("single", "/mm/deburr", "mm_1"),
        ("single", "/sm/sort", "sm_1"),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hw/human_review", "hw_1"),
        ("parallel", [("/vgr/pick_up_and_transport", "vgr_1"), ("/hbw/get_empty_bucket", "hbw_1")]),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hbw/store", "hbw_1"),
    ],
    "WF_103": [
        ("single", "/hbw/unload", "hbw_2"),
        ("single", "/vgr/pick_up_and_transport", "vgr_2"),
        ("parallel", [("/hbw/store_empty_bucket", "hbw_2"), ("/vgr/pick_up_and_transport", "vgr_1")]),
        ("single", "/ov/burn", "ov_1"),
        ("single", "/ov/temper", "ov_1"),
        ("single", "/wt/pick_up_and_transport", "wt_1"),
        ("single", "/mm/mill", "mm_1"),
        ("single", "/mm/deburr", "mm_1"),
        ("single", "/sm/transport", "sm_1"),
        ("single", "/pm/punch_gill", "pm_1"),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hw/human_review", "hw_1"),
        ("parallel", [("/vgr/pick_up_and_transport", "vgr_1"), ("/hbw/get_empty_bucket", "hbw_1")]),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hbw/store", "hbw_1"),
    ],
    "WF_105": [
        ("single", "/hbw/unload", "hbw_2"),
        ("single", "/vgr/pick_up_and_transport", "vgr_2"),
        ("parallel", [("/hbw/store_empty_bucket", "hbw_2"), ("/vgr/pick_up_and_transport", "vgr_1")]),
        ("single", "/ov/burn", "ov_1"),
        ("single", "/wt/pick_up_and_transport", "wt_1"),
        ("single", "/mm/deburr", "mm_1"),
        ("single", "/sm/sort", "sm_1"),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hw/human_review", "hw_1"),
        ("parallel", [("/vgr/pick_up_and_transport", "vgr_1"), ("/hbw/get_empty_bucket", "hbw_1")]),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hbw/store", "hbw_1"),
    ],
    "WF_109": [
        ("single", "/hbw/unload", "hbw_2"),
        ("single", "/vgr/pick_up_and_transport", "vgr_2"),
        ("parallel", [("/hbw/store_empty_bucket", "hbw_2"), ("/vgr/pick_up_and_transport", "vgr_1")]),
        ("single", "/ov/burn", "ov_1"),
        ("single", "/ov/temper", "ov_1"),
        ("single", "/wt/pick_up_and_transport", "wt_1"),
        ("single", "/mm/mill", "mm_1"),
        ("single", "/mm/deburr", "mm_1"),
        ("single", "/sm/transport", "sm_1"),
        ("single", "/pm/punch_gill", "pm_1"),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hw/human_review", "hw_1"),
        ("parallel", [("/vgr/pick_up_and_transport", "vgr_1"), ("/hbw/get_empty_bucket", "hbw_1")]),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hbw/store", "hbw_1"),
    ],
    "WF_1107": [
        ("single", "/hbw/unload", "hbw_2"),
        ("single", "/vgr/pick_up_and_transport", "vgr_2"),
        ("parallel", [("/hbw/store_empty_bucket", "hbw_2"), ("/vgr/pick_up_and_transport", "vgr_1")]),
        ("single", "/ov/burn", "ov_1"),
        ("single", "/wt/pick_up_and_transport", "wt_1"),
        ("single", "/sm/transport", "sm_1"),
        ("single", "/pm/punch_gill", "pm_1"),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hw/human_review", "hw_1"),
        ("parallel", [("/vgr/pick_up_and_transport", "vgr_1"), ("/hbw/get_empty_bucket", "hbw_1")]),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hbw/store", "hbw_1"),
    ],
    "WF_102": [
        ("single", "/hbw/unload", "hbw_2"),
        ("single", "/vgr/pick_up_and_transport", "vgr_2"),
        ("parallel", [("/hbw/store_empty_bucket", "hbw_2"), ("/ov/burn", "ov_2")]),
        ("single", "/wt/pick_up_and_transport", "wt_2"),
        ("single", "/mm/drill", "mm_2"),
        ("single", "/sm/transport", "sm_2"),
        ("single", "/dm/lower", "dm_2"),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hw/human_review", "hw_1"),
        ("parallel", [("/vgr/pick_up_and_transport", "vgr_1"), ("/hbw/get_empty_bucket", "hbw_1")]),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hbw/store", "hbw_1"),
    ],
    "WF_104": [
        ("single", "/hbw/unload", "hbw_2"),
        ("single", "/vgr/pick_up_and_transport", "vgr_2"),
        ("parallel", [("/hbw/store_empty_bucket", "hbw_2"), ("/ov/burn", "ov_2")]),
        ("single", "/wt/pick_up_and_transport", "wt_2"),
        ("single", "/mm/mill", "mm_2"),
        ("single", "/sm/sort", "sm_2"),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/wt/pick_up_and_transport", "wt_2"),
        ("single", "/mm/deburr", "mm_2"),
        ("single", "/sm/transport", "sm_2"),
        ("single", "/pm/punch_gill", "pm_1"),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hw/human_review", "hw_1"),
        ("parallel", [("/vgr/pick_up_and_transport", "vgr_1"), ("/hbw/get_empty_bucket", "hbw_1")]),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hbw/store", "hbw_1"),
    ],
    "WF_108": [
        ("single", "/hbw/unload", "hbw_2"),
        ("single", "/vgr/pick_up_and_transport", "vgr_2"),
        ("parallel", [("/hbw/store_empty_bucket", "hbw_2"), ("/ov/burn", "ov_2")]),
        ("single", "/wt/pick_up_and_transport", "wt_2"),
        ("single", "/mm/drill", "mm_2"),
        ("single", "/mm/deburr", "mm_2"),
        ("single", "/sm/sort", "sm_2"),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hw/human_review", "hw_1"),
        ("parallel", [("/vgr/pick_up_and_transport", "vgr_1"), ("/hbw/get_empty_bucket", "hbw_1")]),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hbw/store", "hbw_1"),
    ],
    "WF_1106": [
        ("single", "/hbw/unload", "hbw_2"),
        ("single", "/vgr/pick_up_and_transport", "vgr_2"),
        ("parallel", [("/hbw/store_empty_bucket", "hbw_2"), ("/ov/burn", "ov_2")]),
        ("single", "/wt/pick_up_and_transport", "wt_2"),
        ("single", "/mm/deburr", "mm_2"),
        ("single", "/sm/transport", "sm_2"),
        ("single", "/dm/drill", "dm_2"),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hw/human_review", "hw_1"),
        ("parallel", [("/vgr/pick_up_and_transport", "vgr_1"), ("/hbw/get_empty_bucket", "hbw_1")]),
        ("single", "/vgr/pick_up_and_transport", "vgr_1"),
        ("single", "/hbw/store", "hbw_1"),
    ],
}


def sample_service_time(activity, rng):
    mu, sigma = SERVICE_DIST[activity]
    return rng.lognormal(mu, sigma)


def should_fail(activity, rng):
    if not FAILURES_ENABLED:
        return False
    prob = FAILURE_PROB.get(activity, 0.0)
    return rng.random() < prob


def execute_activity(env, case_id, variant, activity, resource, resources, event_log, case_arrival_time, rng, result_holder):
    """SimPy process that executes a single activity."""
    res = resources[resource]
    queue_enter = env.now
    with res.request() as req:
        yield req
        service_start = env.now
        service_time = sample_service_time(activity, rng)
        service_end = service_start + service_time
        failed = should_fail(activity, rng)
        state = "failure" if failed else "success"
        event_log.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource,
            "case_arrival": case_arrival_time,
            "queue_enter": queue_enter,
            "time:timestamp": service_start,
            "operation_end_time": service_end,
            "lifecycle:state": state,
        })
        yield env.timeout(service_time)
    result_holder.append(failed)


def run_case(env, case_id, variant, resources, event_log, case_arrival_time, rng):
    """SimPy process that runs a case through its routing."""
    routing = ROUTING[variant]
    for step in routing:
        if step[0] == "single":
            _, activity, resource = step
            result = []
            yield env.process(execute_activity(env, case_id, variant, activity, resource, resources, event_log, case_arrival_time, rng, result))
            if result and result[0]:
                break
        elif step[0] == "parallel":
            activities_resources = step[1]
            results = [[] for _ in activities_resources]
            procs = []
            for i, (activity, resource) in enumerate(activities_resources):
                procs.append(env.process(execute_activity(env, case_id, variant, activity, resource, resources, event_log, case_arrival_time, rng, results[i])))
            for proc in procs:
                yield proc
            if any(r and r[0] for r in results):
                break


def run_single_replication(seed):
    global RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED
    
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=cap) for name, cap in RESOURCE_CAPACITIES.items()}
    event_log = []
    
    # All cases arrive in a burst at t=0 with small jitter
    n_cases = int(np.round(37 / ARRIVAL_RATE_SCALE))
    if n_cases < 1:
        n_cases = 1
    
    variants = rng.choice(VARIANTS, size=n_cases, p=VARIANT_PROBS)
    case_arrival_times = rng.exponential(0.5, size=n_cases)
    
    for i, (variant, arrival_time) in enumerate(zip(variants, case_arrival_times)):
        case_id = f"case_{i}"
        env.process(run_case(env, case_id, variant, resources, event_log, arrival_time, rng))
    
    env.run(until=SIMULATION_TIME)
    return pd.DataFrame(event_log)


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Total cases: {df['case_id'].nunique()}")
    print(f"Time span: {df['time:timestamp'].min():.1f} to {df['operation_end_time'].max():.1f}")
    print(f"\nActivity counts:")
    print(df['activity'].value_counts().sort_index())
    print(f"\nVariant mix:")
    case_variants = df.groupby('case_id')['variant'].first()
    print(case_variants.value_counts().sort_index())
    print(f"\nFailures: {(df['lifecycle:state'] == 'failure').sum()}")
