"""
Discrete-event simulation of the manufacturing system that produced data/event_log.csv.

System overview (derived from the log):
- 9 product variants (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107)
- 15 resources across two shop floors (_1 and _2), each with capacity 1
- Cases arrive in batches (mean gap ~145s, CV ~0.52)
- Each case follows a variant-specific route of sequential phases; within a phase,
  activities run in parallel (barrier model: next phase starts after all activities
  in the current phase complete)
- Service times are drawn from empirical distributions (mean/sd per activity and VGR route)
- Failures are terminal (case aborts, no retry), rate ~1.32% per attempt
"""

import simpy
import numpy as np
import pandas as pd
import random

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time by run_single_replication)
# ---------------------------------------------------------------------------

RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1, "hw_1": 1,
    "mm_1": 1, "mm_2": 1, "ov_1": 1, "ov_2": 1,
    "pm_1": 1, "sm_1": 1, "sm_2": 1,
    "vgr_1": 1, "vgr_2": 1, "wt_1": 1, "wt_2": 1,
    "dm_2": 1,
}

SIMULATION_TIME = 5461.5  # seconds (observation window)

ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ---------------------------------------------------------------------------
# Service-time parameters: activity -> (mean, sd) in seconds
# ---------------------------------------------------------------------------
SERVICE_TIMES = {
    "/hbw/unload": (36.2, 10.1),
    "/hbw/store_empty_bucket": (37.0, 3.7),
    "/hbw/get_empty_bucket": (38.4, 4.2),
    "/hbw/store": (37.2, 3.4),
    "/hw/human_review": (41.3, 53.1),
    "/ov/burn": (30.5, 6.1),
    "/ov/temper": (51.7, 0.5),
    "/wt/pick_up_and_transport": (27.7, 1.7),
    "/mm/mill": (8.7, 4.5),
    "/mm/deburr": (17.1, 12.0),
    "/mm/drill": (13.7, 9.1),
    "/mm/transport_from_to": (12.3, 0.1),
    "/sm/sort": (11.8, 3.3),
    "/sm/transport": (18.9, 9.8),
    "/pm/punch_gill": (26.6, 1.8),
    "/pm/punch_recesses": (23.8, 0.1),
    "/pm/punch_ribbing": (23.6, 0.3),
    "/dm/lower": (13.8, 0.0),
    "/dm/drill": (27.1, 10.9),
    "/dm/cylindrical_drill": (43.0, 5.5),
}

# VGR route service times: route -> (mean, sd) in seconds
VGR_SERVICE_TIMES = {
    "hbw_2_pos->dm_2_sink_pos": (42.6, 2.2),
    "hbw_2_pos->ov_2_pos": (35.8, 2.2),
    "dm_2_sink_pos->ov_1_pos": (47.3, 3.4),
    "dm_2_sink_pos->hw_1_pos": (43.7, 3.3),
    "sm_1_sink_2_pos->hw_1_pos": (39.3, 1.9),
    "sm_1_sink_3_pos->hw_1_pos": (42.2, 2.2),
    "sm_2_sink_2_pos->dm_2_sink_pos": (43.5, 0.3),
    "sm_2_sink_3_pos->dm_2_sink_pos": (45.3, 1.5),
    "pm_1_sink_pos->hw_1_pos": (47.3, 4.1),
    "hw_1_pos->hbw_1_waiting_platform_pos": (22.1, 2.7),
    "hbw_1_waiting_platform_pos->hbw_1_pos": (15.3, 3.8),
}

