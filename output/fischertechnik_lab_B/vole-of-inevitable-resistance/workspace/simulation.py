"""
Discrete-Event Simulation of a two-line manufacturing system.

Reproduces the event log in data/event_log.csv:
  - 15 single-capacity resources (2 production lines + shared transport/bucket/human-review)
  - 9 product variants (WF_101..WF_1107) with variant-specific routing
  - Parallel phases (AND-join): e.g. store_empty_bucket runs in parallel with the first line step
  - Optional back-end storage after human_review (~47%)
  - Failures (~2% per attempt) with retry on the same resource after a short delay
  - Batchy case arrivals (batches of ~3-9 cases, inter-batch gaps ~450 s)
"""

import random
import numpy as np
import pandas as pd
import simpy

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time by run_single_replication)
# ---------------------------------------------------------------------------
RESOURCE_CAPACITIES: dict[str, int] = {
    "ov_1": 1, "ov_2": 1,
    "wt_1": 1, "wt_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "pm_1": 1,
    "dm_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "hbw_1": 1, "hbw_2": 1,
    "hw_1": 1,
}

SIMULATION_TIME: float = 5943.0   # seconds (observation window)
ARRIVAL_RATE_SCALE: float = 1.0
FAILURES_ENABLED: bool = True

# ---------------------------------------------------------------------------
# Variant mix (observed counts / 38)
# ---------------------------------------------------------------------------
VARIANT_NAMES = ["WF_101","WF_102","WF_103","WF_104","WF_105",
                 "WF_108","WF_109","WF_1106","WF_1107"]
VARIANT_COUNTS = [6, 5, 5, 5, 4, 3, 4, 4, 2]
VARIANT_PROBS = [c / sum(VARIANT_COUNTS) for c in VARIANT_COUNTS]

# ---------------------------------------------------------------------------
# Routing: list of phases per variant.
# Each phase is a list of (activity, resource) tuples executed in parallel
# (AND-join: next phase starts only after ALL steps in the phase complete).
# ---------------------------------------------------------------------------
# Common front-end (all variants):
#   Phase 0: unload@hbw_2
#   Phase 1: pick_up_and_transport@vgr_2
#   Phase 2: (line-specific first step) ∥ store_empty_bucket@hbw_2
#
# Line 1 (WF_101, WF_103, WF_105, WF_109, WF_1107):
#   Phase 2 first step: pick_up_and_transport@vgr_1
#
# Line 2 (WF_102, WF_104, WF_108, WF_1106):
#   Phase 2 first step: burn@ov_2
#
# Common back-end (optional, ~47%):
#   Phase N:   pick_up_and_transport@vgr_1 ∥ get_empty_bucket@hbw_1
#   Phase N+1: pick_up_and_transport@vgr_1
#   Phase N+2: store@hbw_1

