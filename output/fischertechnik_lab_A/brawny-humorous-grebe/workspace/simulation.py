"""
Discrete-Event Simulation of a two-line manufacturing system.

Reproduces the behaviour observed in data/event_log.csv:
  - 9 product variants (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107)
  - Two production lines (line 1: *_1 resources, line 2: *_2 resources)
  - Cross-line routing for WF_104 (two-stage design)
  - Role-based VGR assignment (vgr_2 first transport, vgr_1 the rest)
  - Parallel hbwstore_empty_bucket / hbwget_empty_bucket (fire-and-forget)
  - Retryable failures (418/401)
  - Two-phase arrival: initial burst of 8, then steady-state
"""

import random
import numpy as np
import simpy
import pandas as pd

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time by run_single_replication)
# ---------------------------------------------------------------------------
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "ov_1": 1,  "ov_2": 1,
    "wt_1": 1,  "wt_2": 1,
    "mm_1": 1,  "mm_2": 1,
    "sm_1": 1,  "sm_2": 1,
    "pm_1": 1,
    "dm_2": 1,
    "hw_1": 1,
}

SIMULATION_TIME = 3200.0   # seconds (harness overrides)
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ---------------------------------------------------------------------------
# Routing per variant: list of (activity, resource)
# ---------------------------------------------------------------------------
ROUTING = {
    "WF_101": [
        ("hbwunload", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("hbwstore_empty_bucket", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("ovburn", "ov_1"),
        ("ovtemper", "ov_1"),
        ("mmmill", "mm_1"),
        ("mmdeburr", "mm_1"),
        ("smsort", "sm_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hwhuman_review", "hw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwget_empty_bucket", "hbw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwstore", "hbw_1"),
    ],
    "WF_102": [
        ("hbwunload", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("wtpick_up_and_transport", "wt_2"),
        ("mmdrill", "mm_2"),
        ("smtransport", "sm_2"),
        ("dmlower", "dm_2"),
        ("hbwstore_empty_bucket", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hwhuman_review", "hw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwget_empty_bucket", "hbw_1"),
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
        ("hbwstore", "hbw_1"),
    ],
    "WF_104": [
        ("vgrpick_up_and_transport", "vgr_2"),
        ("hbwstore_empty_bucket", "hbw_2"),
        ("ovburn", "ov_2"),
        ("wtpick_up_and_transport", "wt_2"),
        ("mmmill", "mm_2"),
        ("smsort", "sm_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("wtpick_up_and_transport", "wt_1"),
        ("mmdeburr", "mm_1"),
        ("smtransport", "sm_1"),
        ("pmpunch_gill", "pm_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hwhuman_review", "hw_1"),
        ("hbwget_empty_bucket", "hbw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwstore", "hbw_1"),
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
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwget_empty_bucket", "hbw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwstore", "hbw_1"),
    ],
    "WF_1106": [
        ("hbwunload", "hbw_2"),
        ("vgrpick_up_and_transport", "vgr_2"),
        ("ovburn", "ov_2"),
        ("wtpick_up_and_transport", "wt_2"),
        ("hbwget_empty_bucket", "hbw_1"),
        ("mmtransport_from_to", "mm_2"),
        ("smtransport", "sm_2"),
        ("dmcylindrical_drill", "dm_2"),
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
        ("wtpick_up_and_transport", "wt_1"),
        ("mmdrill", "mm_1"),
        ("smtransport", "sm_1"),
        ("pmpunch_ribbing", "pm_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hwhuman_review", "hw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwget_empty_bucket", "hbw_1"),
        ("vgrpick_up_and_transport", "vgr_1"),
        ("hbwstore", "hbw_1"),
    ],
}

VARIANTS = list(ROUTING.keys())

# ---------------------------------------------------------------------------
# Service-time parameters: (activity, resource) -> (mean, std, empirical)
# empirical = list of observed durations (used for resampling if not None)
# ---------------------------------------------------------------------------
_SERVICE = {
    ("hbwunload", "hbw_2"):                 (37.0, 10.7, None),
    ("vgrpick_up_and_transport", "vgr_2"):  (40.8, 3.6,  None),
    ("hbwstore_empty_bucket", "hbw_2"):     (41.1, 7.3,  None),
    ("vgrpick_up_and_transport", "vgr_1"):  (40.2, 16.0, None),
    ("ovburn", "ov_1"):                     (27.2, 5.3,  None),
    ("ovburn", "ov_2"):                     (34.8, 5.1,  None),
    ("ovtemper", "ov_1"):                   (51.5, 0.1,  None),
    ("wtpick_up_and_transport", "wt_1"):    (26.1, 0.2,  None),
    ("wtpick_up_and_transport", "wt_2"):    (29.1, 0.2,  None),
    ("mmmill", "mm_1"):                     (5.1,  0.1,  None),
    ("mmmill", "mm_2"):                     (14.4, 0.5,  None),
    ("mmdeburr", "mm_1"):                   (14.5, 0.4,  None),
    ("mmdeburr", "mm_2"):                   (14.2, 0.5,  None),
    ("mmdrill", "mm_1"):                    (20.9, 1.0,  None),
    ("mmdrill", "mm_2"):                    (12.3, 5.0,  None),
    ("smtransport", "sm_1"):                (19.9, 1.3,  None),
    ("smtransport", "sm_2"):                (14.5, 0.1,  None),
    ("smsort", "sm_1"):                     (11.7, 2.0,  None),
    ("smsort", "sm_2"):                     (11.0, 2.0,  None),  # outlier removed
    ("pmpunch_recesses", "pm_1"):           (23.6, 0.2,  None),
    ("pmpunch_ribbing", "pm_1"):            (27.4, 3.8,  None),
    ("pmpunch_gill", "pm_1"):               (27.5, 1.0,  None),
    ("hwhuman_review", "hw_1"):             (14.0, 18.5, None),
    ("hbwget_empty_bucket", "hbw_1"):       (37.1, 4.8,  None),
    ("hbwstore", "hbw_1"):                  (38.0, 3.2,  None),
    ("dmlower", "dm_2"):                    (14.0, 0.1,  None),
    ("dmcylindrical_drill", "dm_2"):        (24.0, 2.0,  None),
    ("mmtransport_from_to", "mm_2"):        (12.9, 0.3,  None),
}

# Activities that run in parallel (fire-and-forget, do not block main flow)
_PARALLEL_ACTIVITIES = {"hbwstore_empty_bucket", "hbwget_empty_bucket"}

# Per-attempt failure probability (calibrated to ~8 failures / ~192 attempts)
_FAILURE_PROB = 0.04

# Arrival parameters
_BURST_SIZE = 8
_BURST_GAP_MEAN = 1.0      # seconds between burst cases (near-simultaneous)
_STEADY_GAP_MEAN = 318.0   # seconds between steady-state cases


def _sample_service_time(rng, activity, resource):
    """Sample a service time for (activity, resource)."""
    key = (activity, resource)
    if key in _SERVICE:
        mean, std, empirical = _SERVICE[key]
        if empirical is not None:
            return float(rng.choice(empirical))
        # Normal distribution, clipped to positive
        val = rng.normal(mean, std)
        return max(0.1, val)
    # Fallback: 20s
    return 20.0


def _attempt_step(env, case_id, variant, arrival_time, activity, resource_name, resources, rng, rows):
    """A single attempt at a step. Returns 'success' or 'failure'."""
    res = resources[resource_name]
    q_enter = env.now
    req = res.request()
    yield req
    t_start = env.now
    dur = _sample_service_time(rng, activity, resource_name)
    yield env.timeout(dur)
    t_end = env.now
    res.release(req)

    if FAILURES_ENABLED and rng.random() < _FAILURE_PROB:
        state = "failure"
    else:
        state = "success"

    rows.append({
        "case_id": case_id,
        "variant": variant,
        "activity": activity,
        "resource": resource_name,
        "case_arrival": arrival_time,
        "queue_enter": q_enter,
        "time:timestamp": t_start,
        "operation_end_time": t_end,
        "lifecycle:state": state,
    })
    return state


def _run_case(env, case_id, variant, arrival_time, resources, rng, rows):
    """Process one case through its routing (flat generator)."""
    route = ROUTING[variant]
    for activity, resource_name in route:
        is_parallel = activity in _PARALLEL_ACTIVITIES
        if is_parallel:
            # Fire-and-forget: spawn as background process (no retry)
            env.process(_attempt_step(env, case_id, variant, arrival_time,
                                      activity, resource_name, resources, rng, rows))
        else:
            # Sequential: execute and retry on failure
            while True:
                state = yield env.process(_attempt_step(env, case_id, variant,
                                                        arrival_time, activity,
                                                        resource_name, resources, rng, rows))
                if state != "failure":
                    break


def _arrival_process(env, resources, rng, rows):
    """Generate case arrivals: burst of 8, then steady-state."""
    case_counter = 0
    
    def _next_case():
        nonlocal case_counter
        variant = rng.choice(VARIANTS)
        case_id = f"case_{case_counter}"
        case_counter += 1
        env.process(_run_case(env, case_id, variant, env.now, resources, rng, rows))
    
    # Burst phase
    for i in range(_BURST_SIZE):
        if i > 0:
            gap = rng.exponential(_BURST_GAP_MEAN) / ARRIVAL_RATE_SCALE
            yield env.timeout(gap)
        _next_case()
    
    # Steady-state phase
    while True:
        gap = rng.exponential(_STEADY_GAP_MEAN) / ARRIVAL_RATE_SCALE
        yield env.timeout(gap)
        _next_case()


def run_single_replication(seed: int) -> pd.DataFrame:
    """Run one replication of the simulation and return the event log."""
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    
    env = simpy.Environment()
    
    # Create resources
    resources = {name: simpy.Resource(env, capacity=cap) 
                 for name, cap in RESOURCE_CAPACITIES.items()}
    
    rows = []
    
    # Start arrival process
    env.process(_arrival_process(env, resources, rng, rows))
    
    # Run simulation
    env.run(until=sim_time)
    
    # Build DataFrame
    df = pd.DataFrame(rows)
    if df.empty:
        df = pd.DataFrame(columns=[
            "case_id", "variant", "activity", "resource",
            "case_arrival", "queue_enter", "time:timestamp",
            "operation_end_time", "lifecycle:state",
        ])
    
    # Sort by time
    df = df.sort_values(["time:timestamp", "case_id"]).reset_index(drop=True)
    
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Rows: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"Failures: {(df['lifecycle:state']=='failure').sum()}")
    print(f"Time range: {df['time:timestamp'].min():.1f} - {df['operation_end_time'].max():.1f}")
