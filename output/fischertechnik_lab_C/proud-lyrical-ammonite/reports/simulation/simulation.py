"""
Discrete-Event Simulation of a Manufacturing Workflow System
Based on event log analysis of data/event_log.csv
"""
import random
import numpy as np
import pandas as pd
import simpy

# ── Module-level knobs (read at call time) ──────────────────────────────────
RESOURCE_CAPACITIES = {
    "dm_2": 1, "hbw_1": 1, "hbw_2": 1, "hw_1": 1,
    "mm_1": 1, "mm_2": 1, "ov_1": 1, "ov_2": 1,
    "pm_1": 1, "sm_1": 1, "sm_2": 1, "vgr_1": 1,
    "vgr_2": 1, "wt_1": 1, "wt_2": 1,
}
SIMULATION_TIME = 5461.5
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ── Variant routing (main chain per variant) ────────────────────────────────
# Each entry: (activity, resource)
VARIANT_CHAINS = {
    "WF_101": [
        ("unload", "hbw_2"), ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"), ("burn", "ov_1"),
        ("temper", "ov_1"), ("pick_up_and_transport", "wt_1"),
        ("mill", "mm_1"), ("deburr", "mm_1"), ("sort", "sm_1"),
        ("pick_up_and_transport", "vgr_1"), ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_1"), ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_102": [
        ("unload", "hbw_2"), ("pick_up_and_transport", "vgr_2"),
        ("burn", "ov_2"), ("pick_up_and_transport", "wt_2"),
        ("drill", "mm_2"), ("transport", "sm_2"), ("lower", "dm_2"),
        ("pick_up_and_transport", "vgr_1"), ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_1"), ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_103": [
        ("unload", "hbw_2"), ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"), ("burn", "ov_1"),
        ("temper", "ov_1"), ("pick_up_and_transport", "wt_1"),
        ("mill", "mm_1"), ("deburr", "mm_1"), ("transport", "sm_1"),
        ("punch_recesses", "pm_1"), ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"), ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"), ("store", "hbw_1"),
    ],
    "WF_104": [
        ("unload", "hbw_2"), ("pick_up_and_transport", "vgr_2"),
        ("burn", "ov_2"), ("pick_up_and_transport", "wt_2"),
        ("sort", "sm_2"), ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"), ("pick_up_and_transport", "wt_1"),
        ("deburr", "mm_1"), ("transport", "sm_1"), ("punch_gill", "pm_1"),
        ("pick_up_and_transport", "vgr_1"), ("human_review", "hw_1"),
        ("pick_up_and_transport", "vgr_2"), ("burn", "ov_2"),
        ("pick_up_and_transport", "wt_2"), ("mill", "mm_2"),
        ("sort", "sm_2"), ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"), ("pick_up_and_transport", "vgr_1"),
        ("store", "hbw_1"),
    ],
    "WF_105": [
        ("unload", "hbw_2"), ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"), ("burn", "ov_1"),
        ("pick_up_and_transport", "wt_1"), ("deburr", "mm_1"),
        ("sort", "sm_1"), ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"), ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"), ("store", "hbw_1"),
    ],
    "WF_108": [
        ("unload", "hbw_2"), ("pick_up_and_transport", "vgr_2"),
        ("burn", "ov_2"), ("pick_up_and_transport", "wt_2"),
        ("drill", "mm_2"), ("deburr", "mm_2"), ("sort", "sm_2"),
        ("pick_up_and_transport", "vgr_2"), ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"), ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"), ("store", "hbw_1"),
    ],
    "WF_109": [
        ("unload", "hbw_2"), ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"), ("burn", "ov_1"),
        ("temper", "ov_1"), ("pick_up_and_transport", "wt_1"),
        ("mill", "mm_1"), ("deburr", "mm_1"), ("transport", "sm_1"),
        ("punch_ribbing", "pm_1"), ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"), ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"), ("store", "hbw_1"),
    ],
    "WF_1106": [
        ("unload", "hbw_2"), ("pick_up_and_transport", "vgr_2"),
        ("burn", "ov_2"), ("pick_up_and_transport", "wt_2"),
        ("transport_from_to", "mm_2"), ("transport", "sm_2"),
        ("drill", "dm_2"), ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"), ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"), ("store", "hbw_1"),
    ],
    "WF_1107": [
        ("unload", "hbw_2"), ("pick_up_and_transport", "vgr_2"),
        ("pick_up_and_transport", "vgr_1"), ("burn", "ov_1"),
        ("transport_from_to", "mm_1"), ("transport", "sm_1"),
        ("punch_gill", "pm_1"), ("pick_up_and_transport", "vgr_1"),
        ("human_review", "hw_1"), ("pick_up_and_transport", "vgr_1"),
        ("pick_up_and_transport", "vgr_1"), ("store", "hbw_1"),
    ],
}