def _routing(variant: str) -> list[list[tuple[str, str]]]:
    """Return the list of phases for a given variant (without optional storage)."""
    if variant == "WF_101":
        return [
            [("unload", "hbw_2")],
            [("pick_up_and_transport", "vgr_2")],
            [("pick_up_and_transport", "vgr_1"), ("store_empty_bucket", "hbw_2")],
            [("burn", "ov_1")],
            [("temper", "ov_1")],
            [("pick_up_and_transport", "wt_1")],
            [("mill", "mm_1")],
            [("deburr", "mm_1")],
            [("sort", "sm_1")],
            [("pick_up_and_transport", "vgr_1")],
            [("human_review", "hw_1")],
        ]
    elif variant == "WF_102":
        return [
            [("unload", "hbw_2")],
            [("pick_up_and_transport", "vgr_2")],
            [("burn", "ov_2"), ("store_empty_bucket", "hbw_2")],
            [("pick_up_and_transport", "wt_2")],
            [("drill", "mm_2")],
            [("transport", "sm_2")],
            [("lower", "dm_2")],
            [("pick_up_and_transport", "vgr_1")],
            [("human_review", "hw_1")],
        ]
    elif variant == "WF_103":
        return [
            [("unload", "hbw_2")],
            [("pick_up_and_transport", "vgr_2")],
            [("pick_up_and_transport", "vgr_1"), ("store_empty_bucket", "hbw_2")],
            [("burn", "ov_1")],
            [("temper", "ov_1")],
            [("pick_up_and_transport", "wt_1")],
            [("mill", "mm_1")],
            [("deburr", "mm_1")],
            [("transport", "sm_1")],
            [("punch_recesses", "pm_1")],
            [("pick_up_and_transport", "vgr_1")],
            [("human_review", "hw_1")],
        ]
    elif variant == "WF_104":
        return [
            [("unload", "hbw_2")],
            [("pick_up_and_transport", "vgr_2")],
            [("burn", "ov_2"), ("store_empty_bucket", "hbw_2")],
            [("pick_up_and_transport", "wt_2")],
            [("mill", "mm_2")],
            [("sort", "sm_2")],
            [("pick_up_and_transport", "vgr_2")],
            [("pick_up_and_transport", "vgr_1")],
            [("pick_up_and_transport", "wt_1")],
            [("deburr", "mm_1")],
            [("transport", "sm_1")],
            [("punch_gill", "pm_1")],
            [("pick_up_and_transport", "vgr_1")],
            [("human_review", "hw_1")],
        ]
    elif variant == "WF_105":
        return [
            [("unload", "hbw_2")],
            [("pick_up_and_transport", "vgr_2")],
            [("pick_up_and_transport", "vgr_1"), ("store_empty_bucket", "hbw_2")],
            [("burn", "ov_1")],
            [("pick_up_and_transport", "wt_1")],
            [("deburr", "mm_1")],
            [("sort", "sm_1")],
            [("pick_up_and_transport", "vgr_1")],
            [("human_review", "hw_1")],
        ]
    elif variant == "WF_108":
        return [
            [("unload", "hbw_2")],
            [("pick_up_and_transport", "vgr_2")],
            [("burn", "ov_2"), ("store_empty_bucket", "hbw_2")],
            [("pick_up_and_transport", "wt_2")],
            [("drill", "mm_2")],
            [("deburr", "mm_2")],
            [("sort", "sm_2")],
            [("pick_up_and_transport", "vgr_2")],
            [("pick_up_and_transport", "vgr_1")],
            [("human_review", "hw_1")],
        ]
    elif variant == "WF_109":
        return [
            [("unload", "hbw_2")],
            [("pick_up_and_transport", "vgr_2")],
            [("pick_up_and_transport", "vgr_1"), ("store_empty_bucket", "hbw_2")],
            [("burn", "ov_1")],
            [("temper", "ov_1")],
            [("pick_up_and_transport", "wt_1")],
            [("mill", "mm_1")],
            [("deburr", "mm_1")],
            [("transport", "sm_1")],
            [("punch_ribbing", "pm_1")],
            [("pick_up_and_transport", "vgr_1")],
            [("human_review", "hw_1")],
        ]
    elif variant == "WF_1106":
        return [
            [("unload", "hbw_2")],
            [("pick_up_and_transport", "vgr_2")],
            [("burn", "ov_2"), ("store_empty_bucket", "hbw_2")],
            [("pick_up_and_transport", "wt_2")],
            [("mill", "mm_2")],
            [("transport", "sm_2")],
            [("cylindrical_drill", "dm_2")],
            [("pick_up_and_transport", "vgr_1")],
            [("human_review", "hw_1")],
        ]
    elif variant == "WF_1107":
        return [
            [("unload", "hbw_2")],
            [("pick_up_and_transport", "vgr_2")],
            [("pick_up_and_transport", "vgr_1"), ("store_empty_bucket", "hbw_2")],
            [("burn", "ov_1")],
            [("pick_up_and_transport", "wt_1")],
            [("transport_from_to", "mm_1")],
            [("transport", "sm_1")],
            [("punch_ribbing", "pm_1")],
            [("pick_up_and_transport", "vgr_1")],
            [("human_review", "hw_1")],
        ]
    else:
        raise ValueError(f"Unknown variant: {variant}")

# Optional back-end storage phases (appended after human_review with prob ~0.47)
STORAGE_PHASES = [
    [("pick_up_and_transport", "vgr_1"), ("get_empty_bucket", "hbw_1")],
    [("pick_up_and_transport", "vgr_1")],
    [("store", "hbw_1")],
]
STORAGE_PROB = 0.47

