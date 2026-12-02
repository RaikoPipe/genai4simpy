"""
Discrete-event simulation of the manufacturing system that produced data/event_log.csv.

System overview (derived from the log):
- 9 product variants (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107).
- Each case is a workpiece that follows a variant-specific route through 15 single-capacity resources.
- All cases start at hbw_2 (unload), cross between floor 1 and floor 2 via vgr transports,
  and end at hbw_1 (store).
- Two side activities run in parallel with the main flow:
  * store_empty_bucket (hbw_2): spawned after each vgr_2 transport.
  * get_empty_bucket (hbw_1): spawned after human_review.
- Failures occur on unload (5.4%) and pick_up_and_transport (2.3%); failed cases are abandoned.
- Cases arrive in bursts (1-9 cases) with small intra-burst gaps and large inter-burst gaps.
"""

import random
import numpy as np
import pandas as pd
import simpy

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time by run_single_replication)
# ---------------------------------------------------------------------------

RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "wt_1": 1, "wt_2": 1,
    "ov_1": 1, "ov_2": 1,
    "mm_1": 1, "mm_2": 1,
    "dm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "pm_1": 1,
    "hw_1": 1,
}

SIMULATION_TIME = 5461.5  # seconds (observation window length)
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ---------------------------------------------------------------------------
# Variant routes (main flow, excluding side activities)
# Each step is (activity, resource).
# ---------------------------------------------------------------------------

