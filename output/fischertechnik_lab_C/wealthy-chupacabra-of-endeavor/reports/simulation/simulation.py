"""
Discrete-Event Simulation of a two-line manufacturing system.

The model reproduces the behaviour observed in data/event_log.csv:
  - 9 product variants (process models) with variant-specific routing
  - Two production lines (line 1: ov_1/mm_1/wt_1/sm_1/vgr_1, line 2: ov_2/mm_2/wt_2/sm_2/vgr_2)
  - Shared resources: hbw_1, hbw_2, hw_1, pm_1, dm_2
  - All resources have capacity 1
  - Empirical service-time distributions (resampled from observed data)
  - Batched arrival process (empirical inter-arrival gaps)
  - WF_104 rework loop (probabilistic branch after human_review)
  - WF_1106 conditional routing (drill vs cylindrical_drill)
  - Terminal scrap failures on unload[hbw_2] and pick_up_and_transport[vgr_1]
"""

import simpy
import numpy as np
import pandas as pd
import random

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time by run_single_replication)
# ---------------------------------------------------------------------------

RESOURCE_CAPACITIES = {
    "dm_2": 1, "hbw_1": 1, "hbw_2": 1, "hw_1": 1,
    "mm_1": 1, "mm_2": 1, "ov_1": 1, "ov_2": 1,
    "pm_1": 1, "sm_1": 1, "sm_2": 1, "vgr_1": 1,
    "vgr_2": 1, "wt_1": 1, "wt_2": 1,
}

SIMULATION_TIME = 5461.5  # seconds (observation window)
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ---------------------------------------------------------------------------
# Empirical service-time samples (activity|resource -> list of durations)
# ---------------------------------------------------------------------------

SERVICE_SAMPLES = {
    "burn|ov_1": [21.64, 31.61, 26.69, 36.78, 21.56, 31.59, 26.51, 21.42, 26.69, 31.59, 36.48, 21.55, 26.44, 21.44],
    "burn|ov_2": [26.78, 36.66, 31.42, 41.53, 31.39, 26.47, 36.45, 26.45, 31.55, 41.45, 36.45, 31.55, 41.53, 26.44, 31.56, 36.59, 26.67, 31.55],
    "cylindrical_drill|dm_2": [39.08, 46.83],
    "deburr|mm_1": [13.88, 14.47, 14.06, 13.86, 13.88, 13.84, 14.02, 14.27, 66.56, 15.66, 14.84, 15.06, 14.62, 14.05],
    "deburr|mm_2": [14.25, 14.09, 14.24, 14.09, 14.27],
    "drill|dm_2": [26.91, 15.81, 41.95, 23.84],
    "drill|mm_2": [5.31, 15.45, 15.44, 5.08, 14.06, 5.28, 32.2, 16.86],
    "get_empty_bucket|hbw_1": [48.11, 36.41, 33.74, 42.38, 34.17, 41.5, 36.62, 39.78, 36.11, 32.95, 42.75, 36.09, 39.89, 36.83],
    "human_review|hw_1": [0.76, 56.77, 5.71, 185.06, 113.86, 0.0, 61.27, 0.33, 0.0, 34.78, 13.23, 0.88, 5.91, 17.52, 115.72, 27.12, 63.23],
    "lower|dm_2": [13.84, 13.83, 13.84, 13.84],
    "mill|mm_1": [6.31, 5.28, 6.11, 5.08, 5.28, 5.28, 5.28],
    "mill|mm_2": [14.45, 14.02, 14.45, 14.3],
    "pick_up_and_transport|vgr_1": [42.0, 37.92, 41.83, 20.77, 46.38, 19.33, 20.98, 10.84, 52.2, 42.78, 48.99, 20.81, 43.83, 13.08, 41.87, 26.0, 51.42, 12.84, 49.52, 20.89, 37.61, 19.3, 42.56, 13.19, 20.89, 46.09, 12.81, 41.94, 47.39, 48.38, 48.45, 43.33, 19.34, 51.44, 19.48, 50.09, 47.12, 47.27, 46.95, 40.67, 25.88, 11.2, 42.48, 51.58, 25.77, 10.97, 50.06, 41.7, 48.08, 19.12, 19.56, 45.59, 19.45, 49.92, 19.44, 40.61, 48.45, 22.97, 19.53, 49.73, 47.39, 43.16, 25.75, 51.3, 13.0, 49.53, 24.08, 19.34],
    "pick_up_and_transport|vgr_2": [43.27, 36.48, 43.86, 35.61, 43.97, 37.75, 38.01, 37.11, 38.27, 36.94, 44.31, 43.36, 36.47, 37.7, 43.26, 35.72, 30.48, 43.94, 43.3, 42.94, 43.38, 36.19, 36.28, 43.75, 43.48, 36.22, 38.88, 46.38, 43.58, 35.36, 43.91, 35.83, 43.27, 43.75, 31.36, 44.12],
    "pick_up_and_transport|wt_1": [25.92, 26.03, 25.94, 25.94, 25.81, 26.03, 26.06, 26.03, 26.14, 26.05, 26.03, 26.03, 26.03, 25.92],
    "pick_up_and_transport|wt_2": [29.53, 29.31, 29.45, 29.42, 29.42, 29.31, 29.31, 29.22, 29.2, 29.2, 29.2, 29.2, 29.09, 29.44, 29.44],
    "punch_gill|pm_1": [27.24, 23.86, 27.69, 27.45],
    "punch_recesses|pm_1": [23.83, 23.67],
    "punch_ribbing|pm_1": [23.8, 23.34],
    "sort|sm_1": [12.2, 12.39, 13.31, 13.0, 10.78, 13.42],
    "sort|sm_2": [8.58, 10.38, 8.62, 10.16, 21.27, 10.19, 8.78],
    "store_empty_bucket|hbw_2": [39.5, 35.89, 31.73, 41.7, 37.86, 33.94, 44.03, 40.09, 36.41, 33.98, 35.7, 32.17, 41.75, 37.91, 35.81, 33.84, 43.8, 40.11, 36.2, 37.84, 31.81, 41.53, 33.95, 43.92, 40.27, 35.8, 39.7, 34.17, 31.77, 37.7, 36.08, 35.84, 33.89, 31.73],
    "store|hbw_1": [39.92, 30.73, 40.19, 39.3, 34.7, 39.89, 40.17, 38.73, 34.39, 39.58, 35.12, 39.33, 31.53],
    "temper|ov_1": [51.44, 51.58, 51.53, 51.55, 51.53, 53.0, 51.56, 51.55],
    "transport_from_to|mm_1": [12.39],
    "transport_from_to|mm_2": [12.2, 12.45],
    "transport|sm_1": [18.98, 18.92, 18.97, 19.06, 19.8, 19.0, 19.03, 58.33, 20.53],
    "transport|sm_2": [14.78, 14.7, 14.97, 14.31, 14.97, 14.22, 14.66, 14.91, 14.84, 14.5],
    "unload|hbw_2": [51.2, 38.31, 34.36, 45.02, 36.05, 32.38, 45.33, 35.98, 32.45, 31.59, 0.05, 40.28, 34.58, 45.03, 35.66, 36.42, 34.02, 46.11, 35.45, 31.99, 38.84, 36.62, 35.61, 45.2, 0.03, 35.81, 41.34, 41.53, 37.02, 33.25, 44.81, 35.41, 33.95, 43.16, 33.98, 33.05, 46.91],
}

