"""
Discrete-event simulation (SimPy) of the manufacturing system that produced
data/event_log.csv.

System overview (derived from the log):
- 15 single-capacity resources (machines) across two shop floors (_1 / _2).
- Cases (workpieces) arrive in batches; each case follows a variant-specific
  route (a sequence of phases). A phase is one or more steps executed in
  parallel (fork/join): the case requests every step's resource at the same
  time (queue_enter) and the next phase starts only after ALL steps in the
  phase have completed.
- Most phases are a single step; some are a 2-way (or 3-way) parallel phase
  where a bucket side-step (hbwstore_empty_bucket / hbwget_empty_bucket) runs
  in parallel with the main machining/transport step.
- Service times are sampled from the empirical per-(activity,resource)
  distributions observed in the log (real variability preserved).
- Failures are terminal (the case is abandoned, no retry):
    * /hbw/unload @ hbw_2  -> immediate (0 s) "not authorised" rejection
    * /vgr/pick_up_and_transport @ vgr_1 -> normal transport time then fail
  When a step in a parallel phase fails, the partner step still runs to
  completion, then the case is abandoned.

The model generates its own cases (no trace replay): it samples the variant
mix, a route from the per-variant route pool, service times from the empirical
distributions, and the batch arrival process.
"""
import random
import numpy as np
import simpy
import pandas as pd

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time inside run_single_replication)
# ---------------------------------------------------------------------------
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "wt_1": 1, "wt_2": 1,
    "ov_1": 1, "ov_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "pm_1": 1, "dm_2": 1,
    "hw_1": 1,
}
SIMULATION_TIME = 5461.51   # observation window (seconds); harness overrides
ARRIVAL_RATE_SCALE = 1.0    # divide every inter-arrival / gap by this
FAILURES_ENABLED = True     # when False, no attempt fails

