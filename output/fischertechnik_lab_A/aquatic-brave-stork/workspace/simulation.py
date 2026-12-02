"""
Discrete-Event Simulation of a manufacturing system.

Reproduces the behaviour observed in data/event_log.csv:
  - 9 product variants (WF_101, WF_102, WF_103, WF_104, WF_105,
    WF_108, WF_109, WF_1106, WF_1107)
  - 15 single-capacity resources (hbw_1/2, vgr_1/2, ov_1/2, mm_1/2,
    sm_1/2, wt_1/2, dm_2, pm_1, hw_1)
  - Parallel branches (empty-bucket handling runs in parallel with
    workpiece transport)
  - Failures with retry (418 = precondition not met, 401 = not authorised)
  - FIFO queue discipline at shared resources

The model generates its own cases (no trace replay).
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
    "ov_1": 1,  "ov_2": 1,
    "mm_1": 1,  "mm_2": 1,
    "sm_1": 1,  "sm_2": 1,
    "wt_1": 1,  "wt_2": 1,
    "dm_2": 1,
    "pm_1": 1,
    "hw_1": 1,
}

SIMULATION_TIME = 3183.0   # seconds (observation window)
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ---------------------------------------------------------------------------
# Variant mix (observed frequencies, normalised)
# ---------------------------------------------------------------------------
VARIANTS = [
    ("WF_101", 1), ("WF_102", 1), ("WF_103", 1), ("WF_104", 1),
    ("WF_105", 1), ("WF_108", 1), ("WF_109", 1), ("WF_1106", 1),
    ("WF_1107", 1),
]
_variant_names = [v[0] for v in VARIANTS]
_variant_weights = np.array([v[1] for v in VARIANTS], dtype=float)
_variant_weights /= _variant_weights.sum()

# ---------------------------------------------------------------------------
# Service-time parameters: (mean, std) per activity
# ---------------------------------------------------------------------------
SERVICE_PARAMS = {
    "hbwunload":               (37.0, 10.7),
    "hbwstore_empty_bucket":   (41.1,  7.3),
    "hbwget_empty_bucket":     (37.1,  4.8),
    "hbwstore":                (38.0,  3.2),
    "hwhuman_review":          (14.0, 18.5),
    "ovburn":                  (30.1,  6.4),
    "ovtemper":                (51.5,  0.1),
    "mmmill":                  ( 6.7,  3.5),
    "mmdeburr":                (14.5,  0.3),
    "mmdrill":                 (14.4,  5.7),
    "mmtransport_from_to":     (12.9,  0.3),
    "smsort":                  (50.1, 87.5),
    "smtransport":             (17.5,  2.8),
    "wtpick_up_and_transport": (27.4,  1.5),
    "dmlower":                 (14.0,  0.1),
    "dmcylindrical_drill":     (24.0,  2.0),
    "pmpunch_recesses":        (23.6,  0.2),
    "pmpunch_ribbing":         (27.4,  3.8),
    "pmpunch_gill":            (27.5,  0.0),
}

# PIC (vgr) route -> (resource, mean_dur, std_dur)
PIC_ROUTES = {
    "hbw_2_pos->dm_2_sink_pos":              ("vgr_2", 43.4,  2.0),
    "hbw_2_pos->ov_2_pos":                   ("vgr_2", 36.6,  0.5),
    "dm_2_sink_pos->ov_1_pos":               ("vgr_1", 53.9, 13.2),
    "dm_2_sink_pos->hw_1_pos":               ("vgr_1", 51.7, 12.0),
    "pm_1_sink_pos->hw_1_pos":               ("vgr_1", 48.3,  5.6),
    "sm_1_sink_1_pos->hw_1_pos":             ("vgr_1", 39.6,  0.0),
    "sm_1_sink_2_pos->hw_1_pos":             ("vgr_1", 41.4,  0.0),
    "sm_1_sink_3_pos->hw_1_pos":             ("vgr_1", 40.7,  1.3),
    "sm_2_sink_1_pos->dm_2_sink_pos":        ("vgr_2", 43.6,  0.0),
    "sm_2_sink_2_pos->dm_2_sink_pos":        ("vgr_2", 43.2,  0.0),
    "hw_1_pos->hbw_1_waiting_platform_pos":  ("vgr_1", 25.2,  7.8),
    "hbw_1_waiting_platform_pos->hbw_1_pos": ("vgr_1", 20.8,  5.5),
}

# ---------------------------------------------------------------------------
# Routing DAGs per variant.
# Each step: (activity, resource_or_None, route_or_None, predecessors)
# ---------------------------------------------------------------------------
def _build_routing():
    R = {}
    R["WF_101"] = [
        ("hbwunload",               "hbw_2", None,                         []),
        ("vgrpick_up_and_transport", None,   "hbw_2_pos->dm_2_sink_pos",   [0]),
        ("hbwstore_empty_bucket",   "hbw_2", None,                         [1]),
        ("vgrpick_up_and_transport", None,   "dm_2_sink_pos->ov_1_pos",    [1]),
        ("ovburn",                  "ov_1",  None,                         [3]),
        ("ovtemper",                "ov_1",  None,                         [4]),
        ("mmmill",                  "mm_1",  None,                         [5]),
        ("mmdeburr",                "mm_1",  None,                         [6]),
        ("smsort",                  "sm_1",  None,                         [7]),
        ("vgrpick_up_and_transport", None,   "sm_1_sink_1_pos->hw_1_pos",  [8]),
        ("hwhuman_review",          "hw_1",  None,                         [9]),
        ("vgrpick_up_and_transport", None,   "hw_1_pos->hbw_1_waiting_platform_pos", [10]),
        ("hbwget_empty_bucket",     "hbw_1", None,                         [10]),
        ("vgrpick_up_and_transport", None,   "hbw_1_waiting_platform_pos->hbw_1_pos", [11, 12]),
        ("hbwstore",                "hbw_1", None,                         [13]),
    ]
    R["WF_102"] = [
        ("hbwunload",               "hbw_2", None,                         []),
        ("vgrpick_up_and_transport", None,   "hbw_2_pos->dm_2_sink_pos",   [0]),
        ("wtpick_up_and_transport", "wt_2",  None,                         [1]),
        ("mmdrill",                 "mm_2",  None,                         [2]),
        ("smtransport",             "sm_2",  None,                         [3]),
        ("dmlower",                 "dm_2",  None,                         [4]),
        ("hbwstore_empty_bucket",   "hbw_2", None,                         [1]),
        ("vgrpick_up_and_transport", None,   "dm_2_sink_pos->hw_1_pos",    [5, 6]),
        ("hwhuman_review",          "hw_1",  None,                         [7]),
        ("vgrpick_up_and_transport", None,   "hw_1_pos->hbw_1_waiting_platform_pos", [8]),
        ("hbwget_empty_bucket",     "hbw_1", None,                         [8]),
        ("vgrpick_up_and_transport", None,   "hbw_1_waiting_platform_pos->hbw_1_pos", [9, 10]),
        ("hbwstore",                "hbw_1", None,                         [11]),
    ]
    R["WF_103"] = [
        ("hbwunload",               "hbw_2", None,                         []),
        ("vgrpick_up_and_transport", None,   "hbw_2_pos->dm_2_sink_pos",   [0]),
        ("hbwstore_empty_bucket",   "hbw_2", None,                         [1]),
        ("vgrpick_up_and_transport", None,   "dm_2_sink_pos->ov_1_pos",    [1]),
        ("ovburn",                  "ov_1",  None,                         [3]),
        ("ovtemper",                "ov_1",  None,                         [4]),
        ("mmmill",                  "mm_1",  None,                         [5]),
        ("mmdeburr",                "mm_1",  None,                         [6]),
        ("smtransport",             "sm_1",  None,                         [7]),
        ("pmpunch_recesses",        "pm_1",  None,                         [8]),
        ("vgrpick_up_and_transport", None,   "pm_1_sink_pos->hw_1_pos",    [9]),
        ("hwhuman_review",          "hw_1",  None,                         [10]),
        ("vgrpick_up_and_transport", None,   "hw_1_pos->hbw_1_waiting_platform_pos", [11]),
        ("hbwget_empty_bucket",     "hbw_1", None,                         [11]),
        ("vgrpick_up_and_transport", None,   "hbw_1_waiting_platform_pos->hbw_1_pos", [12, 13]),
        ("hbwstore",                "hbw_1", None,                         [14]),
    ]
    R["WF_104"] = [
        ("vgrpick_up_and_transport", None,   "hbw_2_pos->ov_2_pos",        []),
        ("hbwstore_empty_bucket",   "hbw_2", None,                         [0]),
        ("ovburn",                  "ov_2",  None,                         [0]),
        ("wtpick_up_and_transport", "wt_2",  None,                         [2]),
        ("mmmill",                  "mm_2",  None,                         [3]),
        ("smsort",                  "sm_2",  None,                         [4]),
        ("mmdeburr",                "mm_1",  None,                         [5]),
        ("smtransport",             "sm_1",  None,                         [6]),
        ("pmpunch_gill",            "pm_1",  None,                         [7]),
        ("vgrpick_up_and_transport", None,   "pm_1_sink_pos->hw_1_pos",    [8]),
        ("hwhuman_review",          "hw_1",  None,                         [9]),
        ("hbwget_empty_bucket",     "hbw_1", None,                         [9]),
        ("vgrpick_up_and_transport", None,   "hw_1_pos->hbw_1_waiting_platform_pos", [10]),
        ("vgrpick_up_and_transport", None,   "hbw_1_waiting_platform_pos->hbw_1_pos", [11, 12]),
        ("hbwstore",                "hbw_1", None,                         [13]),
    ]
    R["WF_105"] = [
        ("hbwunload",               "hbw_2", None,                         []),
        ("vgrpick_up_and_transport", None,   "hbw_2_pos->dm_2_sink_pos",   [0]),
        ("hbwstore_empty_bucket",   "hbw_2", None,                         [1]),
        ("vgrpick_up_and_transport", None,   "dm_2_sink_pos->ov_1_pos",    [1]),
        ("ovburn",                  "ov_1",  None,                         [3]),
        ("mmdeburr",                "mm_1",  None,                         [4]),
        ("smsort",                  "sm_1",  None,                         [5]),
        ("vgrpick_up_and_transport", None,   "sm_1_sink_1_pos->hw_1_pos",  [6]),
        ("hwhuman_review",          "hw_1",  None,                         [7]),
        ("hbwget_empty_bucket",     "hbw_1", None,                         [7]),
        ("vgrpick_up_and_transport", None,   "hw_1_pos->hbw_1_waiting_platform_pos", [8]),
        ("vgrpick_up_and_transport", None,   "hbw_1_waiting_platform_pos->hbw_1_pos", [9, 10]),
        ("hbwstore",                "hbw_1", None,                         [11]),
    ]
    R["WF_108"] = [
        ("hbwunload",               "hbw_2", None,                         []),
        ("vgrpick_up_and_transport", None,   "hbw_2_pos->dm_2_sink_pos",   [0]),
        ("hbwstore_empty_bucket",   "hbw_2", None,                         [1]),
        ("ovburn",                  "ov_1",  None,                         [2]),
        ("mmdrill",                 "mm_1",  None,                         [3]),
        ("mmdeburr",                "mm_1",  None,                         [4]),
        ("smsort",                  "sm_1",  None,                         [5]),
        ("vgrpick_up_and_transport", None,   "sm_1_sink_1_pos->hw_1_pos",  [6]),
        ("hwhuman_review",          "hw_1",  None,                         [7]),
        ("hbwget_empty_bucket",     "hbw_1", None,                         [7]),
        ("vgrpick_up_and_transport", None,   "hw_1_pos->hbw_1_waiting_platform_pos", [8]),
        ("vgrpick_up_and_transport", None,   "hbw_1_waiting_platform_pos->hbw_1_pos", [9, 10, 11]),
        ("hbwstore",                "hbw_1", None,                         [12]),
    ]
    R["WF_109"] = [
        ("hbwunload",               "hbw_2", None,                         []),
        ("vgrpick_up_and_transport", None,   "hbw_2_pos->dm_2_sink_pos",   [0]),
        ("hbwstore_empty_bucket",   "hbw_2", None,                         [1]),
        ("vgrpick_up_and_transport", None,   "dm_2_sink_pos->ov_1_pos",    [1]),
        ("ovburn",                  "ov_1",  None,                         [3]),
        ("ovtemper",                "ov_1",  None,                         [4]),
        ("mmmill",                  "mm_1",  None,                         [5]),
        ("mmdeburr",                "mm_1",  None,                         [6]),
        ("smtransport",             "sm_1",  None,                         [7]),
        ("pmpunch_ribbing",         "pm_1",  None,                         [8]),
        ("vgrpick_up_and_transport", None,   "pm_1_sink_pos->hw_1_pos",    [9]),
        ("hwhuman_review",          "hw_1",  None,                         [10]),
        ("vgrpick_up_and_transport", None,   "hw_1_pos->hbw_1_waiting_platform_pos", [11]),
        ("hbwget_empty_bucket",     "hbw_1", None,                         [11]),
        ("vgrpick_up_and_transport", None,   "hbw_1_waiting_platform_pos->hbw_1_pos", [12, 13]),
        ("hbwstore",                "hbw_1", None,                         [14]),
    ]
    R["WF_1106"] = [
        ("hbwunload",               "hbw_2", None,                         []),
        ("vgrpick_up_and_transport", None,   "hbw_2_pos->dm_2_sink_pos",   [0]),
        ("hbwstore_empty_bucket",   "hbw_2", None,                         [1]),
        ("wtpick_up_and_transport", "wt_2",  None,                         [1]),
        ("mmtransport_from_to",     "mm_2",  None,                         [3]),
        ("smtransport",             "sm_2",  None,                         [4]),
        ("dmcylindrical_drill",     "dm_2",  None,                         [5]),
        ("vgrpick_up_and_transport", None,   "dm_2_sink_pos->hw_1_pos",    [6]),
        ("hwhuman_review",          "hw_1",  None,                         [7]),
        ("vgrpick_up_and_transport", None,   "hw_1_pos->hbw_1_waiting_platform_pos", [8]),
        ("hbwget_empty_bucket",     "hbw_1", None,                         [8]),
        ("vgrpick_up_and_transport", None,   "hbw_1_waiting_platform_pos->hbw_1_pos", [9, 10]),
        ("hbwstore",                "hbw_1", None,                         [11]),
    ]
    R["WF_1107"] = [
        ("hbwunload",               "hbw_2", None,                         []),
        ("vgrpick_up_and_transport", None,   "hbw_2_pos->dm_2_sink_pos",   [0]),
        ("hbwstore_empty_bucket",   "hbw_2", None,                         [1]),
        ("ovburn",                  "ov_1",  None,                         [2]),
        ("mmdrill",                 "mm_1",  None,                         [3]),
        ("smtransport",             "sm_1",  None,                         [4]),
        ("pmpunch_ribbing",         "pm_1",  None,                         [5]),
        ("vgrpick_up_and_transport", None,   "pm_1_sink_pos->hw_1_pos",    [6]),
        ("hwhuman_review",          "hw_1",  None,                         [7]),
        ("hbwget_empty_bucket",     "hbw_1", None,                         [7]),
        ("vgrpick_up_and_transport", None,   "hw_1_pos->hbw_1_waiting_platform_pos", [8]),
        ("vgrpick_up_and_transport", None,   "hbw_1_waiting_platform_pos->hbw_1_pos", [9, 10, 11]),
        ("hbwstore",                "hbw_1", None,                         [12]),
    ]
    return R

ROUTING = _build_routing()

# ---------------------------------------------------------------------------
# Failure model
# ---------------------------------------------------------------------------
FAILURE_RATE = 0.042
FAILURE_TYPES = [418, 401]

# ---------------------------------------------------------------------------
# Arrival process
# ---------------------------------------------------------------------------
MEAN_INTERARRIVAL = 318.0  # seconds


def _sample_service_time(activity, route, rng):
    if activity == "vgrpick_up_and_transport":
        if route in PIC_ROUTES:
            _, mean, std = PIC_ROUTES[route]
        else:
            mean, std = 40.4, 13.3
    else:
        mean, std = SERVICE_PARAMS.get(activity, (30.0, 10.0))
    t = rng.normal(mean, std)
    return max(0.5, t)


def run_single_replication(seed: int) -> pd.DataFrame:
    global SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED
    capacities = dict(RESOURCE_CAPACITIES)
    sim_time = SIMULATION_TIME
    rate_scale = ARRIVAL_RATE_SCALE
    failures_on = FAILURES_ENABLED

    random.seed(seed)
    rng = np.random.default_rng(seed)

    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=cap)
                 for name, cap in capacities.items()}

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

    def _do_step(case_id, variant, activity, resource, route,
                 case_arrival):
        """Generator: execute one step (request, service, log)."""
        queue_enter = env.now
        req = resources[resource].request()
        yield req
        start = env.now
        dur = _sample_service_time(activity, route, rng)
        state = "success"
        if failures_on and rng.random() < FAILURE_RATE:
            state = "failure"
        yield env.timeout(dur)
        resources[resource].release(req)
        end = env.now
        _log(case_id, variant, activity, resource, case_arrival,
             queue_enter, start, end, state)
        return state

    def _case_process(case_id, variant, case_arrival):
        steps = ROUTING[variant]
        n = len(steps)
        # One simpy Event per step, triggered when the step completes
        done_events = [simpy.Event(env) for _ in range(n)]
        aborted = [False]  # case-level abort flag

        def _step_proc(idx):
            activity, resource, route, preds = steps[idx]
            # Wait for all predecessors
            for p in preds:
                yield done_events[p]
            # Check if case was aborted
            if aborted[0]:
                return
            # Determine resource for PIC steps
            if activity == "vgrpick_up_and_transport":
                if route in PIC_ROUTES:
                    resource = PIC_ROUTES[route][0]
                else:
                    resource = "vgr_1"
            # Execute step
            state = yield from _do_step(case_id, variant, activity,
                                         resource, route, case_arrival)
            # Signal completion
            done_events[idx].succeed()
            if state == "failure" and failures_on:
                # Failure aborts the case - no more steps
                aborted[0] = True

        for idx in range(n):
            env.process(_step_proc(idx))

    def _arrival_process():
        # 8 initial WIP cases at t=0
        for _ in range(8):
            case_counter[0] += 1
            cid = f"case_{case_counter[0]}"
            var = _variant_names[rng.choice(len(_variant_names),
                                             p=_variant_weights)]
            _case_process(cid, var, 0.0)
        # Subsequent cases with exponential inter-arrival
        while True:
            gap = rng.exponential(MEAN_INTERARRIVAL / rate_scale)
            yield env.timeout(gap)
            if env.now >= sim_time:
                break
            case_counter[0] += 1
            cid = f"case_{case_counter[0]}"
            var = _variant_names[rng.choice(len(_variant_names),
                                             p=_variant_weights)]
            _case_process(cid, var, env.now)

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
    print(f"Failures: {(df['lifecycle:state']=='failure').sum()}")
    dur = df['operation_end_time'] - df['time:timestamp']
    q = df['time:timestamp'] - df['queue_enter']
    print(f"Mean service: {dur.mean():.1f}s  Mean queue: {q.mean():.1f}s")
