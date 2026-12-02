"""
Discrete-Event Simulation of the manufacturing system (SimPy).

Reproduces the behaviour observed in data/event_log.csv:
  - 9 product variants (WF_101 ... WF_1107) with variant-specific routing.
  - 16 concrete single-capacity machines grouped into 9 resource pools.
  - Batch (bursty) case arrivals plus an initial work-in-progress.
  - Parallel "bucket" side-activities (hbwstore_empty_bucket /
    hbwget_empty_bucket) that run concurrently with the next main activity.
  - Per-activity failure probability with immediate retry on the same resource.
  - Empirical service-time distributions (resampled from the observed data).

Importing this module does no simulation work. The harness calls
run_single_replication(seed), which reads the module-level knobs at call time.
"""

import random
import numpy as np
import pandas as pd
import simpy

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time by run_single_replication)
# ---------------------------------------------------------------------------

# Concrete resource name -> capacity.
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "ov_1": 1, "ov_2": 1,
    "wt_1": 1, "wt_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "dm_1": 1, "dm_2": 1,
    "pm_1": 1,
    "hw_1": 1,
}

# Simulation horizon in seconds (the harness overrides this).
SIMULATION_TIME = 6000.0

# Divide every inter-arrival time / gap by this factor.
ARRIVAL_RATE_SCALE = 1.0

# When False, no attempt fails.
FAILURES_ENABLED = True