# ---------------------------------------------------------------------------
# Empirical data (extracted from data/event_log.csv)
# ---------------------------------------------------------------------------
# SVC: "activity|resource" -> {"ok":[success service times], "fail":[failure
#        service times]}. Service time = operation_end_time - time:timestamp.
SVC = {"/dm/cylindrical_drill|dm_2":[39.08,46.83],"/dm/drill|dm_2":[15.81,23.84,26.91,41.95],"/dm/lower|dm_2":[13.83,13.84,13.84,13.84],"/hbw/get_empty_bucket|hbw_1":[32.95,33.74,34.17,36.09,36.11,36.41,36.62,36.83,39.78,39.89,41.5,42.38,42.75,48.11],"/hbw/store_empty_bucket|hbw_2":[31.73,31.73,31.77,31.81,32.17,33.84,33.89,33.94,33.95,33.98,34.17,35.7,35.8,35.81,35.84,35.89,36.08,36.2,36.41,37.7,37.84,37.86,37.91,39.5,39.7,40.09,40.11,40.27,41.53,41.7,41.75,43.8,43.92,44.03],"/hbw/store|hbw_1":[30.73,31.53,34.39,34.7,35.12,38.73,39.3,39.33,39.58,39.89,39.92,40.17,40.19],"/hbw/unload|hbw_2":[31.59,31.99,32.38,32.45,33.05,33.25,33.95,33.98,34.02,34.36,34.58,35.41,35.45,35.61,35.66,35.81,35.98,36.05,36.42,36.62,37.02,38.31,38.84,40.28,41.34,41.53,43.16,44.81,45.02,45.03,45.2,45.33,46.11,46.91,51.2],"/hw/human_review|hw_1":[0.0,0.0,0.33,0.76,0.88,5.71,5.91,13.23,17.52,27.12,34.78,56.77,61.27,63.23,113.86,115.72,185.06],"/mm/deburr|mm_1":[13.84,13.86,13.88,13.88,14.02,14.05,14.06,14.27,14.47,14.62,14.84,15.06,15.66,66.56],"/mm/deburr|mm_2":[14.09,14.09,14.24,14.25,14.27],"/mm/drill|mm_2":[5.08,5.28,5.31,14.06,15.44,15.45,16.86,32.2],"/mm/mill|mm_1":[5.08,5.28,5.28,5.28,5.28,6.11,6.31],"/mm/mill|mm_2":[14.02,14.3,14.45,14.45],"/mm/transport_from_to|mm_1":[12.39],"/mm/transport_from_to|mm_2":[12.2,12.45],"/ov/burn|ov_1":[21.42,21.44,21.55,21.56,21.64,26.44,26.51,26.69,26.69,31.59,31.59,31.61,36.48,36.78],"/ov/burn|ov_2":[26.44,26.45,26.47,26.67,26.78,31.39,31.42,31.55,31.55,31.55,31.56,36.45,36.45,36.59,36.66,41.45,41.53,41.53],"/ov/temper|ov_1":[51.44,51.53,51.53,51.55,51.55,51.56,51.58,53.0],"/pm/punch_gill|pm_1":[23.86,27.24,27.45,27.69],"/pm/punch_recesses|pm_1":[23.67,23.83],"/pm/punch_ribbing|pm_1":[23.34,23.8],"/sm/sort|sm_1":[10.78,12.2,12.39,13.0,13.31,13.42],"/sm/sort|sm_2":[8.58,8.62,8.78,10.16,10.19,10.38,21.27],"/sm/transport|sm_1":[18.92,18.97,18.98,19.0,19.03,19.06,19.8,20.53,58.33],"/sm/transport|sm_2":[14.22,14.31,14.5,14.66,14.7,14.78,14.84,14.91,14.97,14.97],"/vgr/pick_up_and_transport|vgr_1":[10.84,10.97,11.2,12.81,12.84,13.0,13.08,13.19,19.12,19.3,19.33,19.34,19.34,19.44,19.45,19.48,19.53,19.56,20.77,20.81,20.89,20.98,22.97,24.08,25.75,25.77,25.88,26.0,37.61,37.92,40.61,40.67,41.7,41.83,41.87,41.94,42.0,42.48,42.56,42.78,43.16,43.33,43.83,45.59,46.09,46.38,46.95,47.12,47.27,47.39,47.39,48.08,48.38,48.45,48.99,49.52,49.53,49.73,49.92,50.06,51.3,51.42,51.44,51.58,52.2],"/vgr/pick_up_and_transport|vgr_2":[30.48,31.36,35.36,35.61,35.72,35.83,36.19,36.22,36.28,36.47,36.48,36.94,37.11,37.7,37.75,38.01,38.27,38.88,42.94,43.26,43.27,43.27,43.3,43.36,43.38,43.48,43.58,43.75,43.75,43.86,43.91,43.94,43.97,44.12,44.31,46.38],"/wt/pick_up_and_transport|wt_1":[25.81,25.92,25.92,25.94,25.94,26.03,26.03,26.03,26.03,26.03,26.03,26.05,26.06,26.14],"/wt/pick_up_and_transport|wt_2":[29.09,29.2,29.2,29.2,29.2,29.22,29.31,29.31,29.31,29.42,29.42,29.44,29.44,29.45,29.53]}
ROUTE_POOL = {"WF_101":[[[["/hbw/unload","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/vgr/pick_up_and_transport","vgr_1"]],[["/ov/burn","ov_1"]],[["/ov/temper","ov_1"]],[["/wt/pick_up_and_transport","wt_1"]],[["/mm/mill","mm_1"]],[["/mm/deburr","mm_1"]],[["/sm/sort","sm_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/hbw/get_empty_bucket","hbw_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]],[[["/hbw/unload","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/vgr/pick_up_and_transport","vgr_1"]],[["/ov/burn","ov_1"]],[["/ov/temper","ov_1"]],[["/wt/pick_up_and_transport","wt_1"]],[["/mm/mill","mm_1"]],[["/mm/deburr","mm_1"]],[["/sm/sort","sm_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/hbw/get_empty_bucket","hbw_1"],["/vgr/pick_up_and_transport","vgr_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]]],"WF_102":[[[["/hbw/unload","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/ov/burn","ov_2"],["/wt/pick_up_and_transport","wt_2"]],[["/mm/drill","mm_2"]],[["/sm/transport","sm_2"]],[["/dm/lower","dm_2"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/hbw/get_empty_bucket","hbw_1"],["/vgr/pick_up_and_transport","vgr_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]],[[["/hbw/unload","hbw_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/ov/burn","ov_2"]],[["/mm/drill","mm_2"]],[["/sm/transport","sm_2"]],[["/dm/lower","dm_2"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/hbw/get_empty_bucket","hbw_1"],["/vgr/pick_up_and_transport","vgr_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]]],"WF_103":[[[["/hbw/unload","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/vgr/pick_up_and_transport","vgr_1"]],[["/ov/burn","ov_1"]],[["/ov/temper","ov_1"]],[["/wt/pick_up_and_transport","wt_1"]],[["/mm/mill","mm_1"]],[["/mm/deburr","mm_1"]],[["/sm/transport","sm_1"]],[["/pm/punch_recesses","pm_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/hbw/get_empty_bucket","hbw_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]],[[["/hbw/unload","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/vgr/pick_up_and_transport","vgr_1"]],[["/ov/burn","ov_1"]],[["/ov/temper","ov_1"]],[["/wt/pick_up_and_transport","wt_1"]],[["/mm/mill","mm_1"]],[["/mm/deburr","mm_1"]],[["/sm/transport","sm_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/hbw/get_empty_bucket","hbw_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]]],"WF_104":[[[["/hbw/unload","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/ov/burn","ov_2"]],[["/wt/pick_up_and_transport","wt_2"]],[["/sm/sort","sm_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/wt/pick_up_and_transport","wt_1"]],[["/mm/deburr","mm_1"]],[["/sm/transport","sm_1"]],[["/pm/punch_gill","pm_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/ov/burn","ov_2"]],[["/wt/pick_up_and_transport","wt_2"]],[["/mm/mill","mm_2"]],[["/sm/sort","sm_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]]],"WF_105":[[[["/hbw/unload","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/vgr/pick_up_and_transport","vgr_1"]],[["/ov/burn","ov_1"]],[["/wt/pick_up_and_transport","wt_1"]],[["/mm/deburr","mm_1"]],[["/sm/sort","sm_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/hbw/get_empty_bucket","hbw_1"],["/vgr/pick_up_and_transport","vgr_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]],[[["/hbw/unload","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/vgr/pick_up_and_transport","vgr_1"]],[["/ov/burn","ov_1"]],[["/wt/pick_up_and_transport","wt_1"]],[["/mm/deburr","mm_1"]],[["/sm/sort","sm_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]]],"WF_108":[[[["/hbw/unload","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/ov/burn","ov_2"]],[["/wt/pick_up_and_transport","wt_2"]],[["/mm/drill","mm_2"]],[["/mm/deburr","mm_2"]],[["/sm/sort","sm_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/hbw/get_empty_bucket","hbw_1"],["/vgr/pick_up_and_transport","vgr_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]]],"WF_109":[[[["/hbw/unload","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/ov/burn","ov_1"]],[["/ov/temper","ov_1"]],[["/wt/pick_up_and_transport","wt_1"]],[["/mm/mill","mm_1"]],[["/mm/deburr","mm_1"]],[["/sm/transport","sm_1"]],[["/pm/punch_ribbing","pm_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/hbw/get_empty_bucket","hbw_1"],["/vgr/pick_up_and_transport","vgr_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]],[[["/hbw/unload","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/vgr/pick_up_and_transport","vgr_1"]],[["/ov/burn","ov_1"]],[["/ov/temper","ov_1"]],[["/wt/pick_up_and_transport","wt_1"]],[["/mm/mill","mm_1"]],[["/mm/deburr","mm_1"]],[["/sm/transport","sm_1"]],[["/pm/punch_ribbing","pm_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/hbw/get_empty_bucket","hbw_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]]],"WF_1106":[[[["/hbw/unload","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/ov/burn","ov_2"]],[["/wt/pick_up_and_transport","wt_2"]],[["/mm/transport_from_to","mm_2"]],[["/sm/transport","sm_2"]],[["/dm/drill","dm_2"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/hbw/get_empty_bucket","hbw_1"],["/vgr/pick_up_and_transport","vgr_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]]],"WF_1107":[[[["/hbw/unload","hbw_2"]],[["/vgr/pick_up_and_transport","vgr_2"]],[["/hbw/store_empty_bucket","hbw_2"],["/vgr/pick_up_and_transport","vgr_1"]],[["/ov/burn","ov_1"]],[["/mm/transport_from_to","mm_1"]],[["/sm/transport","sm_1"]],[["/pm/punch_gill","pm_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hw/human_review","hw_1"]],[["/hbw/get_empty_bucket","hbw_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/vgr/pick_up_and_transport","vgr_1"]],[["/hbw/store","hbw_1"]]]]}
FAIL_RATES = {"/hbw/unload|hbw_2":0.0541,"/vgr/pick_up_and_transport|vgr_1":0.0441}
VARIANT_MIX = {"WF_101":4,"WF_102":5,"WF_103":5,"WF_104":3,"WF_105":4,"WF_108":3,"WF_109":3,"WF_1106":6,"WF_1107":4}


# Batch arrival process (empirical): initial batch size, then between-batch
# gaps and batch sizes sampled from the observed values; within-batch stagger
# ~ exponential with the observed mean.
_BATCH_SIZES = [9, 1, 5, 5, 2, 2, 2, 1, 6, 1, 3]
_BETWEEN_BATCH_GAPS = [997.0, 416.8, 496.3, 698.7, 136.2, 66.4, 288.1, 885.8, 130.0, 521.5]
_WITHIN_BATCH_MEAN = 1.38   # mean stagger between cases in a batch (s)
_BETWEEN_BATCH_MEAN = 431.0  # mean inter-batch gap (s) -> ~37 cases / 5461 s

# Failure service-time behaviour: hbw_2 unload failure -> immediate (0 s);
# vgr_1 transport failure -> normal transport time (sampled from ok pool).
_IMMEDIATE_FAIL = {("/hbw/unload", "hbw_2")}


def _sample_service(rng, act, res, failed):
    """Sample a service time for (act, res). SVC holds the empirical success
    service times. For failures: hbw_2 unload -> immediate (0 s); vgr_1
    transport -> normal transport time (sampled from the success pool)."""
    pool = SVC.get(f"{act}|{res}")
    if not pool:
        return 1.0
    if failed and (act, res) in _IMMEDIATE_FAIL:
        return 0.0
    return float(rng.choice(pool))


def _sample_variant(rng):
    variants = list(VARIANT_MIX.keys())
    w = np.array([VARIANT_MIX[v] for v in variants], dtype=float)
    return str(rng.choice(variants, p=w / w.sum()))


def _sample_route(rng, variant):
    routes = ROUTE_POOL.get(variant)
    if not routes:
        return []
    return routes[int(rng.integers(len(routes)))]


def _step_process(env, resources, case_id, variant, arrival, act, res,
                  t_req, failed, rng, rows):
    """Execute one step: request the resource (queued at t_req), wait for the
    grant, run the service, release, and record the row on completion."""
    req = resources[res].request()
    yield req
    grant = env.now
    dur = _sample_service(rng, act, res, failed)
    yield env.timeout(dur)
    resources[res].release(req)
    end = env.now
    rows.append({
        "case_id": case_id,
        "variant": variant,
        "activity": act,
        "resource": res,
        "case_arrival": arrival,
        "queue_enter": t_req,
        "time:timestamp": grant,
        "operation_end_time": end,
        "lifecycle:state": "failure" if failed else "success",
    })


def _run_case(env, resources, case_id, variant, arrival, rng, rows,
              failures_enabled):
    """Execute one case: walk its route phase by phase (fork/join)."""
    route = _sample_route(rng, variant)
    for phase in route:
        t_req = env.now  # all steps in the phase request at the same time
        # Determine which (if any) step in the phase fails.
        failed_idx = -1
        if failures_enabled:
            for i, (act, res) in enumerate(phase):
                p = FAIL_RATES.get(f"{act}|{res}", 0.0)
                if p > 0 and rng.random() < p:
                    failed_idx = i
                    break
        # Fork: start every step in parallel.
        procs = [env.process(_step_process(env, resources, case_id, variant,
                                           arrival, act, res, t_req,
                                           i == failed_idx, rng, rows))
                 for i, (act, res) in enumerate(phase)]
        # Join: wait for every step to complete.
        for pr in procs:
            yield pr
        # Terminal failure: abandon the case.
        if failed_idx >= 0:
            return


def _arrival_process(env, resources, rng, rows, failures_enabled,
                     rate_scale):
    """Generate cases in batches (empirical batch arrival process). The
    process advances simulation time via timeouts and releases each case at
    the current time (its case_arrival). Inter-batch gaps are exponential
    (mean 385 s) to match the observed arrival rate (~37 cases / 4657 s)."""
    case_counter = 0
    batch_idx = 0
    while True:
        size = _BATCH_SIZES[0] if batch_idx == 0 else int(rng.choice(_BATCH_SIZES))
        batch_idx += 1
        for j in range(size):
            if j > 0:
                yield env.timeout(rng.exponential(_WITHIN_BATCH_MEAN) / rate_scale)
            case_counter += 1
            variant = _sample_variant(rng)
            case_id = f"case_{case_counter}"
            env.process(_run_case(env, resources, case_id, variant, env.now,
                                  rng, rows, failures_enabled))
        gap = float(rng.choice(_BETWEEN_BATCH_GAPS))
        yield env.timeout(gap / rate_scale)


def run_single_replication(seed):
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)

    # Read knobs at call time.
    capacities = dict(RESOURCE_CAPACITIES)
    horizon = float(SIMULATION_TIME)
    rate_scale = float(ARRIVAL_RATE_SCALE) if ARRIVAL_RATE_SCALE else 1.0
    failures_enabled = bool(FAILURES_ENABLED)

    env = simpy.Environment()
    resources = {name: simpy.Resource(env, capacity=c)
                 for name, c in capacities.items()}
    rows = []
    env.process(_arrival_process(env, resources, rng, rows,
                                 failures_enabled, rate_scale))
    env.run(until=horizon)

    df = pd.DataFrame(rows, columns=[
        "case_id", "variant", "activity", "resource", "case_arrival",
        "queue_enter", "time:timestamp", "operation_end_time",
        "lifecycle:state"])
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print("rows:", len(df))
    print("cases:", df["case_id"].nunique())
    print("completed (has /hbw/store):",
          df[df["activity"] == "/hbw/store"]["case_id"].nunique())
    print("failures:", (df["lifecycle:state"] == "failure").sum())
    print("variant mix:")
    print(df.drop_duplicates("case_id")["variant"].value_counts().to_string())