# ---------------------------------------------------------------------------
# Service-time parameters: (activity, resource) -> (mean, std)
# Derived from empirical distributions in the event log.
# For low-sample combos, pooled within resource class.
# ---------------------------------------------------------------------------
SERVICE_TIMES = {
    # hbw_2 (front-end bucket handling)
    ("unload", "hbw_2"):            (37.8, 10.5),
    ("store_empty_bucket", "hbw_2"): (36.9, 5.8),
    # hbw_1 (back-end bucket handling)
    ("get_empty_bucket", "hbw_1"):  (39.4, 4.9),
    ("store", "hbw_1"):             (37.7, 2.7),
    # vgr (transport)
    ("pick_up_and_transport", "vgr_1"): (45.0, 12.0),
    ("pick_up_and_transport", "vgr_2"): (45.0, 12.0),
    # ov (oven)
    ("burn", "ov_1"):               (26.0, 8.0),
    ("temper", "ov_1"):             (52.0, 15.0),
    ("burn", "ov_2"):               (26.0, 8.0),
    # wt (work table / loading)
    ("pick_up_and_transport", "wt_1"): (25.0, 8.0),
    ("pick_up_and_transport", "wt_2"): (25.0, 8.0),
    # mm (machining)
    ("mill", "mm_1"):               (5.8, 2.2),
    ("deburr", "mm_1"):             (14.4, 0.7),
    ("transport_from_to", "mm_1"):  (23.0, 5.0),
    ("mill", "mm_2"):               (14.4, 0.2),
    ("drill", "mm_2"):              (11.1, 5.1),
    ("deburr", "mm_2"):             (14.3, 0.1),
    ("transport_from_to", "mm_2"):  (12.0, 0.2),
    # sm (sorting)
    ("sort", "sm_1"):               (15.0, 5.0),
    ("transport", "sm_1"):          (15.0, 5.0),
    ("sort", "sm_2"):               (15.0, 5.0),
    ("transport", "sm_2"):          (15.0, 5.0),
    # pm (punching)
    ("punch_recesses", "pm_1"):     (20.0, 5.0),
    ("punch_gill", "pm_1"):         (20.0, 5.0),
    ("punch_ribbing", "pm_1"):      (20.0, 5.0),
    # dm (drilling / lower)
    ("lower", "dm_2"):              (13.9, 0.1),
    ("cylindrical_drill", "dm_2"):  (30.8, 2.3),
    # hw (human review)
    ("human_review", "hw_1"):       (16.7, 27.5),
}

# Fallback for unseen (activity, resource) pairs
DEFAULT_SERVICE = (20.0, 5.0)

# ---------------------------------------------------------------------------
# Failure parameters
# ---------------------------------------------------------------------------
FAILURE_PROB = 0.02          # ~2% per attempt (9/461)
RETRY_DELAY_MEAN = 50.0      # seconds (exponential)

# ---------------------------------------------------------------------------
# Arrival process parameters (batch-based)
# ---------------------------------------------------------------------------
INTERBATCH_GAP_MEAN = 458.0   # seconds (exponential)
BATCH_SIZE_MEAN = 3.2         # Poisson mean (38 cases / ~12 batches)
WITHINBATCH_GAP_MEAN = 5.9    # seconds (exponential)
FIRST_BATCH_DELAY = 0.0       # first batch arrives at t=0


def _sample_service_time(activity: str, resource: str, rng: np.random.Generator) -> float:
    """Sample a service time from the empirical distribution."""
    key = (activity, resource)
    if key in SERVICE_TIMES:
        mean, std = SERVICE_TIMES[key]
    else:
        mean, std = DEFAULT_SERVICE
    # Clamp to positive
    val = rng.normal(mean, std)
    return max(0.5, val)