# ---------------------------------------------------------------------------
# Routing per variant: list of (activity, resource) tuples
# ---------------------------------------------------------------------------

ROUTING = {
    "WF_101": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("store_empty_bucket", "hbw_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("burn", "ov_1"),
        ("temper", "ov_1"),
        ("pick_up_and_transport", "wt_1"),
        ("mill", "mm_1"),
        ("deburr", "mm_1"),
        ("sort", "sm_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("get_empty_bucket", "hbw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_102": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("store_empty_bucket", "hbw_2"),
        ("burn", "ov_2"),
        ("pick_up_and_transport", "wt_2"),
        ("drill", "mm_2"),
        ("transport", "sm_2"),
        ("lower", "dm_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("get_empty_bucket", "hbw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_103": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("store_empty_bucket", "hbw_2"),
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
        ("get_empty_bucket", "hbw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_104": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("store_empty_bucket", "hbw_2"),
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
        ("get_empty_bucket", "hbw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_105": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("store_empty_bucket", "hbw_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("burn", "ov_1"),
        ("pick_up_and_transport", "wt_1"),
        ("deburr", "mm_1"),
        ("sort", "sm_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("get_empty_bucket", "hbw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_108": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("store_empty_bucket", "hbw_2"),
        ("burn", "ov_2"),
        ("pick_up_and_transport", "wt_2"),
        ("drill", "mm_2"),
        ("deburr", "mm_2"),
        ("sort", "sm_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("get_empty_bucket", "hbw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_109": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("store_empty_bucket", "hbw_2"),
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
        ("get_empty_bucket", "hbw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_1106": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("store_empty_bucket", "hbw_2"),
        ("burn", "ov_2"),
        ("pick_up_and_transport", "wt_2"),
        ("transport_from_to", "mm_2"),
        ("transport", "sm_2"),
        ("drill", "dm_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("get_empty_bucket", "hbw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_1107": [
        ("unload", "hbw_2"),
        ("pick_up_and_transport", "vgr_2"),
        ("store_empty_bucket", "hbw_2"),
        ("pick_up_and_transport", "vgr_1"),
        ("burn", "ov_1"),
        ("transport_from_to", "mm_1"),
        ("transport", "sm_1"),
        ("punch_gill", "pm_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"),
        ("get_empty_bucket", "hbw_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
}

# WF_104 rework loop (inserted after human_review with probability ~1/3)
REWORK_LOOP = [
    ("pick_up_and_transport", "vgr_2"),
    ("store_empty_bucket", "hbw_2"),
    ("burn", "ov_2"),
    ("pick_up_and_transport", "wt_2"),
    ("mill", "mm_2"),
    ("sort", "sm_2"),
    ("pick_up_and_transport", "vgr_2"),
    ("pick_up_and_transport", "vgr_1"),
    ("pick_up_and_transport", "vgr_1"),
]

# ---------------------------------------------------------------------------
# Variant proportions (by case count)
# ---------------------------------------------------------------------------

VARIANT_PROPS = {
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
# Empirical inter-arrival gaps (seconds)
# ---------------------------------------------------------------------------

ARRIVAL_GAPS = [145.4, 125.2, 121.7, 135.7, 130.8, 120.3, 139.4, 127.7, 120.1, 245.5, 1.8, 121.6, 363.6, 136.2, 126.3, 124.9, 115.3, 145.2, 127.6, 124.3, 132.0, 265.6, 123.9, 405.1, 3.0, 126.2, 129.0, 243.5, 120.3, 119.3, 137.4, 128.5, 126.3, 128.9, 114.7, 119.9]

# ---------------------------------------------------------------------------
# Failure probabilities per (activity|resource)
# ---------------------------------------------------------------------------

FAILURE_PROBS = {
    "unload|hbw_2": 2 / 37,
    "pick_up_and_transport|vgr_1": 3 / 68,
}

# WF_104 rework probability
REWORK_PROB = 1 / 3

# WF_1106 cylindrical_drill probability
CYL_DRILL_PROB = 2 / 6


# ---------------------------------------------------------------------------
# Simulation
# ---------------------------------------------------------------------------

def run_single_replication(seed: int) -> pd.DataFrame:
    """Run one replication of the simulation and return the event log."""
    random.seed(seed)
    np.random.seed(seed)

    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    capacities = RESOURCE_CAPACITIES

    env = simpy.Environment()

    # Create resources
    resources = {
        name: simpy.Resource(env, capacity=cap)
        for name, cap in capacities.items()
    }

    # Event log
    events = []

    # Case counter
    case_counter = [0]

    # Variant names and probabilities
    variant_names = list(VARIANT_PROPS.keys())
    variant_probs = list(VARIANT_PROPS.values())

    def arrival_process():
        """Generate cases with empirical inter-arrival gaps."""
        # Initial delay (first case arrives at t=3.5s)
        yield env.timeout(3.5)

        while True:
            # Draw inter-arrival time
            gap = random.choice(ARRIVAL_GAPS) / arrival_scale
            yield env.timeout(gap)

            # Create a new case
            case_id = f"case_{case_counter[0]}"
            case_counter[0] += 1

            # Assign variant
            variant = np.random.choice(variant_names, p=variant_probs)

            # Start case processing
            env.process(process_case(env, case_id, variant, resources, events,
                                     failures_enabled))

    def process_case(env, case_id, variant, resources, events,
                     failures_enabled):
        """Process a single case through its routing sequence."""
        case_arrival = env.now

        # Get routing for this variant
        routing = list(ROUTING[variant])

        # WF_104 rework loop (probabilistic branch after human_review)
        if variant == "WF_104":
            hr_idx = next(i for i, (a, r) in enumerate(routing)
                          if a == "human_review")
            if random.random() < REWORK_PROB:
                routing = routing[:hr_idx + 1] + REWORK_LOOP + routing[hr_idx + 1:]

        # WF_1106 conditional routing (drill vs cylindrical_drill)
        if variant == "WF_1106":
            if random.random() < CYL_DRILL_PROB:
                routing = [
                    ("cylindrical_drill", r) if a == "drill" else (a, r)
                    for a, r in routing
                ]

        # Process each step
        for activity, resource_name in routing:
            resource = resources[resource_name]

            # Request resource
            queue_enter = env.now
            req = resource.request()
            yield req

            # Service start
            service_start = env.now

            # Draw service time
            key = f"{activity}|{resource_name}"
            samples = SERVICE_SAMPLES.get(key, [10.0])
            service_time = random.choice(samples)

            # Service
            yield env.timeout(service_time)

            # Service end
            service_end = env.now

            # Check for failure
            failed = False
            if failures_enabled:
                fail_prob = FAILURE_PROBS.get(key, 0.0)
                if random.random() < fail_prob:
                    failed = True

            # Release resource
            resource.release(req)

            # Record event
            events.append({
                "case_id": case_id,
                "variant": variant,
                "activity": activity,
                "resource": resource_name,
                "case_arrival": case_arrival,
                "queue_enter": queue_enter,
                "time:timestamp": service_start,
                "operation_end_time": service_end,
                "lifecycle:state": "failure" if failed else "success",
            })

            # If failure, case ends (terminal scrap)
            if failed:
                return

    # Start arrival process
    env.process(arrival_process())

    # Run simulation
    env.run(until=sim_time)

    # Return event log
    return pd.DataFrame(events)


if __name__ == "__main__":
    # Demo: run one replication and print a summary
    df = run_single_replication(seed=42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(f"Time range: {df['operation_end_time'].min():.1f} - {df['operation_end_time'].max():.1f}")
