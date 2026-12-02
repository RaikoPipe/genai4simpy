"""
Discrete-event simulation of the manufacturing system from the event log.

System: 13 resources processing 9 product variants through multi-step workflows.
Key features:
- Bursty arrivals (~38 cases per 6000s observation window)
- 9 variants with different routing (optional steps: burn, temper, get_empty_bucket, store, human_review)
- 13 resources (mostly capacity 1), shared across activities
- Service times follow lognormal distributions fitted to observed data
- Failures (~2% overall) concentrated in hbw/unload, hbw/store_empty_bucket, vgr/pick_up_and_transport, wt/pick_up_and_transport
- Failed attempts are retried
"""

import random
import numpy as np
import pandas as pd
import simpy

# ── Module-level knobs (read at call time inside run_single_replication) ──
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "ov_1": 1,  "ov_2": 1,
    "wt_1": 1,  "wt_2": 1,
    "mm_1": 1,  "mm_2": 1,
    "sm_1": 1,  "sm_2": 1,
    "dm_2": 1,
    "pm_1": 1,
    "hw_1": 1,
}

SIMULATION_TIME = 6000.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ── Variant routing definitions ──
# Each variant maps to a list of (activity, resource_pool, failure_prob) tuples
# resource_pool is a list of resource names that can perform this activity

VARIANTS = {
    "WF_101": [
        ("/hbw/unload", ["hbw_2"], 0.053),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hbw/store_empty_bucket", ["hbw_2"], 0.054),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/ov/burn", ["ov_1", "ov_2"], 0.0),
        ("/ov/temper", ["ov_1"], 0.0),
        ("/wt/pick_up_and_transport", ["wt_1", "wt_2"], 0.098),
        ("/mm/mill", ["mm_1", "mm_2"], 0.0),
        ("/mm/deburr", ["mm_1", "mm_2"], 0.0),
        ("/sm/sort", ["sm_1", "sm_2"], 0.0),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hw/human_review", ["hw_1"], 0.0),
    ],
    "WF_102": [
        ("/hbw/unload", ["hbw_2"], 0.053),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hbw/store_empty_bucket", ["hbw_2"], 0.054),
        ("/wt/pick_up_and_transport", ["wt_1", "wt_2"], 0.098),
        ("/mm/drill", ["mm_2"], 0.0),
        ("/sm/transport", ["sm_1", "sm_2"], 0.0),
        ("/dm/lower", ["dm_2"], 0.0),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hw/human_review", ["hw_1"], 0.0),
    ],
    "WF_103": [
        ("/hbw/unload", ["hbw_2"], 0.053),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hbw/store_empty_bucket", ["hbw_2"], 0.054),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/ov/burn", ["ov_1", "ov_2"], 0.0),
        ("/ov/temper", ["ov_1"], 0.0),
        ("/wt/pick_up_and_transport", ["wt_1", "wt_2"], 0.098),
        ("/mm/mill", ["mm_1", "mm_2"], 0.0),
        ("/mm/deburr", ["mm_1", "mm_2"], 0.0),
        ("/sm/transport", ["sm_1", "sm_2"], 0.0),
        ("/pm/punch_recesses", ["pm_1"], 0.0),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hw/human_review", ["hw_1"], 0.0),
    ],
    "WF_104": [
        ("/hbw/unload", ["hbw_2"], 0.053),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hbw/store_empty_bucket", ["hbw_2"], 0.054),
        ("/wt/pick_up_and_transport", ["wt_1", "wt_2"], 0.098),
        ("/mm/mill", ["mm_1", "mm_2"], 0.0),
        ("/sm/sort", ["sm_1", "sm_2"], 0.0),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/wt/pick_up_and_transport", ["wt_1", "wt_2"], 0.098),
        ("/mm/deburr", ["mm_1", "mm_2"], 0.0),
        ("/sm/transport", ["sm_1", "sm_2"], 0.0),
        ("/pm/punch_gill", ["pm_1"], 0.0),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hw/human_review", ["hw_1"], 0.0),
    ],
    "WF_105": [
        ("/hbw/unload", ["hbw_2"], 0.053),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hbw/store_empty_bucket", ["hbw_2"], 0.054),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/ov/burn", ["ov_1", "ov_2"], 0.0),
        ("/wt/pick_up_and_transport", ["wt_1", "wt_2"], 0.098),
        ("/mm/deburr", ["mm_1", "mm_2"], 0.0),
        ("/sm/sort", ["sm_1", "sm_2"], 0.0),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hw/human_review", ["hw_1"], 0.0),
    ],
    "WF_108": [
        ("/hbw/unload", ["hbw_2"], 0.053),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hbw/store_empty_bucket", ["hbw_2"], 0.054),
        ("/wt/pick_up_and_transport", ["wt_1", "wt_2"], 0.098),
        ("/mm/drill", ["mm_2"], 0.0),
        ("/mm/deburr", ["mm_1", "mm_2"], 0.0),
        ("/sm/sort", ["sm_1", "sm_2"], 0.0),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hw/human_review", ["hw_1"], 0.0),
    ],
    "WF_109": [
        ("/hbw/unload", ["hbw_2"], 0.053),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hbw/store_empty_bucket", ["hbw_2"], 0.054),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/ov/burn", ["ov_1", "ov_2"], 0.0),
        ("/ov/temper", ["ov_1"], 0.0),
        ("/wt/pick_up_and_transport", ["wt_1", "wt_2"], 0.098),
        ("/mm/mill", ["mm_1", "mm_2"], 0.0),
        ("/mm/deburr", ["mm_1", "mm_2"], 0.0),
        ("/sm/transport", ["sm_1", "sm_2"], 0.0),
        ("/pm/punch_ribbing", ["pm_1"], 0.0),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hw/human_review", ["hw_1"], 0.0),
    ],
    "WF_1106": [
        ("/hbw/unload", ["hbw_2"], 0.053),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hbw/store_empty_bucket", ["hbw_2"], 0.054),
        ("/wt/pick_up_and_transport", ["wt_1", "wt_2"], 0.098),
        ("/mm/mill", ["mm_1", "mm_2"], 0.0),
        ("/sm/transport", ["sm_1", "sm_2"], 0.0),
        ("/dm/cylindrical_drill", ["dm_2"], 0.0),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hw/human_review", ["hw_1"], 0.0),
    ],
    "WF_1107": [
        ("/hbw/unload", ["hbw_2"], 0.053),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hbw/store_empty_bucket", ["hbw_2"], 0.054),
        ("/wt/pick_up_and_transport", ["wt_1", "wt_2"], 0.098),
        ("/mm/mill", ["mm_1", "mm_2"], 0.0),
        ("/sm/transport", ["sm_1", "sm_2"], 0.0),
        ("/pm/punch_ribbing", ["pm_1"], 0.0),
        ("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008),
        ("/hw/human_review", ["hw_1"], 0.0),
    ],
}

