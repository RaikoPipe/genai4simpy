"""
Discrete-Event Simulation (SimPy) of the manufacturing system that produced
data/event_log.csv.

System structure (derived from the log)
---------------------------------------
* 9 product variants (process_model_id WF_101..WF_1107) with distinct routings.
* 15 single-capacity machines (org:resource).  Every activity is performed by
  exactly one concrete machine; a case occupies a machine for the whole
  service time (no pre-emption, FIFO queues).
* Cases are released in batches (bursts of 1-5 cases, ~10 s apart inside a
  batch, ~130 s between batches).
* Two parallel structures per case:
    - store_empty_bucket (hbw_2) runs in parallel with the following main step
      (it empties the bucket that was just unloaded);
    - get_empty_bucket (hbw_1) runs in parallel with the final transport to
      the store.
* Failures: unload, pick_up_and_transport and store_empty_bucket can fail
  (observed rates ~5%, ~3%, ~5%).  A failed attempt is retried immediately as
  a new activity instance of the same case (two rows in the log).  A failure of
  the background store_empty_bucket does not block the case.
* Service times are drawn by empirical resampling from the observed log,
  separately for each (activity, resource) pair, so the real variability is
  preserved.

Output contract
---------------
run_single_replication(seed) -> pandas.DataFrame with one row per executed
attempt and the columns:
    case_id, variant, activity, resource, case_arrival, queue_enter,
    time:timestamp, operation_end_time, lifecycle:state
"""

import random
import numpy as np
import pandas as pd
import simpy

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time inside run_single_replication)
# ---------------------------------------------------------------------------
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "wt_1": 1,  "wt_2": 1,
    "ov_1": 1,  "ov_2": 1,
    "mm_1": 1,  "mm_2": 1,
    "sm_1": 1,  "sm_2": 1,
    "pm_1": 1,
    "dm_2": 1,
    "hw_1": 1,
}

SIMULATION_TIME = 6000.0      # seconds; the harness overrides this
ARRIVAL_RATE_SCALE = 1.0      # divide every inter-arrival time / gap by this
FAILURES_ENABLED = True       # when False no attempt fails

