"""
Discrete-event simulation of a manufacturing system with 9 process variants,
two production tracks, and probabilistic failures.

Derived from event log analysis of data/event_log.csv.
"""

import random
import numpy as np
import pandas as pd
import simpy

# Module-level knobs (read at call time inside run_single_replication)
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "ov_1": 1, "ov_2": 1,
    "wt_1": 1, "wt_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "hw_1": 1,
    "dm_2": 1,
    "pm_1": 1,
}

SIMULATION_TIME: float = 5462.0
ARRIVAL_RATE_SCALE: float = 1.0
FAILURES_ENABLED: bool = True

# Variant definitions: (name, probability, route)
# Route is a list of (activity_key, resource_selector) tuples
VARIANTS = [
    ("WF_101", 0.108, [
        ("hbw_unload", "hbw_2"),
        ("vgr_pick", "track"),
        ("hbw_store_empty", "hbw_2"),
        ("vgr_pick", "track"),
        ("ov_burn", "track"),
        ("ov_temper", "track"),
        ("wt_pick", "track"),
        ("mm_mill", "track"),
        ("mm_deburr", "track"),
        ("sm_sort", "track"),
        ("vgr_pick", "track"),
        ("hw_review", "hw_1"),
        ("vgr_pick", "track"),
        ("hbw_get_bucket", "hbw_1"),
        ("vgr_pick", "track"),
        ("hbw_store", "hbw_1"),
    ]),
    ("WF_102", 0.135, [
        ("hbw_unload", "hbw_2"),
        ("vgr_pick", "track"),
        ("hbw_store_empty", "hbw_2"),
        ("ov_burn", "track"),
        ("wt_pick", "track"),
        ("mm_drill", "mm_2"),
        ("sm_transport", "track"),
        ("dm_lower", "dm_2"),
        ("vgr_pick", "track"),
        ("hw_review", "hw_1"),
        ("vgr_pick", "track"),
        ("hbw_get_bucket", "hbw_1"),
        ("vgr_pick", "track"),
        ("hbw_store", "hbw_1"),
    ]),
    ("WF_103", 0.135, [
        ("hbw_unload", "hbw_2"),
        ("vgr_pick", "track"),
        ("hbw_store_empty", "hbw_2"),
        ("vgr_pick", "track"),
        ("ov_burn", "track"),
        ("ov_temper", "track"),
        ("wt_pick", "track"),
        ("mm_mill", "track"),
        ("mm_deburr", "track"),
        ("sm_transport", "track"),
        ("pm_punch_recesses", "pm_1"),
        ("vgr_pick", "track"),
        ("hw_review", "hw_1"),
        ("vgr_pick", "track"),
        ("hbw_get_bucket", "hbw_1"),
        ("vgr_pick", "track"),
        ("hbw_store", "hbw_1"),
    ]),
    ("WF_104", 0.081, [
        ("hbw_unload", "hbw_2"),
        ("vgr_pick", "track"),
        ("hbw_store_empty", "hbw_2"),
        ("ov_burn", "track"),
        ("wt_pick", "track"),
        ("mm_mill", "track"),
        ("sm_sort", "track"),
        ("vgr_pick", "track"),
        ("wt_pick", "track"),
        ("mm_deburr", "track"),
        ("sm_transport", "track"),
        ("pm_punch_gill", "pm_1"),
        ("vgr_pick", "track"),
        ("hw_review", "hw_1"),
        ("vgr_pick", "track"),
        ("hbw_get_bucket", "hbw_1"),
        ("vgr_pick", "track"),
        ("hbw_store", "hbw_1"),
    ]),
    ("WF_105", 0.108, [
        ("hbw_unload", "hbw_2"),
        ("vgr_pick", "track"),
        ("hbw_store_empty", "hbw_2"),
        ("vgr_pick", "track"),
        ("ov_burn", "track"),
        ("wt_pick", "track"),
        ("mm_deburr", "track"),
        ("sm_sort", "track"),
        ("vgr_pick", "track"),
        ("hw_review", "hw_1"),
        ("vgr_pick", "track"),
        ("hbw_get_bucket", "hbw_1"),
        ("vgr_pick", "track"),
        ("hbw_store", "hbw_1"),
    ]),
    ("WF_1106", 0.162, [
        ("hbw_unload", "hbw_2"),
        ("vgr_pick", "track"),
        ("hbw_store_empty", "hbw_2"),
        ("ov_burn", "track"),
        ("wt_pick", "track"),
        ("mm_transport", "track"),
        ("sm_transport", "track"),
        ("dm_drill", "dm_2"),
        ("vgr_pick", "track"),
        ("hw_review", "hw_1"),
        ("vgr_pick", "track"),
        ("hbw_get_bucket", "hbw_1"),
        ("vgr_pick", "track"),
        ("hbw_store", "hbw_1"),
    ]),
    ("WF_1107", 0.108, [
        ("hbw_unload", "hbw_2"),
        ("vgr_pick", "track"),
        ("hbw_store_empty", "hbw_2"),
        ("vgr_pick", "track"),
        ("ov_burn", "track"),
        ("wt_pick", "track"),
        ("sm_transport", "track"),
        ("pm_punch_gill", "pm_1"),
        ("vgr_pick", "track"),
        ("hw_review", "hw_1"),
        ("vgr_pick", "track"),
        ("hbw_get_bucket", "hbw_1"),
        ("vgr_pick", "track"),
        ("hbw_store", "hbw_1"),
    ]),
    ("WF_108", 0.081, [
        ("hbw_unload", "hbw_2"),
        ("vgr_pick", "track"),
        ("hbw_store_empty", "hbw_2"),
        ("ov_burn", "track"),
        ("wt_pick", "track"),
        ("mm_drill", "mm_2"),
        ("mm_deburr", "track"),
        ("sm_sort", "track"),
        ("vgr_pick", "track"),
        ("hw_review", "hw_1"),
        ("vgr_pick", "track"),
        ("hbw_get_bucket", "hbw_1"),
        ("vgr_pick", "track"),
        ("hbw_store", "hbw_1"),
    ]),
    ("WF_109", 0.081, [
        ("hbw_unload", "hbw_2"),
        ("vgr_pick", "track"),
        ("hbw_store_empty", "hbw_2"),
        ("vgr_pick", "track"),
        ("ov_burn", "track"),
        ("ov_temper", "track"),
        ("wt_pick", "track"),
        ("mm_mill", "track"),
        ("mm_deburr", "track"),
        ("sm_transport", "track"),
        ("pm_punch_ribbing", "pm_1"),
        ("vgr_pick", "track"),
        ("hw_review", "hw_1"),
        ("vgr_pick", "track"),
        ("hbw_get_bucket", "hbw_1"),
        ("vgr_pick", "track"),
        ("hbw_store", "hbw_1"),
    ]),
]