# Variant mix (from observed data)
VARIANT_MIX = {
    "WF_101": 6/38,
    "WF_102": 5/38,
    "WF_103": 5/38,
    "WF_104": 5/38,
    "WF_105": 4/38,
    "WF_108": 3/38,
    "WF_109": 4/38,
    "WF_1106": 4/38,
    "WF_1107": 2/38,
}

# Service time parameters (mean, std) per activity
SERVICE_TIMES = {
    "/hbw/unload": (39.0, 10.9),
    "/vgr/pick_up_and_transport": (40.8, 11.8),
    "/hbw/store_empty_bucket": (40.0, 9.4),
    "/ov/burn": (35.5, 33.8),
    "/ov/temper": (53.8, 1.3),
    "/wt/pick_up_and_transport": (33.7, 8.2),
    "/mm/mill": (8.8, 4.1),
    "/mm/deburr": (15.7, 0.9),
    "/mm/drill": (12.2, 5.6),
    "/mm/transport_from_to": (16.6, 6.2),
    "/sm/sort": (15.6, 9.3),
    "/sm/transport": (21.1, 7.1),
    "/dm/lower": (16.1, 2.1),
    "/dm/cylindrical_drill": (32.0, 3.0),
    "/pm/punch_gill": (29.6, 1.9),
    "/pm/punch_recesses": (24.7, 0.7),
    "/pm/punch_ribbing": (25.8, 3.8),
    "/hw/human_review": (17.9, 28.2),
    "/hbw/get_empty_bucket": (40.4, 5.2),
    "/hbw/store": (39.0, 2.8),
}

# Optional steps per variant (probability of inclusion)
OPTIONAL_STEPS = {
    "WF_101": {
        "/hbw/get_empty_bucket": 0.5,
        "/hbw/store": 0.5,
    },
    "WF_102": {
        "/ov/burn": 0.6,
        "/hw/human_review": 0.6,
        "/hbw/get_empty_bucket": 0.4,
        "/hbw/store": 0.4,
    },
    "WF_103": {
        "/ov/temper": 0.8,
        "/hw/human_review": 0.8,
    },
    "WF_104": {
        "/ov/burn": 0.6,
        "/hw/human_review": 0.6,
        "/hbw/get_empty_bucket": 0.4,
        "/hbw/store": 0.4,
    },
    "WF_105": {
        "/hw/human_review": 0.5,
        "/hbw/get_empty_bucket": 0.5,
        "/hbw/store": 0.5,
    },
    "WF_108": {
        "/ov/burn": 0.33,
        "/hw/human_review": 0.67,
        "/hbw/get_empty_bucket": 0.33,
        "/hbw/store": 0.33,
    },
    "WF_109": {},
    "WF_1106": {
        "/mm/mill": 0.5,
        "/hw/human_review": 0.75,
        "/hbw/get_empty_bucket": 0.5,
        "/hbw/store": 0.5,
    },
    "WF_1107": {
        "/mm/mill": 0.5,
        "/hw/human_review": 1.0,
        "/hbw/get_empty_bucket": 1.0,
        "/hbw/store": 1.0,
    },
}