def _run_step(env, case_id, variant, activity, resource, resources,
              rows, case_arrival, failures_enabled, rng):
    """
    Run a single step (activity on resource) with possible failure/retry.
    Appends row(s) to `rows`.
    """
    while True:
        qe = env.now  # queue enter time
        req = resources[resource].request()
        yield req
        start = env.now  # service start
        dur = _sample_service_time(activity, resource, rng)
        yield env.timeout(dur)
        end = env.now  # service end
        resources[resource].release(req)

        failed = failures_enabled and (rng.random() < FAILURE_PROB)
        state = "failure" if failed else "success"
        rows.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource,
            "case_arrival": case_arrival,
            "queue_enter": qe,
            "time:timestamp": start,
            "operation_end_time": end,
            "lifecycle:state": state,
        })
        if failed:
            # Retry after a delay
            delay = rng.exponential(RETRY_DELAY_MEAN)
            yield env.timeout(delay)
        else:
            break


def _run_phase(env, case_id, variant, steps, resources,
               rows, case_arrival, failures_enabled, rng):
    """
    Run a phase (list of parallel steps) with AND-join semantics.
    All steps in the phase must complete before the phase is done.
    """
    n = len(steps)
    if n == 1:
        # Single step: run directly
        yield from _run_step(env, case_id, variant, steps[0][0], steps[0][1],
                             resources, rows, case_arrival, failures_enabled, rng)
        return

    # Multiple steps: run in parallel, wait for all
    done = [0]
    barrier = env.event()

    def _step_proc(activity, resource):
        yield from _run_step(env, case_id, variant, activity, resource,
                             resources, rows, case_arrival, failures_enabled, rng)
        done[0] += 1
        if done[0] == n:
            barrier.succeed()

    for activity, resource in steps:
        env.process(_step_proc(activity, resource))
    yield barrier


def _run_case(env, case_id, variant, resources, rows, case_arrival,
              failures_enabled, rng):
    """Run the full lifecycle of one case."""
    phases = _routing(variant)

    # Optionally append back-end storage phases
    if rng.random() < STORAGE_PROB:
        phases = phases + STORAGE_PHASES

    for phase in phases:
        yield from _run_phase(env, case_id, variant, phase, resources,
                              rows, case_arrival, failures_enabled, rng)


def _arrival_process(env, resources, rows, rng, sim_time,
                     arrival_rate_scale, failures_enabled):
    """Generate cases in batches and run them."""
    case_counter = [0]

    def _next_case():
        case_counter[0] += 1
        return f"case_{case_counter[0]}"

    t = FIRST_BATCH_DELAY
    while True:
        # Inter-batch gap (skip for first batch)
        if case_counter[0] > 0:
            gap = rng.exponential(INTERBATCH_GAP_MEAN / arrival_rate_scale)
            t += gap
            if t >= sim_time:
                break

        # Batch size
        batch_size = max(1, rng.poisson(BATCH_SIZE_MEAN))

        # Generate cases in this batch
        for i in range(batch_size):
            if t >= sim_time:
                break
            case_id = _next_case()
            variant = rng.choice(VARIANT_NAMES, p=VARIANT_PROBS)
            env.process(_run_case(env, case_id, variant, resources, rows,
                                  t, failures_enabled, rng))
            # Within-batch gap (skip for last case in batch)
            if i < batch_size - 1:
                t += rng.exponential(WITHINBATCH_GAP_MEAN / arrival_rate_scale)


def run_single_replication(seed: int) -> pd.DataFrame:
    """
    Run one replication of the simulation and return the event log.
    """
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_rate_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    capacities = RESOURCE_CAPACITIES

    # Seed RNGs
    random.seed(seed)
    rng = np.random.default_rng(seed)

    # Create environment and resources
    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=cap)
                 for name, cap in capacities.items()}

    # Collect event rows
    rows = []

    # Start arrival process
    env.process(_arrival_process(env, resources, rows, rng, sim_time,
                                 arrival_rate_scale, failures_enabled))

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
    else:
        df = df.sort_values(["case_arrival", "queue_enter", "time:timestamp"])
        df = df.reset_index(drop=True)

    return df


if __name__ == "__main__":
    # Quick demo
    df = run_single_replication(seed=42)
    print(f"Rows: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    print(f"Time range: {df['operation_end_time'].min():.1f} - {df['operation_end_time'].max():.1f}")
