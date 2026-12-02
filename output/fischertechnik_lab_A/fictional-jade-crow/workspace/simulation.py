"""
Discrete-Event Simulation of a two-line manufacturing system.

Reproduces the behaviour observed in data/event_log.csv:
  - 9 product variants (WF_101..WF_1107) routed across two lines.
  - Shared resources: hbw_2 (input), hbw_1 (output), vgr_2 (first transport),
    vgr_1 (rest), hw_1 (human review).
  - Line-specific resources: ov_1/ov_2 (ovens), mm_1/mm_2 (milling),
    sm_1/sm_2 (sorting), dm_2 (drilling), pm_1 (punching), wt_1/wt_2 (workpiece transport).
  - Two-phase arrivals: 8-case burst + steady-state.
  - Retryable failures (418/401 unified).
  - Parallel bucket operations (store_empty_bucket, get_empty_bucket).
"""

import simpy
import numpy as np
import pandas as pd
import random

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time)
# ---------------------------------------------------------------------------
RESOURCE_CAPACITIES = {
    "hbw_2": 1, "hbw_1": 1,
    "vgr_2": 1, "vgr_1": 1,
    "wt_1": 1, "wt_2": 1,
    "ov_1": 1, "ov_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "dm_2": 1,
    "pm_1": 1,
    "hw_1": 1,
}

SIMULATION_TIME = 3000.0  # seconds (~50 min)
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ---------------------------------------------------------------------------
# Service-time distributions (empirical, from data/event_log.csv)
# Format: (mean, std) for normal, or ("det", value) for deterministic
# ---------------------------------------------------------------------------
# hbw operations
HBW_UNLOAD = (38.5, 4.5)       # hbw_2 unload
HBW_STORE_EMPTY = (38.5, 4.5)  # hbw_2 store_empty_bucket
HBW_GET_EMPTY = (36.5, 4.5)    # hbw_1 get_empty_bucket
HBW_STORE = (37.0, 4.5)        # hbw_1 store

# vgr_2 transport (route-specific)
VGR2_HBW2_DM2SINK = (43.4, 2.0)   # hbw_2 -> dm_2_sink
VGR2_HBW2_OV2 = (36.6, 0.5)       # hbw_2 -> ov_2
VGR2_SM2SINK_DM2SINK = (43.4, 0.2)  # sm_2_sink -> dm_2_sink

# vgr_1 transport (route-specific)
VGR1_DM2SINK_HW1 = (51.7, 12.0)   # dm_2_sink -> hw_1
VGR1_DM2SINK_OV1 = (53.9, 13.2)   # dm_2_sink -> ov_1
VGR1_HW1_HBW1PLAT = (25.8, 7.7)   # hw_1 -> hbw_1 platform
VGR1_HBW1PLAT_HBW1 = (20.8, 5.5)  # hbw_1 platform -> hbw_1
VGR1_PM1SINK_HW1 = (48.3, 5.6)    # pm_1_sink -> hw_1
VGR1_SM1SINK_HW1 = (40.6, 1.3)    # sm_1_sink -> hw_1

# wt transport
WT1_OV1_MM1 = (26.1, 0.2)  # wt_1: ov_1 -> mm_1
WT2_OV2_MM2 = (29.1, 0.2)  # wt_2: ov_2 -> mm_2

# Machine operations
OV_TEMPER = (51.5, 0.0)       # ov_1 temper
MM1_MILL = (5.2, 0.1)         # mm_1 mill
MM2_MILL = (14.4, 0.0)        # mm_2 mill
MM1_DEBURR = (15.0, 0.0)      # mm_1 deburr
MM2_DEBURR = (14.2, 0.0)      # mm_2 deburr
MM1_DRILL = (20.9, 0.0)       # mm_1 drill
MM2_DRILL = (10.7, 5.4)       # mm_2 drill (5.3, 16.1)
MM2_TRANSPORT = (13.1, 0.0)   # mm_2 transport_from_to
SM1_SORT = (10.2, 1.6)        # sm_1 sort
SM2_SORT = (8.4, 0.0)         # sm_2 sort (excluding 245.7 outlier)
SM1_TRANSPORT = (18.7, 0.8)   # sm_1 transport
SM2_TRANSPORT = (14.4, 0.1)   # sm_2 transport
DM2_LOWER = (13.9, 0.0)       # dm_2 lower
DM2_CYL_DRILL = (22.0, 0.0)   # dm_2 cylindrical_drill
PM1_PUNCH_RECESS = (23.8, 0.0)  # pm_1 punch_recesses
PM1_PUNCH_GILL = (27.5, 0.0)    # pm_1 punch_gill
PM1_PUNCH_RIBBING = (23.3, 0.2) # pm_1 punch_ribbing
HW1_REVIEW = (18.0, 12.0)     # hw_1 human_review