# ---------------------------------------------------------------------------
# Resource pools (concrete machines grouped by class)
# ---------------------------------------------------------------------------
RESOURCE_POOLS = {
    "hbw": ["hbw_1", "hbw_2"],
    "vgr": ["vgr_1", "vgr_2"],
    "ov": ["ov_1", "ov_2"],
    "wt": ["wt_1", "wt_2"],
    "mm": ["mm_1", "mm_2"],
    "sm": ["sm_1", "sm_2"],
    "dm": ["dm_1", "dm_2"],
    "pm": ["pm_1"],
    "hw": ["hw_1"],
}
ROUTING = {
    "WF_101": [
        [("hbwunload","hbw")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("ovburn","ov")],
        [("ovtemper","ov")],
        [("wtpick_up_and_transport","wt")],
        [("mmmill","mm")],
        [("mmdeburr","mm")],
        [("smsort","sm")],
        [("vgrpick_up_and_transport","vgr")],
        [("hwhuman_review","hw")],
        [("hbwget_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore","hbw")],
    ],
    "WF_102": [
        [("hbwunload","hbw")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore_empty_bucket","hbw"),("ovburn","ov")],
        [("wtpick_up_and_transport","wt")],
        [("mmdrill","mm")],
        [("smtransport","sm")],
        [("dmlower","dm")],
        [("vgrpick_up_and_transport","vgr")],
        [("hwhuman_review","hw")],
        [("hbwget_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore","hbw")],
    ],
    "WF_103": [
        [("hbwunload","hbw")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("ovburn","ov")],
        [("ovtemper","ov")],
        [("wtpick_up_and_transport","wt")],
        [("mmmill","mm")],
        [("mmdeburr","mm")],
        [("smsort","sm")],
        [("vgrpick_up_and_transport","vgr")],
        [("hwhuman_review","hw")],
        [("hbwget_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore","hbw")],
    ],
    "WF_104": [
        [("hbwunload","hbw")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore_empty_bucket","hbw"),("ovburn","ov")],
        [("wtpick_up_and_transport","wt")],
        [("mmmill","mm")],
        [("smsort","sm")],
        [("vgrpick_up_and_transport","vgr")],
        [("vgrpick_up_and_transport","vgr")],
        [("wtpick_up_and_transport","wt")],
        [("wtpick_up_and_transport","wt")],
        [("wtpick_up_and_transport","wt")],
        [("mmdeburr","mm")],
        [("smtransport","sm")],
        [("pmpunch_gill","pm")],
        [("vgrpick_up_and_transport","vgr")],
        [("hwhuman_review","hw")],
        [("hbwget_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore","hbw")],
    ],
    "WF_105": [
        [("hbwunload","hbw")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("ovburn","ov")],
        [("wtpick_up_and_transport","wt")],
        [("mmdeburr","mm")],
        [("smsort","sm")],
        [("vgrpick_up_and_transport","vgr")],
        [("hwhuman_review","hw")],
        [("hbwget_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore","hbw")],
    ],
    "WF_108": [
        [("hbwunload","hbw")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore_empty_bucket","hbw"),("ovburn","ov")],
        [("wtpick_up_and_transport","wt")],
        [("mmdrill","mm")],
        [("mmdeburr","mm")],
        [("smsort","sm")],
        [("vgrpick_up_and_transport","vgr")],
        [("vgrpick_up_and_transport","vgr")],
        [("hwhuman_review","hw")],
        [("hbwget_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore","hbw")],
    ],
    "WF_109": [
        [("hbwunload","hbw")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("ovburn","ov")],
        [("ovtemper","ov")],
        [("wtpick_up_and_transport","wt")],
        [("mmmill","mm")],
        [("mmdeburr","mm")],
        [("smtransport","sm")],
        [("pmpunch_ribbing","pm")],
        [("vgrpick_up_and_transport","vgr")],
        [("hwhuman_review","hw")],
        [("hbwget_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore","hbw")],
    ],
    "WF_1106": [
        [("hbwunload","hbw")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore_empty_bucket","hbw"),("ovburn","ov")],
        [("wtpick_up_and_transport","wt")],
        [("mmtransport_from_to","mm")],
        [("smtransport","sm")],
        [("dmcylindrical_drill","dm")],
        [("vgrpick_up_and_transport","vgr")],
        [("hwhuman_review","hw")],
        [("hbwget_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore","hbw")],
    ],
    "WF_1107": [
        [("hbwunload","hbw")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("ovburn","ov")],
        [("wtpick_up_and_transport","wt")],
        [("mmtransport_from_to","mm")],
        [("smtransport","sm")],
        [("pmpunch_ribbing","pm")],
        [("vgrpick_up_and_transport","vgr")],
        [("hwhuman_review","hw")],
        [("hbwget_empty_bucket","hbw"),("vgrpick_up_and_transport","vgr")],
        [("vgrpick_up_and_transport","vgr")],
        [("hbwstore","hbw")],
    ],
}
# ---------------------------------------------------------------------------
# Service-time distributions (per activity). Empirical samples in seconds.
# At runtime we resample (with replacement) from these samples.
# ---------------------------------------------------------------------------
SERVICE_TIMES = {
    "dmcylindrical_drill": [31.0, 32.0, 27.0, 31.0],
    "dmlower": [13.0, 14.0, 14.0, 14.0],
    "hbwget_empty_bucket": [48.0, 52.0, 36.0, 41.0, 37.0, 37.0, 40.0, 37.0, 34.0, 44.0, 37.0, 34.0, 37.0, 40.0, 37.0],
    "hbwstore": [39.0, 37.0, 43.0, 39.0, 34.0, 42.0, 37.0, 34.0, 38.0, 37.0, 34.0, 35.0, 41.0, 37.0],
    "hbwstore_empty_bucket": [40.0, 37.0, 37.0, 33.0, 9.0, 41.0, 33.0, 38.0, 34.0, 40.0, 37.0, 45.0, 36.0, 40.0, 33.0, 42.0, 38.0, 34.0, 41.0, 37.0, 40.0, 33.0, 36.0, 36.0, 44.0, 35.0, 38.0, 40.0, 42.0, 40.0, 32.0, 37.0, 39.0, 38.0, 34.0],
    "hbwunload": [52.0, 38.0, 35.0, 46.0, 53.0, 38.0, 35.0, 46.0, 36.0, 34.0, 38.0, 33.0, 44.0, 44.0, 42.0, 38.0, 46.0, 36.0, 33.0, 38.0, 33.0, 51.0, 38.0, 39.0, 36.0, 44.0, 39.0, 37.0, 45.0, 38.0, 37.0, 40.0, 33.0, 51.0, 39.0, 32.0],
    "hwhuman_review": [0.0, 98.0, 13.0, 12.0, 2.0, 32.0, 3.0, 1.0, 8.0, 1.0, 84.0, 0.0, 2.0, 1.0, 49.0, 0.0, 3.0, 17.0, 0.0, 3.0, 1.0, 13.0, 38.0, 0.0, 1.0, 89.0, 1.0, 0.0, 0.0, 31.0],
    "mmdeburr": [14.0, 14.0, 14.0, 16.0, 14.0, 14.0, 15.0, 14.0, 14.0, 14.0, 15.0, 14.0, 14.0, 14.0, 16.0, 14.0, 14.0, 14.0, 13.0, 14.0, 15.0, 14.0, 13.0, 15.0, 14.0],
    "mmdrill": [16.0, 15.0, 6.0, 16.0, 5.0, 16.0, 6.0],
    "mmmill": [5.0, 5.0, 5.0, 15.0, 6.0, 5.0, 14.0, 5.0, 15.0, 5.0, 6.0, 5.0, 6.0, 14.0, 5.0, 14.0, 5.0, 5.0, 5.0],
    "mmtransport_from_to": [23.0, 12.0, 12.0],
    "ovburn": [22.0, 29.0, 9.0, 21.0, 26.0, 33.0, 38.0, 29.0, 37.0, 42.0, 21.0, 36.0, 27.0, 21.0, 32.0, 29.0, 32.0, 24.0, 24.0, 29.0, 30.0, 23.0, 37.0, 37.0, 26.0, 21.0, 37.0, 218.0, 32.0, 24.0, 21.0, 32.0, 26.0],
    "ovtemper": [52.0, 52.0, 54.0, 50.0, 51.0, 52.0, 54.0, 54.0, 53.0, 54.0, 52.0, 54.0, 55.0, 51.0],
    "pmpunch_gill": [27.0, 28.0, 27.0],
    "pmpunch_recesses": [23.0, 23.0, 23.0, 23.0, 23.0],
    "pmpunch_ribbing": [23.0, 31.0, 23.0, 23.0, 22.0],
    "smsort": [11.0, 11.0, 9.0, 15.0, 10.0, 47.0, 9.0, 12.0, 10.0, 12.0, 19.0, 8.0, 19.0, 10.0, 11.0, 12.0],
    "smtransport": [15.0, 14.0, 21.0, 15.0, 23.0, 26.0, 20.0, 15.0, 19.0, 15.0, 18.0, 19.0, 14.0, 20.0, 21.0, 14.0, 45.0, 32.0, 19.0, 18.0, 14.0],
    "vgrpick_up_and_transport": [45.0, 42.0, 37.0, 38.0, 26.0, 44.0, 11.0, 46.0, 42.0, 36.0, 44.0, 42.0, 36.0, 45.0, 38.0, 42.0, 21.0, 37.0, 11.0, 46.0, 25.0, 44.0, 11.0, 43.0, 42.0, 48.0, 52.0, 37.0, 41.0, 31.0, 26.0, 11.0, 44.0, 42.0, 49.0, 20.0, 46.0, 20.0, 44.0, 46.0, 19.0, 44.0, 19.0, 50.0, 48.0, 37.0, 44.0, 49.0, 48.0, 44.0, 21.0, 52.0, 21.0, 38.0, 37.0, 37.0, 43.0, 48.0, 38.0, 49.0, 51.0, 40.0, 32.0, 26.0, 47.0, 13.0, 45.0, 50.0, 21.0, 44.0, 52.0, 19.0, 49.0, 44.0, 48.0, 36.0, 51.0, 44.0, 38.0, 45.0, 38.0, 44.0, 19.0, 52.0, 19.0, 51.0, 44.0, 48.0, 36.0, 48.0, 44.0, 42.0, 43.0, 43.0, 20.0, 50.0, 19.0, 35.0, 34.0, 44.0, 41.0, 55.0, 45.0, 48.0, 51.0, 20.0, 44.0, 43.0, 19.0, 50.0, 43.0, 21.0, 19.0, 50.0, 48.0, 43.0, 47.0, 37.0, 49.0, 46.0, 38.0, 19.0, 47.0, 20.0, 21.0, 12.0],
    "wtpick_up_and_transport": [27.0, 30.0, 26.0, 30.0, 27.0, 30.0, 26.0, 29.0, 30.0, 25.0, 26.0, 26.0, 29.0, 26.0, 30.0, 27.0, 26.0, 30.0, 26.0, 29.0, 26.0, 26.0, 29.0, 26.0, 25.0, 30.0, 26.0, 29.0, 26.0, 29.0, 26.0, 29.0, 26.0, 26.0, 26.0, 29.0, 26.0],
}

# ---------------------------------------------------------------------------
# Failure model: per-activity probability that an attempt fails.
# A failed attempt is retried immediately on the same resource.
# ---------------------------------------------------------------------------
FAILURE_PROBS = {
    "hbwunload": 2 / 38,
    "vgrpick_up_and_transport": 1 / 127,
    "hbwstore_empty_bucket": 2 / 37,
    "wtpick_up_and_transport": 4 / 41,
}

# Variant mix (probability of each variant).
VARIANT_MIX = {
    "WF_101": 6 / 38,
    "WF_102": 5 / 38,
    "WF_103": 5 / 38,
    "WF_104": 5 / 38,
    "WF_105": 4 / 38,
    "WF_109": 4 / 38,
    "WF_1106": 4 / 38,
    "WF_108": 3 / 38,
    "WF_1107": 2 / 38,
}

# Arrival process: cases arrive in batches (bursts).
# Batch size ~ Poisson(2.5) clipped to [1, 9]; inter-batch gap ~ Exp(458 s).
# The first batch arrives at t=0 (initial work-in-progress).
BATCH_SIZE_MEAN = 2.5
BATCH_SIZE_MAX = 9
INTER_BATCH_MEAN = 458.0

# Small dispatch delay between consecutive steps of a case (seconds).
STEP_GAP_MEAN = 4.0


def _sample_service_time(rng, activity):
    """Sample a service time for an activity from its empirical distribution."""
    samples = SERVICE_TIMES.get(activity)
    if samples is None:
        return 30.0
    return float(rng.choice(samples))


def _pick_machine(rng, pool):
    """Pick a concrete machine from a resource pool (random)."""
    machines = RESOURCE_POOLS[pool]
    return machines[rng.integers(len(machines))]


def run_single_replication(seed: int) -> pd.DataFrame:
    """Run one replication of the simulation and return the event log."""
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)

    # Read knobs at call time.
    sim_time = SIMULATION_TIME
    rate_scale = ARRIVAL_RATE_SCALE if ARRIVAL_RATE_SCALE > 0 else 1.0
    failures_enabled = FAILURES_ENABLED
    capacities = RESOURCE_CAPACITIES

    env = simpy.Environment()

    # Create resources from capacities.
    resources = {name: simpy.Resource(env, capacity=cap)
                 for name, cap in capacities.items()}

    # Track utilisation (busy time) per resource.
    busy_time = {name: 0.0 for name in capacities}

    # Event log rows.
    rows = []

    def _do_attempt(case_id, variant, activity, machine, case_arrival, queue_enter):
        """Execute one attempt of an activity on a machine. Returns state."""
        res = resources[machine]
        req = res.request()
        yield req
        t0 = env.now
        dur = _sample_service_time(rng, activity)
        # Determine success/failure.
        p_fail = FAILURE_PROBS.get(activity, 0.0) if failures_enabled else 0.0
        failed = (rng.random() < p_fail)
        state = "failure" if failed else "success"
        # Track utilisation.
        busy_time[machine] += dur
        yield env.timeout(dur)
        t1 = env.now
        res.release(req)
        rows.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": machine,
            "case_arrival": case_arrival,
            "queue_enter": queue_enter,
            "time:timestamp": t0,
            "operation_end_time": t1,
            "lifecycle:state": state,
        })
        return state

    def _run_activity(case_id, variant, activity, pool, case_arrival):
        """Run one activity (with retry on failure). Returns True if succeeded."""
        machine = _pick_machine(rng, pool)
        queue_enter = env.now
        state = yield env.process(_do_attempt(case_id, variant, activity, machine, case_arrival, queue_enter))
        # Retry on failure (immediate, same resource).
        retry_count = 0
        while state == "failure" and retry_count < 3:
            retry_count += 1
            # Small retry delay.
            yield env.timeout(rng.exponential(5.0))
            queue_enter = env.now
            state = yield env.process(_do_attempt(case_id, variant, activity, machine, case_arrival, queue_enter))
        return state == "success"

    def _run_stage(case_id, variant, stage, case_arrival):
        """Run one stage (possibly parallel activities). Returns True if all succeeded."""
        if len(stage) == 1:
            # Sequential step.
            activity, pool = stage[0]
            return (yield env.process(_run_activity(case_id, variant, activity, pool, case_arrival)))
        else:
            # Parallel activities (AND-join).
            procs = []
            for (activity, pool) in stage:
                procs.append(env.process(_run_activity(case_id, variant, activity, pool, case_arrival)))
            # Wait for all to complete.
            results = []
            for p in procs:
                r = yield p
                results.append(r)
            return all(results)

    def _run_case(case_id, variant, case_arrival):
        """Run the full routing for one case."""
        stages = ROUTING[variant]
        for stage in stages:
            ok = yield env.process(_run_stage(case_id, variant, stage, case_arrival))
            if not ok:
                # Case terminated (failure not recovered).
                return
            # Small gap between stages.
            yield env.timeout(rng.exponential(STEP_GAP_MEAN))

    # ------------------------------------------------------------------
    # Arrival process: batches of cases.
    # ------------------------------------------------------------------
    case_counter = [0]

    def _next_variant():
        variants = list(VARIANT_MIX.keys())
        probs = np.array([VARIANT_MIX[v] for v in variants])
        probs = probs / probs.sum()
        return variants[rng.choice(len(variants), p=probs)]

    def _release_case(t):
        case_counter[0] += 1
        cid = f"case_{case_counter[0]}"
        variant = _next_variant()
        env.process(_run_case(cid, variant, t))

    def _arrivals():
        t = 0.0
        while t < sim_time:
            # Release a batch of cases at time t.
            batch_size = max(1, min(BATCH_SIZE_MAX, rng.poisson(BATCH_SIZE_MEAN)))
            for _ in range(batch_size):
                _release_case(t)
            # Next batch after an exponential gap (scaled).
            gap = rng.exponential(INTER_BATCH_MEAN) / rate_scale
            t += gap
            yield env.timeout(gap)

    env.process(_arrivals())
    env.run(until=sim_time)

    # Build the event log DataFrame.
    df = pd.DataFrame(rows)
    if df.empty:
        df = pd.DataFrame(columns=[
            "case_id", "variant", "activity", "resource",
            "case_arrival", "queue_enter", "time:timestamp",
            "operation_end_time", "lifecycle:state",
        ])
    df = df.sort_values(["time:timestamp", "case_id"]).reset_index(drop=True)
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Events: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"Failures: {(df['lifecycle:state']=='failure').sum()}")
    print(f"Time span: {df['operation_end_time'].max():.0f} s")
