"""
Discrete-Event Simulation of the manufacturing system.

Resources:
  - hbw_1, hbw_2: bucket handlers (hbw_2 = initial loading, hbw_1 = final storage)
  - vgr_1, vgr_2: vertical gantry robots (vgr_2 = initial transport, vgr_1 = final transport)
  - ov_1, ov_2: ovens
  - wt_1, wt_2: workpiece transporters
  - mm_1, mm_2: milling machines
  - sm_1, sm_2: sorting machines
  - pm_1: punching machine (shop-floor-1 only)
  - hw_1: human review station (shop-floor-1 only)
  - dm_2: drilling machine (shop-floor-2 only)

Variants and their routes (explicit full sequences):
  - WF_101: track 1, 16 events
  - WF_102: track 2, 14 events
  - WF_103: track 1, 17 events
  - WF_104: track 2 with rework loop, 14+9=23 events
  - WF_105: track 1, 14 events
  - WF_108: track 2, 15 events
  - WF_109: track 1, 17 events
  - WF_1106: track 2, 14 events
  - WF_1107: track 1, 14 events
"""

import simpy
import numpy as np
import pandas as pd
import random

# Resource capacities
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "ov_1": 1, "ov_2": 1,
    "wt_1": 1, "wt_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "pm_1": 1,
    "hw_1": 1,
    "dm_2": 1,
}

# Simulation horizon (seconds)
SIMULATION_TIME = 5500.0

# Arrival rate scale
ARRIVAL_RATE_SCALE = 1.0

# Failures enabled
FAILURES_ENABLED = True

# Service time parameters: (mean, std)
SERVICE_TIMES = {
    "hbwunload": (36.18, 10.12),
    "vgrpick_up_and_transport": (36.37, 12.03),
    "hbwstore_empty_bucket": (37.01, 3.70),
    "ovburn": (30.45, 6.05),
    "ovtemper": (51.72, 0.52),
    "wtpick_up_and_transport": (27.71, 1.69),
    "mmmill": (8.71, 4.45),
    "mmdeburr": (17.05, 12.00),
    "mmdrill": (13.71, 9.06),
    "mmtransport_from_to": (12.35, 0.13),
    "smsort": (11.78, 3.35),
    "smtransport": (18.92, 9.82),
    "pmpunch_gill": (26.56, 1.81),
    "pmpunch_recesses": (23.75, 0.11),
    "pmpunch_ribbing": (23.57, 0.32),
    "dmlower": (13.84, 0.01),
    "dmdrill": (27.13, 10.93),
    "dmcylindrical_drill": (42.95, 5.48),
    "hwhuman_review": (41.30, 53.08),
    "hbwget_empty_bucket": (38.38, 4.23),
    "hbwstore": (37.20, 3.44),
}

# Variant probabilities (from observed data: 37 cases total)
VARIANT_PROBS = {
    "WF_101": 4/37,
    "WF_102": 5/37,
    "WF_103": 5/37,
    "WF_104": 3/37,
    "WF_105": 4/37,
    "WF_108": 3/37,
    "WF_109": 3/37,
    "WF_1106": 6/37,
    "WF_1107": 4/37,
}

# Arrival rate (cases per second)
ARRIVAL_RATE = 37.0 / 5500.0

# Rework probability for WF_104 (after hwhuman_review)
REWORK_PROB = 0.5