# Burn duration per variant (deterministic, categorical)
BURN_DURATION = {
    "WF_101": 21.6, "WF_102": 26.9, "WF_103": 31.6, "WF_104": 36.9,
    "WF_105": 26.5, "WF_108": 41.8, "WF_109": 21.4, "WF_1106": 31.8,
    "WF_1107": 36.7,
}

# Failure rates per (activity, resource) - from 8 observed failures
FAIL_RATES = {
    ("/hbw/store_empty_bucket", "hbw_2"): 0.1333,
    ("/hbw/unload", "hbw_2"): 0.0588,
    ("/vgr/pick_up_and_transport", "vgr_1"): 0.1351,
}

# ---------------------------------------------------------------------------
# Arrival process
# ---------------------------------------------------------------------------
BURST_TIMES = [0.0, 0.9, 2.6, 4.0, 4.7, 5.5, 6.0, 6.9]
STEADY_GAPS = [800.0, 317.9, 2.4, 139.1, 0.7, 93.4, 5.5, 2.0, 280.9]

# ---------------------------------------------------------------------------
# Variant routes
# Each step: (activity, resource, service_time_dist, transport_route_key)
# transport_route_key is used to select the correct vgr transport distribution
# ---------------------------------------------------------------------------
VARIANTS = ["WF_101", "WF_102", "WF_103", "WF_104", "WF_105",
            "WF_108", "WF_109", "WF_1106", "WF_1107"]