VARIANT_ROUTES = {
    "WF_101": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("burn", "ov_1"),
        ("temper", "ov_1"),
        ("pick_up_and_transport", "wt_1"),
        ("mill", "mm_1"),
        ("deburr", "mm_1"),
        ("sort", "sm_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_102": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("burn", "ov_2"),
        ("pick_up_and_transport", "wt_2"),
        ("drill", "mm_2"),
        ("transport", "sm_2"),
        ("lower", "dm_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_103": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("burn", "ov_1"),
        ("temper", "ov_1"),
        ("pick_up_and_transport", "wt_1"),
        ("mill", "mm_1"),
        ("deburr", "mm_1"),
        ("transport", "sm_1"),
        ("punch_recesses", "pm_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_104": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("burn", "ov_2"),
        ("pick_up_and_transport", "wt_2"),
        ("sort", "sm_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "wt_1"),
        ("deburr", "mm_1"),
        ("transport", "sm_1"),
        ("punch_gill", "pm_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_2"),
        ("burn", "ov_2"),
        ("pick_up_and_transport", "wt_2"),
        ("mill", "mm_2"),
        ("sort", "sm_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_105": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("burn", "ov_1"),
        ("pick_up_and_transport", "wt_1"),
        ("deburr", "mm_1"),
        ("sort", "sm_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_108": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("burn", "ov_2"),
        ("pick_up_and_transport", "wt_2"),
        ("drill", "mm_2"),
        ("deburr", "mm_2"),
        ("sort", "sm_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_109": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("burn", "ov_1"),
        ("temper", "ov_1"),
        ("pick_up_and_transport", "wt_1"),
        ("mill", "mm_1"),
        ("deburr", "mm_1"),
        ("transport", "sm_1"),
        ("punch_ribbing", "pm_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_1106": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("burn", "ov_2"),
        ("pick_up_and_transport", "wt_2"),
        ("transport_from_to", "mm_2"),
        ("transport", "sm_2"),
        ("drill", "dm_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_1107": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("burn", "ov_1"),
        ("transport_from_to", "mm_1"),
        ("transport", "sm_1"),
        ("punch_gill", "pm_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
}

# ---------------------------------------------------------------------------
# Service time distributions (gamma: shape, scale) per (activity, resource)
# Fitted to the observed service times (start -> complete).
# ---------------------------------------------------------------------------

SERVICE_TIMES = {
    ("unload", "hbw_2"): (13.13, 2.755),
    ("pick_up_and_transport", "vgr_1"): (5.95, 5.793),
    ("pick_up_and_transport", "vgr_2"): (94.18, 0.424),
    ("pick_up_and_transport", "wt_1"): (2703.55, 0.010),
    ("pick_up_and_transport", "wt_2"): (3438.10, 0.009),
    ("burn", "ov_1"): (26.14, 1.044),
    ("burn", "ov_2"): (39.98, 0.823),
    ("temper", "ov_1"): (10698.49, 0.005),
    ("mill", "mm_1"): (121.77, 0.045),
    ("mill", "mm_2"): (818.50, 0.017),
    ("deburr", "mm_1"): (1.80, 10.019),
    ("deburr", "mm_2"): (805.15, 0.018),
    ("drill", "mm_2"): (2.62, 5.234),
    ("drill", "dm_2"): (8.21, 3.305),
    ("cylindrical_drill", "dm_2"): (44.44, 0.966),
    ("sort", "sm_1"): (195.37, 0.064),
    ("sort", "sm_2"): (7.04, 1.583),
    ("transport", "sm_1"): (3.70, 6.383),
    ("transport", "sm_2"): (862.71, 0.017),
    ("transport_from_to", "mm_1"): (44.44, 0.279),
    ("transport_from_to", "mm_2"): (44.44, 0.277),
    ("punch_gill", "pm_1"): (287.29, 0.092),
    ("punch_recesses", "pm_1"): (44.44, 0.534),
    ("punch_ribbing", "pm_1"): (44.44, 0.530),
    ("lower", "dm_2"): (766.15, 0.018),
    ("human_review", "hw_1"): (0.64, 64.195),
    ("store", "hbw_1"): (126.92, 0.293),
    ("store_empty_bucket", "hbw_2"): (102.97, 0.359),
    ("get_empty_bucket", "hbw_1"): (88.82, 0.432),
}

# ---------------------------------------------------------------------------
# Failure rates per activity
# ---------------------------------------------------------------------------

FAILURE_RATES = {
    "unload": 0.054,
    "pick_up_and_transport": 0.023,
}

# ---------------------------------------------------------------------------
# Variant mix (fraction of cases per variant)
# ---------------------------------------------------------------------------

VARIANT_MIX = {
    "WF_101": 4 / 37,
    "WF_102": 5 / 37,
    "WF_103": 5 / 37,
    "WF_104": 3 / 37,
    "WF_105": 4 / 37,
    "WF_108": 3 / 37,
    "WF_109": 3 / 37,
    "WF_1106": 6 / 37,
    "WF_1107": 4 / 37,
}

# ---------------------------------------------------------------------------
# Arrival process parameters
# ---------------------------------------------------------------------------

BURST_SIZES = [9, 1, 5, 5, 2, 1, 1, 2, 1, 6, 1, 3]
BURST_INTER_ARRIVAL_MEAN = 472.0  # seconds
INTRA_BURST_GAP_MEAN = 1.7  # seconds


# Resource type mapping (for activity names)
RESOURCE_TYPE = {
    'hbw_1': 'hbw', 'hbw_2': 'hbw',
    'vgr_1': 'vgr', 'vgr_2': 'vgr',
    'wt_1': 'wt', 'wt_2': 'wt',
    'ov_1': 'ov', 'ov_2': 'ov',
    'mm_1': 'mm', 'mm_2': 'mm',
    'dm_2': 'dm',
    'sm_1': 'sm', 'sm_2': 'sm',
    'pm_1': 'pm',
    'hw_1': 'hw',
}

def get_activity_name(activity, resource):
    # Derive the full activity name from the base activity and resource.
    rtype = RESOURCE_TYPE.get(resource, resource.split('_')[0])
    return "/%s/%s" % (rtype, activity)


def run_single_replication(seed: int) -> pd.DataFrame:
    """Run one replication of the simulation and return the event log."""
    random.seed(seed)
    np.random.seed(seed)

    # Read knobs at call time
    sim_time = SIMULATION_TIME
    rate_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    capacities = RESOURCE_CAPACITIES

    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=cap) for name, cap in capacities.items()}

    events = []

    def sample_service_time(activity, resource):
        shape, scale = SERVICE_TIMES.get((activity, resource), (1.0, 30.0))
        return np.random.gamma(shape, scale)

    def sample_variant():
        variants = list(VARIANT_MIX.keys())
        probs = [VARIANT_MIX[v] for v in variants]
        return np.random.choice(variants, p=probs)

    def sample_burst_size():
        return int(np.random.choice(BURST_SIZES))

    def execute_step(case_id, variant, activity, resource, arrival_time):
        """Execute one step: request resource, wait for service, record event."""
        res = resources[resource]
        queue_enter = env.now
        req = res.request()
        yield req
        start = env.now
        duration = sample_service_time(activity, resource)
        yield env.timeout(duration)
        end = env.now
        res.release(req)

        # Check for failure
        failed = False
        if failures_enabled and activity in FAILURE_RATES:
            if random.random() < FAILURE_RATES[activity]:
                failed = True

        events.append({
            "case_id": f"case_{case_id}",
            "variant": variant,
            "activity": get_activity_name(activity, resource),
            "resource": resource,
            "case_arrival": arrival_time,
            "queue_enter": queue_enter,
            "time:timestamp": start,
            "operation_end_time": end,
            "lifecycle:state": "failure" if failed else "success",
        })
        return failed

    def side_activity(case_id, variant, activity, resource, arrival_time):
        """Execute a side activity (runs in parallel with the main flow)."""
        yield from execute_step(case_id, variant, activity, resource, arrival_time)

    def case_process(case_id, variant):
        """Process one case through its route."""
        arrival_time = env.now
        route = VARIANT_ROUTES[variant]
        store_spawned = False
        get_spawned = False
        for i, (activity, resource) in enumerate(route):
            # Execute the step
            failed = yield from execute_step(case_id, variant, activity, resource, arrival_time)
            if failed:
                break  # abandon the case

            # Spawn side activities AFTER the step completes (once each)
            if not store_spawned and activity == "pick_up_and_transport" and resource == "vgr_2":
                env.process(side_activity(case_id, variant, "store_empty_bucket", "hbw_2", arrival_time))
                store_spawned = True
            if not get_spawned and activity == "human_review":
                env.process(side_activity(case_id, variant, "get_empty_bucket", "hbw_1", arrival_time))
                get_spawned = True

    def arrival_process():
        """Generate cases in bursts."""
        case_id = 0
        # First case arrives at t=0
        case_id += 1
        variant = sample_variant()
        env.process(case_process(case_id, variant))

        while True:
            # Inter-burst gap
            yield env.timeout(np.random.exponential(BURST_INTER_ARRIVAL_MEAN) / rate_scale)

            # Generate a burst
            burst_size = sample_burst_size()
            for i in range(burst_size):
                case_id += 1
                variant = sample_variant()
                if i > 0:  # Not the first case in the burst
                    yield env.timeout(np.random.exponential(INTRA_BURST_GAP_MEAN) / rate_scale)
                env.process(case_process(case_id, variant))

    env.process(arrival_process())
    env.run(until=sim_time)

    return pd.DataFrame(events)


if __name__ == "__main__":
    df = run_single_replication(seed=42)
    print(f"Events: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