# ---------------------------------------------------------------------------
# Routing: variant -> list of phases; each phase is a list of
#   (activity, resource, vgr_route_or_None)
# Activities within a phase run in parallel (barrier model).
# ---------------------------------------------------------------------------
ROUTING = {
    "WF_101": [
        [("/hbw/unload", "hbw_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_2", "hbw_2_pos->dm_2_sink_pos")],
        [("/hbw/store_empty_bucket", "hbw_2", None),
         ("/vgr/pick_up_and_transport", "vgr_1", "dm_2_sink_pos->ov_1_pos")],
        [("/ov/burn", "ov_1", None)],
        [("/ov/temper", "ov_1", None)],
        [("/wt/pick_up_and_transport", "wt_1", None)],
        [("/mm/mill", "mm_1", None)],
        [("/mm/deburr", "mm_1", None)],
        [("/sm/sort", "sm_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "sm_1_sink_2_pos->hw_1_pos")],
        [("/hw/human_review", "hw_1", None)],
        [("/hbw/get_empty_bucket", "hbw_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "hw_1_pos->hbw_1_waiting_platform_pos")],
        [("/vgr/pick_up_and_transport", "vgr_1", "hbw_1_waiting_platform_pos->hbw_1_pos")],
        [("/hbw/store", "hbw_1", None)],
    ],
    "WF_102": [
        [("/hbw/unload", "hbw_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_2", "hbw_2_pos->ov_2_pos")],
        [("/hbw/store_empty_bucket", "hbw_2", None),
         ("/ov/burn", "ov_2", None),
         ("/wt/pick_up_and_transport", "wt_2", None)],
        [("/mm/drill", "mm_2", None)],
        [("/sm/transport", "sm_2", None)],
        [("/dm/lower", "dm_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "dm_2_sink_pos->hw_1_pos")],
        [("/hw/human_review", "hw_1", None)],
        [("/hbw/get_empty_bucket", "hbw_1", None),
         ("/vgr/pick_up_and_transport", "vgr_1", "hw_1_pos->hbw_1_waiting_platform_pos")],
        [("/vgr/pick_up_and_transport", "vgr_1", "hbw_1_waiting_platform_pos->hbw_1_pos")],
        [("/hbw/store", "hbw_1", None)],
    ],
    "WF_103": [
        [("/hbw/unload", "hbw_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_2", "hbw_2_pos->dm_2_sink_pos")],
        [("/hbw/store_empty_bucket", "hbw_2", None),
         ("/vgr/pick_up_and_transport", "vgr_1", "dm_2_sink_pos->ov_1_pos")],
        [("/ov/burn", "ov_1", None)],
        [("/ov/temper", "ov_1", None)],
        [("/wt/pick_up_and_transport", "wt_1", None)],
        [("/mm/mill", "mm_1", None)],
        [("/mm/deburr", "mm_1", None)],
        [("/sm/transport", "sm_1", None)],
        [("/pm/punch_recesses", "pm_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "pm_1_sink_pos->hw_1_pos")],
        [("/hw/human_review", "hw_1", None)],
        [("/hbw/get_empty_bucket", "hbw_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "hw_1_pos->hbw_1_waiting_platform_pos")],
        [("/vgr/pick_up_and_transport", "vgr_1", "hbw_1_waiting_platform_pos->hbw_1_pos")],
        [("/hbw/store", "hbw_1", None)],
    ],
    "WF_104": [
        [("/hbw/unload", "hbw_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_2", "hbw_2_pos->ov_2_pos")],
        [("/hbw/store_empty_bucket", "hbw_2", None),
         ("/ov/burn", "ov_2", None)],
        [("/wt/pick_up_and_transport", "wt_2", None)],
        [("/sm/sort", "sm_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_2", "sm_2_sink_2_pos->dm_2_sink_pos")],
        [("/vgr/pick_up_and_transport", "vgr_1", "dm_2_sink_pos->ov_1_pos")],
        [("/wt/pick_up_and_transport", "wt_1", None)],
        [("/mm/deburr", "mm_1", None)],
        [("/sm/transport", "sm_1", None)],
        [("/pm/punch_gill", "pm_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "pm_1_sink_pos->hw_1_pos")],
        [("/hw/human_review", "hw_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_2", "hbw_2_pos->ov_2_pos")],
        [("/hbw/store_empty_bucket", "hbw_2", None),
         ("/ov/burn", "ov_2", None)],
        [("/wt/pick_up_and_transport", "wt_2", None)],
        [("/mm/mill", "mm_2", None)],
        [("/sm/sort", "sm_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_2", "sm_2_sink_2_pos->dm_2_sink_pos")],
        [("/vgr/pick_up_and_transport", "vgr_1", "dm_2_sink_pos->ov_1_pos")],
        [("/vgr/pick_up_and_transport", "vgr_1", "dm_2_sink_pos->ov_1_pos")],
    ],
    "WF_105": [
        [("/hbw/unload", "hbw_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_2", "hbw_2_pos->dm_2_sink_pos")],
        [("/hbw/store_empty_bucket", "hbw_2", None),
         ("/vgr/pick_up_and_transport", "vgr_1", "dm_2_sink_pos->ov_1_pos")],
        [("/ov/burn", "ov_1", None)],
        [("/wt/pick_up_and_transport", "wt_1", None)],
        [("/mm/deburr", "mm_1", None)],
        [("/sm/sort", "sm_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "sm_1_sink_3_pos->hw_1_pos")],
        [("/hw/human_review", "hw_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "hw_1_pos->hbw_1_waiting_platform_pos"),
         ("/hbw/get_empty_bucket", "hbw_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "hbw_1_waiting_platform_pos->hbw_1_pos")],
        [("/hbw/store", "hbw_1", None)],
    ],
    "WF_108": [
        [("/hbw/unload", "hbw_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_2", "hbw_2_pos->ov_2_pos")],
        [("/hbw/store_empty_bucket", "hbw_2", None),
         ("/ov/burn", "ov_2", None)],
        [("/wt/pick_up_and_transport", "wt_2", None)],
        [("/mm/drill", "mm_2", None)],
        [("/mm/deburr", "mm_2", None)],
        [("/sm/sort", "sm_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_2", "sm_2_sink_3_pos->dm_2_sink_pos")],
        [("/vgr/pick_up_and_transport", "vgr_1", "dm_2_sink_pos->hw_1_pos")],
        [("/hw/human_review", "hw_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "hw_1_pos->hbw_1_waiting_platform_pos"),
         ("/hbw/get_empty_bucket", "hbw_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "hbw_1_waiting_platform_pos->hbw_1_pos")],
        [("/hbw/store", "hbw_1", None)],
    ],
    "WF_109": [
        [("/hbw/unload", "hbw_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_2", "hbw_2_pos->dm_2_sink_pos")],
        [("/hbw/store_empty_bucket", "hbw_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "dm_2_sink_pos->ov_1_pos")],
        [("/ov/burn", "ov_1", None)],
        [("/ov/temper", "ov_1", None)],
        [("/wt/pick_up_and_transport", "wt_1", None)],
        [("/mm/mill", "mm_1", None)],
        [("/mm/deburr", "mm_1", None)],
        [("/sm/transport", "sm_1", None)],
        [("/pm/punch_ribbing", "pm_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "pm_1_sink_pos->hw_1_pos")],
        [("/hw/human_review", "hw_1", None)],
        [("/hbw/get_empty_bucket", "hbw_1", None),
         ("/vgr/pick_up_and_transport", "vgr_1", "hw_1_pos->hbw_1_waiting_platform_pos")],
        [("/vgr/pick_up_and_transport", "vgr_1", "hbw_1_waiting_platform_pos->hbw_1_pos")],
        [("/hbw/store", "hbw_1", None)],
    ],
    "WF_1106": [
        [("/hbw/unload", "hbw_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_2", "hbw_2_pos->ov_2_pos")],
        [("/hbw/store_empty_bucket", "hbw_2", None),
         ("/ov/burn", "ov_2", None)],
        [("/wt/pick_up_and_transport", "wt_2", None)],
        [("/mm/transport_from_to", "mm_2", None)],
        [("/sm/transport", "sm_2", None)],
        [("/dm/drill", "dm_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "dm_2_sink_pos->hw_1_pos")],
        [("/hw/human_review", "hw_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "hw_1_pos->hbw_1_waiting_platform_pos"),
         ("/hbw/get_empty_bucket", "hbw_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "hbw_1_waiting_platform_pos->hbw_1_pos")],
        [("/hbw/store", "hbw_1", None)],
    ],
    "WF_1107": [
        [("/hbw/unload", "hbw_2", None)],
        [("/vgr/pick_up_and_transport", "vgr_2", "hbw_2_pos->dm_2_sink_pos")],
        [("/hbw/store_empty_bucket", "hbw_2", None),
         ("/vgr/pick_up_and_transport", "vgr_1", "dm_2_sink_pos->ov_1_pos")],
        [("/ov/burn", "ov_1", None)],
        [("/mm/transport_from_to", "mm_1", None)],
        [("/sm/transport", "sm_1", None)],
        [("/pm/punch_gill", "pm_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "pm_1_sink_pos->hw_1_pos")],
        [("/hw/human_review", "hw_1", None)],
        [("/hbw/get_empty_bucket", "hbw_1", None)],
        [("/vgr/pick_up_and_transport", "vgr_1", "hw_1_pos->hbw_1_waiting_platform_pos")],
        [("/vgr/pick_up_and_transport", "vgr_1", "hbw_1_waiting_platform_pos->hbw_1_pos")],
        [("/hbw/store", "hbw_1", None)],
    ],
}

# ---------------------------------------------------------------------------
# Variant mix (proportion of cases per variant)
# ---------------------------------------------------------------------------
VARIANT_MIX = {
    "WF_1106": 0.1622,
    "WF_102": 0.1351,
    "WF_103": 0.1351,
    "WF_101": 0.1081,
    "WF_105": 0.1081,
    "WF_1107": 0.1081,
    "WF_104": 0.0811,
    "WF_108": 0.0811,
    "WF_109": 0.0811,
}


# ---------------------------------------------------------------------------
# Arrival process parameters (batch-based)
# ---------------------------------------------------------------------------
# Cases arrive in batches (bursts). Inter-batch gaps follow a Gamma distribution.
# Batch sizes follow a Negative Binomial distribution.
# Within-batch gaps are small (exponential, mean ~5s).
FIRST_ARRIVAL = 0.0  # seconds (first batch at t=0)
INTER_BATCH_SHAPE = 4.14   # Gamma shape (CV ~0.49)
INTER_BATCH_SCALE = 133.4  # Gamma scale (mean ~553s)
BATCH_SIZE_K = 6.32        # Negative binomial k
BATCH_SIZE_P = 0.607       # Negative binomial p (mean ~4.1)
WITHIN_BATCH_MEAN = 3.0    # Exponential mean for within-batch gaps (seconds)

# ---------------------------------------------------------------------------
# Failure rate (per attempt, terminal)
# ---------------------------------------------------------------------------
FAILURE_RATE = 0.0132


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
    resources = {
        name: simpy.Resource(env, capacity=cap) for name, cap in capacities.items()
    }

    events = []
    case_counter = [0]

    # Pre-compute variant choice arrays
    variant_names = list(VARIANT_MIX.keys())
    variant_probs = np.array([VARIANT_MIX[v] for v in variant_names])
    variant_probs = variant_probs / variant_probs.sum()

    def sample_service_time(activity, vgr_route):
        if activity == "/vgr/pick_up_and_transport":
            mean, sd = VGR_SERVICE_TIMES.get(vgr_route, (40.0, 3.0))
        else:
            mean, sd = SERVICE_TIMES.get(activity, (30.0, 5.0))
        if sd < 0.1:
            return max(0.1, mean)
        val = np.random.normal(mean, sd)
        return max(0.1, val)

    def execute_activity(case_id, variant, activity, resource_name, vgr_route, case_arrival):
        resource = resources[resource_name]
        queue_enter = env.now
        req = resource.request()
        yield req
        start = env.now
        dur = sample_service_time(activity, vgr_route)
        yield env.timeout(dur)
        end = env.now
        resource.release(req)

        failed = False
        if failures_enabled:
            failed = np.random.random() < FAILURE_RATE

        events.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource_name,
            "case_arrival": case_arrival,
            "queue_enter": queue_enter,
            "time:timestamp": start,
            "operation_end_time": end,
            "lifecycle:state": "failure" if failed else "success",
        })
        return failed

    def run_case(case_id, variant, case_arrival):
        phases = ROUTING[variant]
        for phase in phases:
            procs = []
            for (activity, resource_name, vgr_route) in phase:
                procs.append(
                    env.process(
                        execute_activity(case_id, variant, activity, resource_name, vgr_route, case_arrival)
                    )
                )
            results = yield env.all_of(procs)
            if any(results.values()):
                return  # Case aborts on failure

    def arrivals():
            yield env.timeout(FIRST_ARRIVAL / rate_scale)
            while True:
                # Release a batch of cases
                batch_size = max(1, int(np.random.negative_binomial(BATCH_SIZE_K, BATCH_SIZE_P)))
                for j in range(batch_size):
                    case_counter[0] += 1
                    case_id = f"case_{case_counter[0]}"
                    variant = np.random.choice(variant_names, p=variant_probs)
                    env.process(run_case(case_id, variant, env.now))
                    # Within-batch gap (small, exponential)
                    if j < batch_size - 1:
                        gap = np.random.exponential(WITHIN_BATCH_MEAN / rate_scale)
                        yield env.timeout(gap)
                # Inter-batch gap (Gamma distribution)
                gap = np.random.gamma(INTER_BATCH_SHAPE, INTER_BATCH_SCALE / rate_scale)
                yield env.timeout(gap)

    env.process(arrivals())
    env.run(until=sim_time)

    df = pd.DataFrame(events)
    if len(df) == 0:
        df = pd.DataFrame(
            columns=[
                "case_id", "variant", "activity", "resource",
                "case_arrival", "queue_enter", "time:timestamp",
                "operation_end_time", "lifecycle:state",
            ]
        )
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(df.head(10).to_string())