# Normalize probabilities
variant_names = [v[0] for v in VARIANTS]
variant_probs = np.array([v[1] for v in VARIANTS])
variant_probs = variant_probs / variant_probs.sum()
variant_routes = [v[2] for v in VARIANTS]

# Service time parameters (mean, std) per activity
SERVICE_PARAMS = {
    "hbw_unload": (36.2, 10.1),
    "vgr_pick": (36.4, 12.0),
    "hbw_store_empty": (37.0, 3.7),
    "ov_burn": (30.5, 6.1),
    "ov_temper": (51.7, 5.0),
    "wt_pick": (27.7, 1.7),
    "mm_mill": (8.7, 4.5),
    "mm_deburr": (17.1, 12.0),
    "mm_drill": (13.7, 9.1),
    "mm_transport": (12.3, 0.1),
    "sm_sort": (11.8, 3.3),
    "sm_transport": (18.9, 9.8),
    "hw_review": (41.3, 53.1),
    "dm_lower": (13.8, 1.0),
    "dm_drill": (27.1, 10.9),
    "dm_cylindrical_drill": (43.0, 5.0),
    "pm_punch_gill": (26.6, 1.8),
    "pm_punch_recesses": (23.8, 0.2),
    "pm_punch_ribbing": (23.6, 0.3),
    "hbw_get_bucket": (38.4, 4.2),
    "hbw_store": (37.2, 3.4),
}

# Failure probability per activity
FAILURE_PROBS = {
    "hbw_unload": 0.0,
    "vgr_pick": 0.0,
    "hbw_store_empty": 0.0,
    "ov_burn": 0.0,
    "ov_temper": 0.0,
    "wt_pick": 0.0,
    "mm_mill": 0.0,
    "mm_deburr": 0.0,
    "mm_drill": 0.0,
    "mm_transport": 0.0,
    "sm_sort": 0.0,
    "sm_transport": 0.0,
    "hw_review": 0.176,
    "dm_lower": 0.0,
    "dm_drill": 0.0,
    "dm_cylindrical_drill": 0.0,
    "pm_punch_gill": 0.0,
    "pm_punch_recesses": 0.0,
    "pm_punch_ribbing": 0.0,
    "hbw_get_bucket": 0.0,
    "hbw_store": 0.0,
}