# ---------------------------------------------------------------------------
# Empirical service-time samples per (activity, resource)
# (observed operation_end_time - time:timestamp, seconds)
# ---------------------------------------------------------------------------
_ST = {
    ("burn", "ov_1"): (21.3, 29.2, 21.0, 32.9, 28.9, 20.9, 35.9, 21.0, 32.0, 28.4, 24.1, 24.1, 30.8, 23.5, 37.5, 26.1, 21.2, 32.5, 24.4, 20.8, 26.1),
    ("burn", "ov_2"): (9.2, 26.8, 38.1, 37.7, 41.5, 26.5, 31.9, 28.3, 37.2, 36.9, 218.7, 31.6),
    ("cylindrical_drill", "dm_2"): (31.8, 32.8, 26.9, 31.7),
    ("deburr", "mm_1"): (14.1, 14.5, 14.2, 16.1, 14.2, 14.2, 14.3, 14.4, 14.2, 14.1, 14.0, 16.4, 14.1, 14.2, 14.2, 13.8, 14.0, 14.0, 13.9, 15.0, 14.4),
    ("deburr", "mm_2"): (14.5, 14.3, 14.3, 14.2),
    ("drill", "mm_2"): (15.7, 15.5, 5.3, 15.5, 5.3, 15.4, 5.3),
    ("get_empty_bucket", "hbw_1"): (48.6, 51.7, 36.8, 40.3, 37.3, 37.2, 40.2, 37.0, 33.8, 44.0, 36.6, 33.6, 37.0, 39.7, 36.9),
    ("human_review", "hw_1"): (0.0, 98.1, 13.5, 11.4, 2.2, 32.4, 2.7, 1.2, 8.3, 1.5, 83.6, 0.1, 2.0, 1.2, 48.1, 0.0, 3.0, 16.3, 0.0, 2.4, 1.4, 13.2, 38.0, 0.0, 1.0, 88.6, 0.6, 0.0, 0.0, 31.3),
    ("lower", "dm_2"): (13.8, 13.9, 14.0, 14.0),
    ("mill", "mm_1"): (5.3, 5.1, 5.1, 6.1, 5.3, 5.3, 5.1, 5.1, 4.9, 5.3, 14.0, 5.1, 5.1, 5.1, 5.1),
    ("mill", "mm_2"): (14.5, 14.2, 14.7, 14.2),
    ("pick_up_and_transport", "vgr_1"): (41.9, 38.5, 25.9, 11.2, 45.9, 41.6, 41.6, 38.1, 41.5, 20.7, 11.0, 46.2, 25.9, 11.2, 41.9, 48.5, 51.8, 40.8, 26.0, 11.2, 42.0, 48.6, 19.4, 46.5, 19.5, 46.1, 19.6, 19.4, 50.1, 48.1, 49.4, 48.2, 20.9, 46.5, 51.7, 21.4, 37.7, 48.5, 48.3, 51.6, 40.5, 26.1, 46.4, 13.2, 50.0, 20.7, 51.6, 19.5, 49.6, 48.3, 50.6, 38.1, 44.7, 37.7, 19.5, 52.3, 19.2, 50.3, 48.0, 48.3, 41.6, 43.3, 19.7, 50.2, 19.4, 40.8, 55.3, 48.3, 51.7, 20.8, 42.9, 19.4, 50.0, 20.9, 19.6, 50.1, 48.1, 47.6, 48.3, 37.8, 19.4, 46.4, 19.5, 20.8, 11.4),
    ("pick_up_and_transport", "vgr_2"): (44.5, 36.8, 43.3, 35.7, 43.2, 36.2, 44.6, 36.7, 44.1, 43.1, 36.9, 31.3, 43.7, 44.5, 43.7, 36.8, 44.3, 43.5, 37.1, 37.4, 43.6, 37.1, 31.4, 44.2, 43.2, 43.6, 35.8, 44.7, 43.7, 43.7, 36.3, 43.8, 43.2, 35.7, 34.0, 44.5, 44.8, 44.0, 43.7, 43.3, 36.8, 46.2),
    ("pick_up_and_transport", "wt_1"): (26.3, 26.1, 26.1, 26.2, 26.1, 26.0, 25.9, 26.0, 26.1, 26.1, 26.0, 26.0, 26.1, 26.2, 26.0, 26.0, 26.1, 26.0, 26.0, 25.9, 28.9, 26.4, 26.0, 26.0, 26.0, 26.0, 26.0),
    ("pick_up_and_transport", "wt_2"): (29.9, 29.6, 29.5, 29.5, 29.4, 29.5, 29.4, 29.5, 29.4, 29.4, 29.5, 29.4, 29.3, 29.4),
    ("punch_gill", "pm_1"): (27.5, 28.3, 27.5),
    ("punch_recesses", "pm_1"): (23.4, 23.4, 23.2, 23.2, 23.6),
    ("punch_ribbing", "pm_1"): (23.4, 31.4, 23.2, 23.0, 22.8),
    ("sort", "sm_1"): (10.8, 10.8, 14.9, 47.4, 12.2, 11.9, 19.1, 18.7, 10.8, 12.6),
    ("sort", "sm_2"): (8.7, 10.1, 8.7, 10.0, 8.7, 10.4),
    ("store_empty_bucket", "hbw_1"): (37.3),
    ("store_empty_bucket", "hbw_2"): (40.7, 36.8, 32.8, 9.3, 40.8, 36.2, 32.4, 42.4, 38.1, 34.4, 40.5, 36.8, 44.3, 36.0, 40.1, 32.1, 42.2, 38.3, 34.1, 40.5, 36.6, 39.9, 32.5, 36.1, 36.3, 44.3, 34.4, 37.9, 39.9, 42.0, 40.4, 32.1, 36.5, 39.8, 38.3, 34.2),
    ("store", "hbw_1"): (39.1, 37.3, 42.2, 39.3, 34.4, 42.0, 37.1, 34.3, 38.3, 37.0, 33.8, 35.2, 41.2, 37.1),
    ("temper", "ov_1"): (52.0, 51.9, 54.0, 50.9, 51.1, 52.3, 54.1, 54.1, 52.5, 54.0, 51.8, 53.5, 54.4, 51.0),
    ("transport_from_to", "mm_1"): (23.0),
    ("transport_from_to", "mm_2"): (11.8, 12.2),
    ("transport", "sm_1"): (20.8, 23.3, 26.0, 19.4, 18.9, 18.1, 19.2, 20.7, 21.0, 44.5, 31.8, 19.7, 18.3),
    ("transport", "sm_2"): (14.5, 14.7, 14.7, 14.4, 14.8, 14.2, 14.1, 14.3),
    ("unload", "hbw_2"): (52.4, 38.7, 35.2, 46.0, 52.2, 38.7, 34.9, 45.6, 36.2, 33.2, 38.5, 33.1, 44.0, 43.7, 42.0, 0.0, 38.2, 45.5, 35.9, 32.6, 38.1, 32.6, 0.0, 50.9, 38.3, 38.3, 36.4, 44.0, 38.8, 36.4, 44.6, 37.2, 37.6, 39.7, 32.9, 50.9, 39.5, 32.5),
}
# ---------------------------------------------------------------------------
# Failure probability per activity (observed: 2/38 unload, 5/168 transport,
# 2/37 store_empty_bucket; all other activities never failed in the log)
# ---------------------------------------------------------------------------
_FAIL_RATES = {
    "unload": 2.0 / 38.0,
    "pick_up_and_transport": 5.0 / 168.0,
    "store_empty_bucket": 2.0 / 37.0,
}