def sample_service_time(activity, rng):
    """Sample service time from observed distribution."""
    mean, std = SERVICE_TIMES.get(activity, (30.0, 10.0))
    mu = np.log(mean**2 / np.sqrt(std**2 + mean**2))
    sigma = np.sqrt(np.log(1 + std**2 / mean**2))
    st = rng.lognormal(mu, sigma)
    return max(0.1, st)


def get_resource(activity, resource_pool, rng):
    """Select a resource from the pool based on observed proportions."""
    if len(resource_pool) == 1:
        return resource_pool[0]
    weights = [1.0] * len(resource_pool)
    if activity == "/vgr/pick_up_and_transport":
        weights = [2.0, 1.0]
    elif activity == "/ov/burn":
        weights = [2.0, 1.0]
    elif activity == "/mm/mill":
        weights = [2.0, 1.0]
    elif activity == "/mm/deburr":
        weights = [2.0, 1.0]
    elif activity == "/sm/sort":
        weights = [2.0, 1.0]
    elif activity == "/sm/transport":
        weights = [2.0, 1.0]
    elif activity == "/wt/pick_up_and_transport":
        weights = [2.0, 1.0]
    return rng.choice(resource_pool, p=np.array(weights) / sum(weights))


def generate_routing(variant, rng):
    """Generate a routing for a given variant with optional steps."""
    base_route = VARIANTS[variant]
    optional = OPTIONAL_STEPS.get(variant, {})
    
    include_optional = {}
    for step, prob in optional.items():
        include_optional[step] = rng.random() < prob
    
    route = []
    for activity, resource_pool, fail_prob in base_route:
        if activity in include_optional and not include_optional[activity]:
            continue
        route.append((activity, resource_pool, fail_prob))
    
    # Add optional get_empty_bucket and store at the end
    if include_optional.get("/hbw/get_empty_bucket", False):
        route.append(("/hbw/get_empty_bucket", ["hbw_1"], 0.0))
        route.append(("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008))
    if include_optional.get("/hbw/store", False):
        route.append(("/vgr/pick_up_and_transport", ["vgr_1", "vgr_2"], 0.008))
        route.append(("/hbw/store", ["hbw_1"], 0.0))
    
    # For WF_1106/WF_1107, replace mill with transport_from_to if not including mill
    if variant in ["WF_1106", "WF_1107"] and not include_optional.get("/mm/mill", True):
        new_route = []
        for activity, resource_pool, fail_prob in route:
            if activity == "/mm/mill":
                new_route.append(("/mm/transport_from_to", ["mm_1", "mm_2"], 0.0))
            else:
                new_route.append((activity, resource_pool, fail_prob))
        route = new_route
    
    return route


def arrival_process(env, case_counter, event_log, rng):
    """Generate cases with observed inter-arrival pattern."""
    rate = 1.0 / 140.0
    
    while True:
        iat = rng.exponential(1.0 / rate)
        yield env.timeout(iat)
        
        case_id = f"case_{case_counter[0]}"
        case_counter[0] += 1
        
        variants = list(VARIANT_MIX.keys())
        probs = list(VARIANT_MIX.values())
        variant = rng.choice(variants, p=probs)
        
        env.process(case_processing(env, case_id, variant, event_log, rng))


def case_processing(env, case_id, variant, event_log, rng):
    """Process a case through its routing."""
    case_arrival = env.now
    route = generate_routing(variant, rng)
    
    for activity, resource_pool, fail_prob in route:
        resource_name = get_resource(activity, resource_pool, rng)
        service_time = sample_service_time(activity, rng)
        
        failed = False
        if FAILURES_ENABLED and rng.random() < fail_prob:
            failed = True
        
        result = yield from execute_step(env, case_id, variant, activity, resource_name, 
                                        service_time, failed, event_log, case_arrival)
        
        if result == "failure":
            service_time = sample_service_time(activity, rng)
            yield from execute_step(env, case_id, variant, activity, resource_name, 
                                   service_time, False, event_log, case_arrival)


def execute_step(env, case_id, variant, activity, resource_name, service_time, failed, event_log, case_arrival):
    """Execute a single step."""
    resource = env.resources[resource_name]
    
    queue_enter = env.now
    
    with resource.request() as req:
        yield req
        service_start = env.now
        
        event_log.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource_name,
            "case_arrival": case_arrival,
            "queue_enter": queue_enter,
            "time:timestamp": service_start,
            "operation_end_time": service_start + service_time,
            "lifecycle:state": "failure" if failed else "success",
        })
        
        yield env.timeout(service_time)
        
        return "failure" if failed else "success"


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures = FAILURES_ENABLED
    
    env = simpy.Environment()
    
    env.resources = {}
    for name, capacity in RESOURCE_CAPACITIES.items():
        env.resources[name] = simpy.Resource(env, capacity=capacity)
    
    event_log = []
    case_counter = [0]
    
    env.process(arrival_process(env, case_counter, event_log, rng))
    
    env.run(until=sim_time)
    
    df = pd.DataFrame(event_log)
    
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Generated {len(df)} events for {df['case_id'].nunique()} cases")
    print(df.head())