# Full route definitions: list of (activity, resource) tuples
ROUTES = {
    "WF_101": [
        ("hbwunload", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("hbwstore_empty_bucket", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("ovburn", "ov_1"),
        ("ovtemper", "ov_1"),
        ("wtpick_up_and_transport", "wt_1"),
        ("mmmill", "mm_1"),
        ("mmdeburr", "mm_1"),
        ("smsort", "sm_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hwhuman_review", "hw_1"),
        ("hbwget_empty_bucket", "hbw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwstore", "hbw_1"),
    ],
    "WF_102": [
        ("hbwunload", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("hbwstore_empty_bucket", "hbw_2"),
        ("ovburn", "ov_2"),
        ("wtpick_up_and_transport", "wt_2"),
        ("mmdrill", "mm_2"),
        ("smtransport", "sm_2"),
        ("dmlower", "dm_2"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hwhuman_review", "hw_1"),
        ("hbwget_empty_bucket", "hbw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwstore", "hbw_1"),
    ],
    "WF_103": [
        ("hbwunload", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("hbwstore_empty_bucket", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("ovburn", "ov_1"),
        ("ovtemper", "ov_1"),
        ("wtpick_up_and_transport", "wt_1"),
        ("mmmill", "mm_1"),
        ("mmdeburr", "mm_1"),
        ("smtransport", "sm_1"),
        ("pmpunch_recesses", "pm_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hwhuman_review", "hw_1"),
        ("hbwget_empty_bucket", "hbw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwstore", "hbw_1"),
    ],
    "WF_104": [
        ("hbwunload", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("hbwstore_empty_bucket", "hbw_2"),
        ("ovburn", "ov_2"),
        ("wtpick_up_and_transport", "wt_2"),
        ("smsort", "sm_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("wtpick_up_and_transport", "wt_1"),
        ("mmdeburr", "mm_1"),
        ("smtransport", "sm_1"),
        ("pmpunch_gill", "pm_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hwhuman_review", "hw_1"),
    ],
    "WF_105": [
        ("hbwunload", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("hbwstore_empty_bucket", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("ovburn", "ov_1"),
        ("wtpick_up_and_transport", "wt_1"),
        ("mmdeburr", "mm_1"),
        ("smsort", "sm_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hwhuman_review", "hw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwget_empty_bucket", "hbw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwstore", "hbw_1"),
    ],
    "WF_108": [
        ("hbwunload", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("hbwstore_empty_bucket", "hbw_2"),
        ("ovburn", "ov_2"),
        ("wtpick_up_and_transport", "wt_2"),
        ("mmdrill", "mm_2"),
        ("mmdeburr", "mm_2"),
        ("smsort", "sm_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hwhuman_review", "hw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwget_empty_bucket", "hbw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwstore", "hbw_1"),
    ],
    "WF_109": [
        ("hbwunload", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("hbwstore_empty_bucket", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("ovburn", "ov_1"),
        ("ovtemper", "ov_1"),
        ("wtpick_up_and_transport", "wt_1"),
        ("mmmill", "mm_1"),
        ("mmdeburr", "mm_1"),
        ("smtransport", "sm_1"),
        ("pmpunch_ribbing", "pm_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hwhuman_review", "hw_1"),
        ("hbwget_empty_bucket", "hbw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwstore", "hbw_1"),
    ],
    "WF_1106": [
        ("hbwunload", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("hbwstore_empty_bucket", "hbw_2"),
        ("ovburn", "ov_2"),
        ("wtpick_up_and_transport", "wt_2"),
        ("mmtransport_from_to", "mm_2"),
        ("smtransport", "sm_2"),
        ("dmdrill", "dm_2"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hwhuman_review", "hw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwget_empty_bucket", "hbw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwstore", "hbw_1"),
    ],
    "WF_1107": [
        ("hbwunload", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("hbwstore_empty_bucket", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("ovburn", "ov_1"),
        ("mmtransport_from_to", "mm_1"),
        ("smtransport", "sm_1"),
        ("pmpunch_gill", "pm_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hwhuman_review", "hw_1"),
        ("hbwget_empty_bucket", "hbw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwstore", "hbw_1"),
    ],
}

# Rework route for WF_104 (after failed review)
REWORK_ROUTE = [
    ("vgrpick_up_and_transport", "vgr_2"),
    ("hbwstore_empty_bucket", "hbw_2"),
    ("ovburn", "ov_2"),
    ("wtpick_up_and_transport", "wt_2"),
    ("mmmill", "mm_2"),
    ("smsort", "sm_2"),
    ("vgrpick_up_and_transport", "vgr_2"),
    ("vgrpick_up_and_transport", "vgr_1"),
    ("vgrpick_up_and_transport", "vgr_1"),
]


def sample_service_time(activity, rng):
    """Sample a service time for the given activity."""
    mean, std = SERVICE_TIMES[activity]
    if std < 0.5:
        return mean
    t = rng.normal(mean, std)
    return max(0.1, t)


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=cap) 
                 for name, cap in RESOURCE_CAPACITIES.items()}
    
    events = []
    case_counter = [0]
    
    def arrival_process():
        while True:
            iat = rng.exponential(1.0 / (ARRIVAL_RATE * ARRIVAL_RATE_SCALE))
            yield env.timeout(iat)
            
            variants = list(VARIANT_PROBS.keys())
            probs = list(VARIANT_PROBS.values())
            variant = rng.choice(variants, p=probs)
            
            case_counter[0] += 1
            case_id = f"case_{case_counter[0]}"
            env.process(case_process(case_id, variant))
    
    def case_process(case_id, variant):
        case_arrival = env.now
        route = ROUTES[variant]
        is_wf104 = (variant == "WF_104")
        
        for i, (activity, resource_name) in enumerate(route):
            resource = resources[resource_name]
            queue_enter = env.now
            req = resource.request()
            yield req
            service_start = env.now
            service_time = sample_service_time(activity, rng)
            yield env.timeout(service_time)
            service_end = env.now
            resource.release(req)
            
            events.append({
                "case_id": case_id,
                "variant": variant,
                "activity": activity,
                "resource": resource_name,
                "case_arrival": case_arrival,
                "queue_enter": queue_enter,
                "time:timestamp": service_start,
                "operation_end_time": service_end,
                "lifecycle:state": "success",
            })
            
            # Check for rework (WF_104 only, after hwhuman_review)
            if is_wf104 and activity == "hwhuman_review" and FAILURES_ENABLED:
                if rng.random() < REWORK_PROB:
                    for r_activity, r_resource_name in REWORK_ROUTE:
                        r_resource = resources[r_resource_name]
                        r_queue_enter = env.now
                        r_req = r_resource.request()
                        yield r_req
                        r_service_start = env.now
                        r_service_time = sample_service_time(r_activity, rng)
                        yield env.timeout(r_service_time)
                        r_service_end = env.now
                        r_resource.release(r_req)
                        events.append({
                            "case_id": case_id,
                            "variant": variant,
                            "activity": r_activity,
                            "resource": r_resource_name,
                            "case_arrival": case_arrival,
                            "queue_enter": r_queue_enter,
                            "time:timestamp": r_service_start,
                            "operation_end_time": r_service_end,
                            "lifecycle:state": "success",
                        })
    
    env.process(arrival_process())
    env.run(until=SIMULATION_TIME)
    
    df = pd.DataFrame(events)
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Events per case: {len(df) / df['case_id'].nunique():.2f}")
    print("\nPer-variant events/case:")
    for v in sorted(df["variant"].unique()):
        g = df[df["variant"] == v]
        print(f"  {v:10s} cases={g['case_id'].nunique():2d} events={len(g):3d} ev/case={len(g)/g['case_id'].nunique():.2f}")