# ---------------------------------------------------------------------------
# Routing per variant.
# Each step is (activity, resource, parallel):
#   parallel=0 -> executed sequentially on the main path
#   parallel=1 -> executed concurrently (background bucket handling)
# The most frequent complete path of each variant is used; the store block
# (get_empty_bucket + transport + store) is included with the observed
# probability that a case reaches it before the observation window ends.
# ---------------------------------------------------------------------------
_ROUTING = {
    "WF_101": [
        ("unload", "hbw_2", 0),
        ("pick_up_and_transport", "vgr_2", 0),
        ("store_empty_bucket", "hbw_2", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("burn", "ov_1", 0),
        ("temper", "ov_1", 0),
        ("pick_up_and_transport", "wt_1", 0),
        ("mill", "mm_1", 0),
        ("deburr", "mm_1", 0),
        ("sort", "sm_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("human_review", "hw_1", 0),
        ("get_empty_bucket", "hbw_1", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("store", "hbw_1", 0),
    ],
    "WF_102": [
        ("unload", "hbw_2", 0),
        ("pick_up_and_transport", "vgr_2", 0),
        ("store_empty_bucket", "hbw_2", 1),
        ("burn", "ov_2", 0),
        ("pick_up_and_transport", "wt_2", 0),
        ("drill", "mm_2", 0),
        ("transport", "sm_2", 0),
        ("lower", "dm_2", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("human_review", "hw_1", 0),
        ("get_empty_bucket", "hbw_1", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("store", "hbw_1", 0),
    ],
    "WF_103": [
        ("unload", "hbw_2", 0),
        ("pick_up_and_transport", "vgr_2", 0),
        ("store_empty_bucket", "hbw_2", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("burn", "ov_1", 0),
        ("temper", "ov_1", 0),
        ("pick_up_and_transport", "wt_1", 0),
        ("mill", "mm_1", 0),
        ("deburr", "mm_1", 0),
        ("transport", "sm_1", 0),
        ("punch_recesses", "pm_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("human_review", "hw_1", 0),
        ("get_empty_bucket", "hbw_1", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("store", "hbw_1", 0),
    ],
    "WF_104": [
        ("unload", "hbw_2", 0),
        ("pick_up_and_transport", "vgr_2", 0),
        ("store_empty_bucket", "hbw_2", 1),
        ("burn", "ov_2", 0),
        ("pick_up_and_transport", "wt_2", 0),
        ("mill", "mm_2", 0),
        ("sort", "sm_2", 0),
        ("pick_up_and_transport", "vgr_2", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("pick_up_and_transport", "wt_1", 0),
        ("pick_up_and_transport", "wt_1", 0),
        ("pick_up_and_transport", "wt_1", 0),
        ("deburr", "mm_1", 0),
        ("transport", "sm_1", 0),
        ("punch_gill", "pm_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("human_review", "hw_1", 0),
        ("get_empty_bucket", "hbw_1", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("store", "hbw_1", 0),
    ],
    "WF_105": [
        ("unload", "hbw_2", 0),
        ("pick_up_and_transport", "vgr_2", 0),
        ("store_empty_bucket", "hbw_2", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("burn", "ov_1", 0),
        ("pick_up_and_transport", "wt_1", 0),
        ("deburr", "mm_1", 0),
        ("sort", "sm_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("human_review", "hw_1", 0),
        ("get_empty_bucket", "hbw_1", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("store", "hbw_1", 0),
    ],
    "WF_108": [
        ("unload", "hbw_2", 0),
        ("pick_up_and_transport", "vgr_2", 0),
        ("store_empty_bucket", "hbw_2", 1),
        ("burn", "ov_2", 0),
        ("pick_up_and_transport", "wt_2", 0),
        ("drill", "mm_2", 0),
        ("deburr", "mm_2", 0),
        ("sort", "sm_2", 0),
        ("pick_up_and_transport", "vgr_2", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("human_review", "hw_1", 0),
        ("get_empty_bucket", "hbw_1", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("store", "hbw_1", 0),
    ],
    "WF_109": [
        ("unload", "hbw_2", 0),
        ("pick_up_and_transport", "vgr_2", 0),
        ("store_empty_bucket", "hbw_2", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("burn", "ov_1", 0),
        ("temper", "ov_1", 0),
        ("pick_up_and_transport", "wt_1", 0),
        ("mill", "mm_1", 0),
        ("deburr", "mm_1", 0),
        ("transport", "sm_1", 0),
        ("punch_ribbing", "pm_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("human_review", "hw_1", 0),
        ("get_empty_bucket", "hbw_1", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("store", "hbw_1", 0),
    ],
    "WF_1106": [
        ("unload", "hbw_2", 0),
        ("pick_up_and_transport", "vgr_2", 0),
        ("store_empty_bucket", "hbw_2", 1),
        ("burn", "ov_2", 0),
        ("pick_up_and_transport", "wt_2", 0),
        ("deburr", "mm_2", 0),
        ("transport", "sm_2", 0),
        ("cylindrical_drill", "dm_2", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("human_review", "hw_1", 0),
        ("get_empty_bucket", "hbw_1", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("store", "hbw_1", 0),
    ],
    "WF_1107": [
        ("unload", "hbw_2", 0),
        ("pick_up_and_transport", "vgr_2", 0),
        ("store_empty_bucket", "hbw_2", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("burn", "ov_1", 0),
        ("pick_up_and_transport", "wt_1", 0),
        ("mill", "mm_1", 0),
        ("transport", "sm_1", 0),
        ("punch_recesses", "pm_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("human_review", "hw_1", 0),
        ("get_empty_bucket", "hbw_1", 1),
        ("pick_up_and_transport", "vgr_1", 0),
        ("pick_up_and_transport", "vgr_1", 0),
        ("store", "hbw_1", 0),
    ],
}

# Probability that a case completes the final store block
# (get_empty_bucket + 2x transport + store) after human_review.
# Observed: 14 of 30 cases that reached human_review also reached store.
_STORE_BLOCK_PROB = 14.0 / 30.0

# ---------------------------------------------------------------------------
# Variant mix (observed case counts: 6,5,5,5,4,3,4,4,2 out of 38)
# ---------------------------------------------------------------------------
_VARIANTS = ["WF_101", "WF_102", "WF_103", "WF_104", "WF_105",
             "WF_108", "WF_109", "WF_1106", "WF_1107"]
_VARIANT_PROBS = np.array([6, 5, 5, 5, 4, 3, 4, 4, 2], dtype=float)
_VARIANT_PROBS /= _VARIANT_PROBS.sum()

# ---------------------------------------------------------------------------
# Arrival process (observed inter-arrival gaps, seconds).
# Cases are released in bursts: a few cases ~1 s apart, then a long quiet
# period.  We resample these empirical gaps (with replacement) so the
# bursty structure and the overall rate (mean gap ~140 s) are preserved.
# ---------------------------------------------------------------------------
_ARRIVAL_GAPS = (
    1.4, 1.1, 1.3, 858.7, 0.9, 1.0, 0.6, 0.7, 0.7, 1.8, 0.8, 6.7, 1336.6,
    1.7, 2.3, 1.5, 478.2, 5.9, 0.7, 5.4, 9.9, 61.9, 193.4, 239.2, 189.6,
    524.7, 4.2, 0.6, 0.7, 3.0, 2.7, 32.3, 294.1, 199.4, 423.2, 3.2, 299.3,
)

# ---------------------------------------------------------------------------
# Simulation
# ---------------------------------------------------------------------------
def run_single_replication(seed: int) -> pd.DataFrame:
    """Run one replication and return the simulated event log."""
    # Read all knobs at call time
    capacities = dict(RESOURCE_CAPACITIES)
    horizon = float(SIMULATION_TIME)
    rate_scale = float(ARRIVAL_RATE_SCALE) if ARRIVAL_RATE_SCALE > 0 else 1.0
    failures_on = bool(FAILURES_ENABLED)

    random.seed(seed)
    np.random.seed(seed)

    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=int(cap))
                 for name, cap in capacities.items()}

    events = []
    case_counter = [0]

    def _service_time(activity, resource):
        samples = _ST.get((activity, resource))
        if samples is None:
            return 30.0
        return float(np.random.choice(samples))

    def _do_step(case_id, variant, arrival, activity, resource):
        """Execute one attempt of an activity on a resource.

        Returns True if the attempt failed.
        """
        queue_enter = env.now
        req = resources[resource].request()
        yield req
        start = env.now

        duration = _service_time(activity, resource)

        failed = False
        if failures_on:
            if np.random.random() < _FAIL_RATES.get(activity, 0.0):
                failed = True

        yield env.timeout(duration)
        end = env.now
        resources[resource].release(req)

        events.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource,
            "case_arrival": float(arrival),
            "queue_enter": float(queue_enter),
            "time:timestamp": float(start),
            "operation_end_time": float(end),
            "lifecycle:state": "failure" if failed else "success",
        })
        return failed

    def _do_step_joined(case_id, variant, arrival, activity, resource, ev):
        """Execute a step and signal completion via ev (for parallel join)."""
        yield from _do_step(case_id, variant, arrival, activity, resource)
        ev.succeed()

    def _process_case(case_id, variant, arrival):
        """Walk one case through its routing."""
        routing = _ROUTING[variant]
        # Decide whether the case performs the final store block
        do_store_block = np.random.random() < _STORE_BLOCK_PROB

        i = 0
        while i < len(routing):
            activity, resource, parallel = routing[i]
            if activity == "get_empty_bucket" and not do_store_block:
                # Skip the whole store block (case ends after human_review)
                break
            if parallel:
                # Fork: spawn the parallel step, run the next main step
                # concurrently, then join (wait for the parallel step).
                ev = simpy.events.Event(env)
                env.process(_do_step_joined(case_id, variant, arrival,
                                            activity, resource, ev))
                i += 1
                if i < len(routing):
                    next_activity, next_resource, _ = routing[i]
                    failed = yield from _do_step(case_id, variant, arrival,
                                                 next_activity, next_resource)
                    if failed:
                        yield from _do_step(case_id, variant, arrival,
                                            next_activity, next_resource)
                # Join: wait for the parallel step to complete
                yield ev
            else:
                failed = yield from _do_step(case_id, variant, arrival,
                                             activity, resource)
                if failed:
                    # Retry as a new activity instance
                    yield from _do_step(case_id, variant, arrival,
                                        activity, resource)
            i += 1

    def _release_case():
        case_counter[0] += 1
        case_id = f"case_{case_counter[0]}"
        variant = str(np.random.choice(_VARIANTS, p=_VARIANT_PROBS))
        env.process(_process_case(case_id, variant, env.now))

    def _arrival_process():
        """Release cases using empirical inter-arrival gaps (bursty)."""
        _release_case()  # first case at t=0 (as in the log)
        while True:
            gap = float(np.random.choice(_ARRIVAL_GAPS)) / rate_scale
            yield env.timeout(gap)
            if env.now >= horizon:
                return
            _release_case()

    env.process(_arrival_process())
    env.run(until=horizon)

    df = pd.DataFrame(events, columns=[
        "case_id", "variant", "activity", "resource", "case_arrival",
        "queue_enter", "time:timestamp", "operation_end_time",
        "lifecycle:state",
    ])
    return df


if __name__ == "__main__":
    import time as _time
    t0 = _time.time()
    df = run_single_replication(42)
    print(f"replication took {_time.time() - t0:.1f} s")
    print(f"rows={len(df)}  cases={df['case_id'].nunique()}")
    print(df["variant"].value_counts().to_dict())
    print("failures:", (df["lifecycle:state"] == "failure").sum())