# ── Side tasks (fire-and-forget, triggered at specific main-chain positions) ─
# (variant, trigger_activity_index, side_activity, side_resource)
SIDE_TASKS = {
    "WF_101": [(1, "store_empty_bucket", "hbw_2"), (10, "get_empty_bucket", "hbw_1")],
    "WF_102": [(1, "store_empty_bucket", "hbw_2"), (8, "get_empty_bucket", "hbw_1")],
    "WF_103": [(1, "store_empty_bucket", "hbw_2"), (10, "get_empty_bucket", "hbw_1")],
    "WF_104": [(2, "store_empty_bucket", "hbw_2"), (13, "get_empty_bucket", "hbw_1"),
               (14, "store_empty_bucket", "hbw_2")],
    "WF_105": [(1, "store_empty_bucket", "hbw_2"), (8, "get_empty_bucket", "hbw_1")],
    "WF_108": [(1, "store_empty_bucket", "hbw_2"), (8, "get_empty_bucket", "hbw_1")],
    "WF_109": [(1, "store_empty_bucket", "hbw_2"), (10, "get_empty_bucket", "hbw_1")],
    "WF_1106": [(1, "store_empty_bucket", "hbw_2"), (8, "get_empty_bucket", "hbw_1")],
    "WF_1107": [(1, "store_empty_bucket", "hbw_2"), (8, "get_empty_bucket", "hbw_1")],
}

# ── Service time parameters: (activity, resource) -> (mean, std) ────────────
# Fitted from empirical data; use max(std, 1.0) to avoid degenerate cases
SERVICE_PARAMS = {
    ("burn", "ov_1"): (28.7, 5.8),
    ("burn", "ov_2"): (34.2, 5.1),
    ("cylindrical_drill", "dm_2"): (44.1, 5.8),
    ("deburr", "mm_1"): (19.1, 13.9),
    ("deburr", "mm_2"): (15.5, 0.3),
    ("drill", "dm_2"): (27.9, 10.9),
    ("drill", "mm_2"): (14.9, 9.2),
    ("get_empty_bucket", "hbw_1"): (39.8, 4.6),
    ("human_review", "hw_1"): (42.5, 53.0),
    ("lower", "dm_2"): (14.9, 0.2),
    ("mill", "mm_1"): (6.4, 0.4),
    ("mill", "mm_2"): (15.9, 0.7),
    ("pick_up_and_transport", "vgr_1"): (39.7, 18.2),
    ("pick_up_and_transport", "vgr_2"): (42.7, 3.3),
    ("pick_up_and_transport", "wt_1"): (29.7, 0.8),
    ("pick_up_and_transport", "wt_2"): (33.6, 1.3),
    ("punch_gill", "pm_1"): (27.8, 1.9),
    ("punch_recesses", "pm_1"): (24.7, 0.1),
    ("punch_ribbing", "pm_1"): (24.4, 0.3),
    ("sort", "sm_1"): (13.8, 0.9),
    ("sort", "sm_2"): (12.8, 4.7),
    ("store", "hbw_1"): (38.6, 3.6),
    ("store_empty_bucket", "hbw_2"): (38.6, 3.6),
    ("temper", "ov_1"): (53.7, 2.7),
    ("transport", "sm_1"): (25.0, 13.2),
    ("transport", "sm_2"): (16.1, 0.5),
    ("transport_from_to", "mm_1"): (13.1, 1.0),
    ("transport_from_to", "mm_2"): (14.7, 2.3),
    ("unload", "hbw_2"): (37.8, 10.6),
}

# ── Failure rates per activity ──────────────────────────────────────────────
FAILURE_RATES = {
    "pick_up_and_transport": 0.0226,
    "unload": 0.0541,
}

# ── Arrival process parameters ──────────────────────────────────────────────
# Batch arrivals: inter-batch ~ Exp(mean=421), batch size ~ discrete
INTER_BATCH_MEAN = 421.5
BATCH_SIZE_DIST = {1: 0.333, 2: 0.250, 3: 0.083, 5: 0.250, 9: 0.083}
WITHIN_BATCH_SPREAD_MEAN = 4.1

# ── Variant mix (empirical) ─────────────────────────────────────────────────
VARIANT_MIX = {
    "WF_101": 4/37, "WF_102": 5/37, "WF_103": 5/37, "WF_104": 3/37,
    "WF_105": 4/37, "WF_108": 3/37, "WF_109": 3/37, "WF_1106": 6/37,
    "WF_1107": 4/37,
}