# Route definitions: list of (activity, resource, dist_key)
# dist_key maps to a service-time distribution
ROUTES = {
    "WF_101": [
        ("/hbw/unload", "hbw_2", "hbw_unload"),
        ("/vgr/pick_up_and_transport", "vgr_2", "vgr2_hbw2_dm2sink"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_dm2sink_ov1"),
        ("/ov/burn", "ov_1", "burn"),
        ("/ov/temper", "ov_1", "ov_temper"),
        ("/mm/mill", "mm_1", "mm1_mill"),
        ("/mm/deburr", "mm_1", "mm1_deburr"),
        ("/sm/sort", "sm_1", "sm1_sort"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_sm1sink_hw1"),
        ("/hw/human_review", "hw_1", "hw1_review"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hw1_hbw1plat"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hbw1plat_hbw1"),
        ("/hbw/store", "hbw_1", "hbw_store"),
    ],
    "WF_102": [
        ("/hbw/unload", "hbw_2", "hbw_unload"),
        ("/vgr/pick_up_and_transport", "vgr_2", "vgr2_hbw2_ov2"),
        ("/wt/pick_up_and_transport", "wt_2", "wt2_ov2_mm2"),
        ("/mm/drill", "mm_2", "mm2_drill"),
        ("/sm/transport", "sm_2", "sm2_transport"),
        ("/dm/lower", "dm_2", "dm2_lower"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_dm2sink_hw1"),
        ("/hw/human_review", "hw_1", "hw1_review"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hw1_hbw1plat"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hbw1plat_hbw1"),
        ("/hbw/store", "hbw_1", "hbw_store"),
    ],
    "WF_103": [
        ("/hbw/unload", "hbw_2", "hbw_unload"),
        ("/vgr/pick_up_and_transport", "vgr_2", "vgr2_hbw2_dm2sink"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_dm2sink_ov1"),
        ("/ov/burn", "ov_1", "burn"),
        ("/ov/temper", "ov_1", "ov_temper"),
        ("/wt/pick_up_and_transport", "wt_1", "wt1_ov1_mm1"),
        ("/mm/mill", "mm_1", "mm1_mill"),
        ("/mm/deburr", "mm_1", "mm1_deburr"),
        ("/sm/transport", "sm_1", "sm1_transport"),
        ("/pm/punch_recesses", "pm_1", "pm1_punch_recess"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_pm1sink_hw1"),
        ("/hw/human_review", "hw_1", "hw1_review"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hw1_hbw1plat"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hbw1plat_hbw1"),
        ("/hbw/store", "hbw_1", "hbw_store"),
    ],
    "WF_104": [
        # No hbw_2 unload (cross-line variant)
        ("/vgr/pick_up_and_transport", "vgr_2", "vgr2_hbw2_ov2"),
        ("/wt/pick_up_and_transport", "wt_2", "wt2_ov2_mm2"),
        ("/mm/mill", "mm_2", "mm2_mill"),
        ("/sm/sort", "sm_2", "sm2_sort"),
        ("/vgr/pick_up_and_transport", "vgr_2", "vgr2_sm2sink_dm2sink"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_dm2sink_ov1"),
        ("/wt/pick_up_and_transport", "wt_1", "wt1_ov1_mm1"),
        ("/mm/deburr", "mm_1", "mm1_deburr"),
        ("/sm/transport", "sm_1", "sm1_transport"),
        ("/pm/punch_gill", "pm_1", "pm1_punch_gill"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_pm1sink_hw1"),
        ("/hw/human_review", "hw_1", "hw1_review"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hw1_hbw1plat"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hbw1plat_hbw1"),
        ("/hbw/store", "hbw_1", "hbw_store"),
    ],
    "WF_105": [
        ("/hbw/unload", "hbw_2", "hbw_unload"),
        ("/vgr/pick_up_and_transport", "vgr_2", "vgr2_hbw2_dm2sink"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_dm2sink_ov1"),
        ("/ov/burn", "ov_1", "burn"),
        ("/wt/pick_up_and_transport", "wt_1", "wt1_ov1_mm1"),
        ("/mm/deburr", "mm_1", "mm1_deburr"),
        ("/sm/sort", "sm_1", "sm1_sort"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_sm1sink_hw1"),
        ("/hw/human_review", "hw_1", "hw1_review"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hw1_hbw1plat"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hbw1plat_hbw1"),
        ("/hbw/store", "hbw_1", "hbw_store"),
    ],
    "WF_108": [
        ("/hbw/unload", "hbw_2", "hbw_unload"),
        ("/vgr/pick_up_and_transport", "vgr_2", "vgr2_hbw2_ov2"),
        ("/ov/burn", "ov_2", "burn"),
        ("/wt/pick_up_and_transport", "wt_2", "wt2_ov2_mm2"),
        ("/mm/drill", "mm_2", "mm2_drill"),
        ("/mm/deburr", "mm_2", "mm2_deburr"),
        ("/sm/sort", "sm_2", "sm2_sort"),
        ("/vgr/pick_up_and_transport", "vgr_2", "vgr2_sm2sink_dm2sink"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_dm2sink_hw1"),
        ("/hw/human_review", "hw_1", "hw1_review"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hw1_hbw1plat"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hbw1plat_hbw1"),
        ("/hbw/store", "hbw_1", "hbw_store"),
    ],
    "WF_109": [
        ("/hbw/unload", "hbw_2", "hbw_unload"),
        ("/vgr/pick_up_and_transport", "vgr_2", "vgr2_hbw2_dm2sink"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_dm2sink_ov1"),
        ("/ov/burn", "ov_1", "burn"),
        ("/ov/temper", "ov_1", "ov_temper"),
        ("/wt/pick_up_and_transport", "wt_1", "wt1_ov1_mm1"),
        ("/mm/mill", "mm_1", "mm1_mill"),
        ("/mm/deburr", "mm_1", "mm1_deburr"),
        ("/sm/transport", "sm_1", "sm1_transport"),
        ("/pm/punch_ribbing", "pm_1", "pm1_punch_ribbing"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_pm1sink_hw1"),
        ("/hw/human_review", "hw_1", "hw1_review"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hw1_hbw1plat"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hbw1plat_hbw1"),
        ("/hbw/store", "hbw_1", "hbw_store"),
    ],
    "WF_1106": [
        ("/hbw/unload", "hbw_2", "hbw_unload"),
        ("/vgr/pick_up_and_transport", "vgr_2", "vgr2_hbw2_ov2"),
        ("/ov/burn", "ov_2", "burn"),
        ("/wt/pick_up_and_transport", "wt_2", "wt2_ov2_mm2"),
        ("/mm/transport_from_to", "mm_2", "mm2_transport"),
        ("/sm/transport", "sm_2", "sm2_transport"),
        ("/dm/cylindrical_drill", "dm_2", "dm2_cyl_drill"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_dm2sink_hw1"),
        ("/hw/human_review", "hw_1", "hw1_review"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hw1_hbw1plat"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hbw1plat_hbw1"),
        ("/hbw/store", "hbw_1", "hbw_store"),
    ],
    "WF_1107": [
        ("/hbw/unload", "hbw_2", "hbw_unload"),
        ("/vgr/pick_up_and_transport", "vgr_2", "vgr2_hbw2_dm2sink"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_dm2sink_ov1"),
        ("/ov/burn", "ov_1", "burn"),
        ("/wt/pick_up_and_transport", "wt_1", "wt1_ov1_mm1"),
        ("/mm/drill", "mm_1", "mm1_drill"),
        ("/sm/transport", "sm_1", "sm1_transport"),
        ("/pm/punch_ribbing", "pm_1", "pm1_punch_ribbing"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_pm1sink_hw1"),
        ("/hw/human_review", "hw_1", "hw1_review"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hw1_hbw1plat"),
        ("/vgr/pick_up_and_transport", "vgr_1", "vgr1_hbw1plat_hbw1"),
        ("/hbw/store", "hbw_1", "hbw_store"),
    ],
}

# Service-time distribution lookup
DIST_LOOKUP = {
    "hbw_unload": HBW_UNLOAD,
    "hbw_store_empty": HBW_STORE_EMPTY,
    "hbw_get_empty": HBW_GET_EMPTY,
    "hbw_store": HBW_STORE,
    "vgr2_hbw2_dm2sink": VGR2_HBW2_DM2SINK,
    "vgr2_hbw2_ov2": VGR2_HBW2_OV2,
    "vgr2_sm2sink_dm2sink": VGR2_SM2SINK_DM2SINK,
    "vgr1_dm2sink_hw1": VGR1_DM2SINK_HW1,
    "vgr1_dm2sink_ov1": VGR1_DM2SINK_OV1,
    "vgr1_hw1_hbw1plat": VGR1_HW1_HBW1PLAT,
    "vgr1_hbw1plat_hbw1": VGR1_HBW1PLAT_HBW1,
    "vgr1_pm1sink_hw1": VGR1_PM1SINK_HW1,
    "vgr1_sm1sink_hw1": VGR1_SM1SINK_HW1,
    "wt1_ov1_mm1": WT1_OV1_MM1,
    "wt2_ov2_mm2": WT2_OV2_MM2,
    "ov_temper": OV_TEMPER,
    "mm1_mill": MM1_MILL,
    "mm2_mill": MM2_MILL,
    "mm1_deburr": MM1_DEBURR,
    "mm2_deburr": MM2_DEBURR,
    "mm1_drill": MM1_DRILL,
    "mm2_drill": MM2_DRILL,
    "mm2_transport": MM2_TRANSPORT,
    "sm1_sort": SM1_SORT,
    "sm2_sort": SM2_SORT,
    "sm1_transport": SM1_TRANSPORT,
    "sm2_transport": SM2_TRANSPORT,
    "dm2_lower": DM2_LOWER,
    "dm2_cyl_drill": DM2_CYL_DRILL,
    "pm1_punch_recess": PM1_PUNCH_RECESS,
    "pm1_punch_gill": PM1_PUNCH_GILL,
    "pm1_punch_ribbing": PM1_PUNCH_RIBBING,
    "hw1_review": HW1_REVIEW,
}


def sample_service_time(dist_key, variant, rng):
    """Sample a service time from the distribution for the given dist_key."""
    if dist_key == "burn":
        return BURN_DURATION.get(variant, 30.0)
    dist = DIST_LOOKUP.get(dist_key, (30.0, 5.0))
    mean, std = dist
    if std == 0:
        return mean
    # Normal distribution, truncated at 1s minimum
    val = rng.normal(mean, std)
    return max(1.0, val)


def run_single_replication(seed):
    """Run one replication of the simulation. Returns an event log DataFrame."""
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)

    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED

    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=cap)
                 for name, cap in RESOURCE_CAPACITIES.items()}

    events = []
    case_counter = [0]

    def record_event(case_id, variant, activity, resource,
                     case_arrival, queue_enter, start, end, state):
        events.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource,
            "case_arrival": case_arrival,
            "queue_enter": queue_enter,
            "time:timestamp": start,
            "operation_end_time": end,
            "lifecycle:state": state,
        })

    def do_step(env, case_id, variant, activity, resource, dist_key,
                case_arrival, failures_enabled):
        """Execute a single step: request resource, serve, record event.
        Handles failures (retry until success)."""
        while True:
            queue_enter = env.now
            req = resources[resource].request()
            yield env.timeout(0)  # ensure queue_enter is set
            yield req
            start = env.now
            dur = sample_service_time(dist_key, variant, rng)
            yield env.timeout(dur)
            end = env.now
            resources[resource].release(req)

            # Check for failure
            fail_rate = FAIL_RATES.get((activity, resource), 0.0)
            if failures_enabled and fail_rate > 0 and rng.random() < fail_rate:
                record_event(case_id, variant, activity, resource,
                             case_arrival, queue_enter, start, end, "failure")
                continue  # retry
            else:
                record_event(case_id, variant, activity, resource,
                             case_arrival, queue_enter, start, end, "success")
                return

    def bucket_task(env, case_id, variant, activity, resource, dist_key,
                    case_arrival):
        """Parallel bucket operation (store_empty_bucket or get_empty_bucket)."""
        yield from do_step(env, case_id, variant, activity, resource,
                           dist_key, case_arrival, failures_enabled)

    def case_process(env, case_id, variant, arrival_time):
        """Process a single case through its route."""
        case_arrival = arrival_time
        route = ROUTES[variant]

        # Find the index of the first vgr_2 transport (for store_empty_bucket trigger)
        # and the index of the second-to-last vgr_1 transport (for get_empty_bucket trigger)
        store_empty_idx = None
        get_empty_idx = None
        for i, (act, res, dk) in enumerate(route):
            if act == "/vgr/pick_up_and_transport" and res == "vgr_2" and store_empty_idx is None:
                store_empty_idx = i
            if act == "/vgr/pick_up_and_transport" and res == "vgr_1":
                get_empty_idx = i  # keep updating; will be the last vgr_1 before hbw_1 store

        # get_empty_bucket should be triggered before the last vgr_1 transport (hbw_1 platform -> hbw_1)
        # Find the index of the last vgr_1 transport
        last_vgr1_idx = None
        for i, (act, res, dk) in enumerate(route):
            if act == "/vgr/pick_up_and_transport" and res == "vgr_1":
                last_vgr1_idx = i
        # get_empty_bucket is triggered before the last vgr_1 transport
        get_empty_idx = last_vgr1_idx - 1 if last_vgr1_idx is not None else None

        # Spawn parallel bucket tasks
        if store_empty_idx is not None:
            # store_empty_bucket is triggered after the first vgr_2 transport completes
            # We'll handle this by spawning it after the vgr_2 step
            pass

        if get_empty_idx is not None:
            # get_empty_bucket is triggered before the last vgr_1 transport
            pass

        # Execute the route
        for i, (act, res, dk) in enumerate(route):
            yield from do_step(env, case_id, variant, act, res, dk,
                               case_arrival, failures_enabled)

            # After the first vgr_2 transport, spawn store_empty_bucket
            if i == store_empty_idx:
                env.process(bucket_task(env, case_id, variant,
                                        "/hbw/store_empty_bucket", "hbw_2",
                                        "hbw_store_empty", case_arrival))

            # Before the last vgr_1 transport, spawn get_empty_bucket
            if i == get_empty_idx:
                env.process(bucket_task(env, case_id, variant,
                                        "/hbw/get_empty_bucket", "hbw_1",
                                        "hbw_get_empty", case_arrival))

    # Generate cases
    def arrival_process(env):
        t = 0.0
        for i in range(len(BURST_TIMES)):
            variant = VARIANTS[i % len(VARIANTS)]
            case_id = f"case_{case_counter[0]}"
            case_counter[0] += 1
            env.process(case_process(env, case_id, variant, t / arrival_scale))
            if i < len(BURST_TIMES) - 1:
                t = BURST_TIMES[i + 1]
                yield env.timeout((t - BURST_TIMES[i]) / arrival_scale)

        # Steady-state arrivals
        t = BURST_TIMES[-1]
        while True:
            gap = rng.choice(STEADY_GAPS) / arrival_scale
            yield env.timeout(gap)
            t += gap * arrival_scale
            if t >= sim_time:
                break
            variant = VARIANTS[case_counter[0] % len(VARIANTS)]
            case_id = f"case_{case_counter[0]}"
            case_counter[0] += 1
            env.process(case_process(env, case_id, variant, t))

    env.process(arrival_process(env))
    env.run(until=sim_time)

    df = pd.DataFrame(events)
    if not df.empty:
        df = df.sort_values(["case_arrival", "time:timestamp"]).reset_index(drop=True)
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Events: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(f"Time range: {df['time:timestamp'].min():.1f} - {df['operation_end_time'].max():.1f}")