# Activity name mapping for output
ACTIVITY_NAMES = {
    "hbw_unload": "/hbw/unload",
    "vgr_pick": "/vgr/pick_up_and_transport",
    "hbw_store_empty": "/hbw/store_empty_bucket",
    "ov_burn": "/ov/burn",
    "ov_temper": "/ov/temper",
    "wt_pick": "/wt/pick_up_and_transport",
    "mm_mill": "/mm/mill",
    "mm_deburr": "/mm/deburr",
    "mm_drill": "/mm/drill",
    "mm_transport": "/mm/transport_from_to",
    "sm_sort": "/sm/sort",
    "sm_transport": "/sm/transport",
    "hw_review": "/hw/human_review",
    "dm_lower": "/dm/lower",
    "dm_drill": "/dm/drill",
    "dm_cylindrical_drill": "/dm/cylindrical_drill",
    "pm_punch_gill": "/pm/punch_gill",
    "pm_punch_recesses": "/pm/punch_recesses",
    "pm_punch_ribbing": "/pm/punch_ribbing",
    "hbw_get_bucket": "/hbw/get_empty_bucket",
    "hbw_store": "/hbw/store",
}

# Track resource mapping
TRACK_RESOURCES = {
    "vgr_pick": "vgr",
    "ov_burn": "ov",
    "ov_temper": "ov",
    "wt_pick": "wt",
    "mm_mill": "mm",
    "mm_deburr": "mm",
    "mm_drill": "mm",
    "mm_transport": "mm",
    "sm_sort": "sm",
    "sm_transport": "sm",
}


def _sample_service_time(activity, rng):
    mean, std = SERVICE_PARAMS[activity]
    t = rng.normal(mean, max(std, 0.1))
    return max(t, 0.1)


def _resolve_resource(activity, resource_selector, track):
    if resource_selector == "track":
        prefix = TRACK_RESOURCES.get(activity, "vgr")
        return f"{prefix}_{track}"
    return resource_selector


def _generate_inter_arrival(rng):
    mean_ia = 5462.0 / 37.0
    return rng.exponential(mean_ia)


def run_single_replication(seed: int) -> pd.DataFrame:
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)

    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    capacities = dict(RESOURCE_CAPACITIES)

    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=cap) for name, cap in capacities.items()}

    events = []

    def _execute_activity(case_id, variant, activity, resource_name, case_arrival_time):
        fail_prob = FAILURE_PROBS.get(activity, 0.0)
        if activity == "hw_review":
            print(f"DEBUG: hw_review fail_prob={fail_prob}, rng.random()={rng.random():.4f}, failures_enabled={failures_enabled}")
        will_fail = failures_enabled and rng.random() < fail_prob
        service_time = _sample_service_time(activity, rng)
        queue_enter = env.now

        with resources[resource_name].request() as req:
            yield req
            service_start = env.now
            yield env.timeout(service_time)
            service_end = env.now

        events.append({
            "case_id": case_id,
            "variant": variant,
            "activity": ACTIVITY_NAMES[activity],
            "resource": resource_name,
            "case_arrival": case_arrival_time,
            "queue_enter": queue_enter,
            "time:timestamp": service_start,
            "operation_end_time": service_end,
            "lifecycle:state": "failure" if will_fail else "success",
        })
        return will_fail

    def _run_case(case_id, variant, route, track, case_arrival_time):
        for activity, resource_selector in route:
            resource_name = _resolve_resource(activity, resource_selector, track)
            failed = yield _execute_activity(case_id, variant, activity, resource_name, case_arrival_time)
            if failed:
                yield _execute_activity(case_id, variant, activity, resource_name, case_arrival_time)

    case_counter = 0
    current_time = 0.0

    while current_time < sim_time:
        ia = _generate_inter_arrival(rng) / arrival_scale
        current_time += ia
        if current_time >= sim_time:
            break

        variant_idx = rng.choice(len(VARIANTS), p=variant_probs)
        variant = variant_names[variant_idx]
        route = variant_routes[variant_idx]
        track = rng.choice([1, 2], p=[14/31, 17/31])
        case_id = f"case_{case_counter}"
        case_counter += 1
        env.process(_run_case(case_id, variant, route, track, current_time))

    env.run(until=sim_time)

    df = pd.DataFrame(events)
    columns = [
        "case_id", "variant", "activity", "resource",
        "case_arrival", "queue_enter", "time:timestamp",
        "operation_end_time", "lifecycle:state"
    ]
    df = df[columns]
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variant mix:\n{df.groupby('variant')['case_id'].nunique()}")
    print(f"Activity mix:\n{df['activity'].value_counts()}")