def _sample_service_time(rng, activity, resource):
    """Sample a service time from the fitted distribution."""
    key = (activity, resource)
    if key in SERVICE_PARAMS:
        mean, std = SERVICE_PARAMS[key]
        t = rng.gauss(mean, max(std, 0.5))
        return max(t, 1.0)  # minimum 1s
    # Fallback: 30s
    return 30.0


def _sample_failure(rng, activity):
    """Return True if the activity fails."""
    rate = FAILURE_RATES.get(activity, 0.0)
    return rng.random() < rate


def _sample_batch_size(rng):
    """Sample a batch size from the empirical distribution."""
    r = rng.random()
    cum = 0.0
    for size, prob in sorted(BATCH_SIZE_DIST.items()):
        cum += prob
        if r <= cum:
            return size
    return 1


def _sample_variant(rng):
    """Sample a variant from the empirical mix."""
    r = rng.random()
    cum = 0.0
    for variant, prob in VARIANT_MIX.items():
        cum += prob
        if r <= cum:
            return variant
    return "WF_101"


def run_single_replication(seed: int) -> pd.DataFrame:
    """Run one replication of the simulation and return an event log DataFrame."""
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)

    # Read knobs at call time
    sim_time = SIMULATION_TIME
    rate_scale = ARRIVAL_RATE_SCALE
    failures_on = FAILURES_ENABLED

    env = simpy.Environment()

    # Create resources
    resources = {name: simpy.Resource(env, capacity=cap)
                 for name, cap in RESOURCE_CAPACITIES.items()}

    # Event log storage
    events = []
    case_counter = [0]

    def _log(case_id, variant, activity, resource, case_arrival,
             queue_enter, start, end, state):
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

    def _process_activity(case_id, variant, activity, resource, case_arrival):
        """Process a single activity: queue, service, log."""
        res = resources[resource]
        queue_enter = env.now
        with res.request() as req:
            yield env.timeout(0)  # ensure queue_enter is set
            yield req
            start = env.now
            svc_time = _sample_service_time(rng, activity, resource)
            yield env.timeout(svc_time)
            end = env.now
            # Check for failure
            if failures_on and _sample_failure(rng, activity):
                state = "failure"
            else:
                state = "success"
            _log(case_id, variant, activity, resource, case_arrival,
                 queue_enter, start, end, state)
            return state

    def _side_task(case_id, variant, activity, resource, case_arrival):
        """Fire-and-forget side task."""
        yield from _process_activity(case_id, variant, activity, resource, case_arrival)

    def _process_case(case_id, variant, case_arrival):
        """Process the full main chain for a case."""
        chain = VARIANT_CHAINS[variant]
        side_tasks = SIDE_TASKS.get(variant, [])
        side_by_idx = {}
        for idx, act, res in side_tasks:
            side_by_idx.setdefault(idx, []).append((act, res))

        for i, (activity, resource) in enumerate(chain):
            # Trigger side tasks at this position
            if i in side_by_idx:
                for s_act, s_res in side_by_idx[i]:
                    env.process(_side_task(case_id, variant, s_act, s_res, case_arrival))

            state = yield from _process_activity(case_id, variant, activity, resource, case_arrival)
            if state == "failure":
                return  # terminal failure

    def _arrival_process():
        """Generate batch arrivals."""
        first = True
        while True:
            # Inter-batch time
            if not first:
                gap = rng.exponential(INTER_BATCH_MEAN / rate_scale)
                yield env.timeout(gap)
            first = False
            if env.now >= sim_time:
                break
            # Batch size
            n = _sample_batch_size(rng)
            # Within-batch arrivals
            for j in range(n):
                if j > 0:
                    spread = rng.exponential(WITHIN_BATCH_SPREAD_MEAN / max(n, 1))
                    yield env.timeout(spread)
                if env.now >= sim_time:
                    return
                case_counter[0] += 1
                cid = f"case_{case_counter[0]}"
                variant = _sample_variant(rng)
                env.process(_process_case(cid, variant, env.now))

    env.process(_arrival_process())
    env.run(until=sim_time)

    df = pd.DataFrame(events)
    if len(df) > 0:
        df = df.sort_values(["case_id", "time:timestamp"]).reset_index(drop=True)
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Events: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"States: {df['lifecycle:state'].value_counts().to_dict()}")
    print(f"Time range: {df['time:timestamp'].min():.1f} - {df['operation_end_time'].max():.1f}")
