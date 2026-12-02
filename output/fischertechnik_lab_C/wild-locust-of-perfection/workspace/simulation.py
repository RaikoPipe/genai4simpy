"""
Discrete-Event Simulation of the manufacturing system.

Reproduces the behaviour observed in data/event_log.csv:
  - 9 product variants (WF_101..WF_1107)
  - Two production lines (track 1 / track 2) with shared hbw, hw, pm, dm, vgr resources
  - WF_104 quality rework loop
  - WF_1106 conditional routing variability
  - Failures and retries
"""

import random
import numpy as np
import pandas as pd
import simpy

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time by the harness)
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

SIMULATION_TIME = 5000.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ---------------------------------------------------------------------------
# Variant mix (fraction of cases per variant)
# ---------------------------------------------------------------------------
VARIANT_MIX = {
    "WF_101": 0.108,
    "WF_102": 0.135,
    "WF_103": 0.135,
    "WF_104": 0.081,
    "WF_105": 0.108,
    "WF_108": 0.081,
    "WF_109": 0.081,
    "WF_1106": 0.162,
    "WF_1107": 0.108,
}

# ---------------------------------------------------------------------------
# Service-time parameters: (activity, resource) -> (mean, std)
# ---------------------------------------------------------------------------
SERVICE_TIMES = {
    ("_hbw_unload", "hbw_2"): (36.18, 9.98),
    ("_vgr_pick_up_and_transport", "vgr_2"): (39.96, 4.12),
    ("_vgr_pick_up_and_transport", "vgr_1"): (34.47, 14.13),
    ("_hbw_store_empty_bucket", "hbw_2"): (37.01, 3.65),
    ("_hbw_get_empty_bucket", "hbw_1"): (38.38, 4.07),
    ("_hbw_store", "hbw_1"): (37.20, 3.30),
    ("_ov_burn", "ov_1"): (27.29, 5.34),
    ("_ov_burn", "ov_2"): (32.92, 5.21),
    ("_ov_temper", "ov_1"): (51.72, 0.49),
    ("_wt_pick_up_and_transport", "wt_1"): (26.00, 0.08),
    ("_wt_pick_up_and_transport", "wt_2"): (29.32, 0.12),
    ("_mm_mill", "mm_1"): (5.52, 0.45),
    ("_mm_mill", "mm_2"): (14.30, 0.18),
    ("_mm_deburr", "mm_1"): (18.08, 13.46),
    ("_mm_deburr", "mm_2"): (14.19, 0.08),
    ("_mm_drill", "mm_2"): (13.71, 8.47),
    ("_mm_transport_from_to", "mm_1"): (12.39, 0.0),
    ("_mm_transport_from_to", "mm_2"): (12.33, 0.12),
    ("_sm_sort", "sm_1"): (12.52, 0.90),
    ("_sm_sort", "sm_2"): (11.14, 4.20),
    ("_sm_transport", "sm_1"): (23.62, 12.28),
    ("_sm_transport", "sm_2"): (14.69, 0.25),
    ("_pm_punch_gill", "pm_1"): (26.56, 1.57),
    ("_pm_punch_recesses", "pm_1"): (23.75, 0.08),
    ("_pm_punch_ribbing", "pm_1"): (23.57, 0.23),
    ("_dm_lower", "dm_2"): (13.84, 0.01),
    ("_dm_drill", "dm_2"): (27.13, 9.47),
    ("_dm_cylindrical_drill", "dm_2"): (42.95, 3.87),
    ("_hw_human_review", "hw_1"): (41.30, 51.49),
}

# ---------------------------------------------------------------------------
# Failure rates per (activity, resource)
# ---------------------------------------------------------------------------
FAILURE_RATES = {
    ("_hw_human_review", "hw_1"): 0.06,   # ~6% failure rate
    ("_vgr_pick_up_and_transport", "vgr_1"): 0.03,
    ("_vgr_pick_up_and_transport", "vgr_2"): 0.02,
}

# ---------------------------------------------------------------------------
# Routing per variant: list of (activity, resource) tuples
# ---------------------------------------------------------------------------
ROUTING = {
    "WF_101": [
        ("_hbw_unload", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_2"),
        ("_hbw_store_empty_bucket", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_ov_burn", "ov_1"),
        ("_ov_temper", "ov_1"),
        ("_wt_pick_up_and_transport", "wt_1"),
        ("_mm_mill", "mm_1"),
        ("_mm_deburr", "mm_1"),
        ("_sm_sort", "sm_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hw_human_review", "hw_1"),
        ("_hbw_get_empty_bucket", "hbw_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hbw_store", "hbw_1"),
    ],
    "WF_102": [
        ("_hbw_unload", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_2"),
        ("_hbw_store_empty_bucket", "hbw_2"),
        ("_ov_burn", "ov_2"),
        ("_wt_pick_up_and_transport", "wt_2"),
        ("_mm_drill", "mm_2"),
        ("_sm_transport", "sm_2"),
        ("_dm_lower", "dm_2"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hw_human_review", "hw_1"),
        ("_hbw_get_empty_bucket", "hbw_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hbw_store", "hbw_1"),
    ],
    "WF_103": [
        ("_hbw_unload", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_2"),
        ("_hbw_store_empty_bucket", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_ov_burn", "ov_1"),
        ("_ov_temper", "ov_1"),
        ("_wt_pick_up_and_transport", "wt_1"),
        ("_mm_mill", "mm_1"),
        ("_mm_deburr", "mm_1"),
        ("_sm_transport", "sm_1"),
        ("_pm_punch_recesses", "pm_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hw_human_review", "hw_1"),
        ("_hbw_get_empty_bucket", "hbw_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hbw_store", "hbw_1"),
    ],
    "WF_104": [
        ("_hbw_unload", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_2"),
        ("_hbw_store_empty_bucket", "hbw_2"),
        ("_ov_burn", "ov_2"),
        ("_wt_pick_up_and_transport", "wt_2"),
        ("_sm_sort", "sm_2"),
        ("_vgr_pick_up_and_transport", "vgr_2"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_wt_pick_up_and_transport", "wt_1"),
        ("_mm_deburr", "mm_1"),
        ("_sm_transport", "sm_1"),
        ("_pm_punch_gill", "pm_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hw_human_review", "hw_1"),
        ("_hbw_get_empty_bucket", "hbw_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
    ],
    "WF_105": [
        ("_hbw_unload", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_2"),
        ("_hbw_store_empty_bucket", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_ov_burn", "ov_1"),
        ("_wt_pick_up_and_transport", "wt_1"),
        ("_mm_deburr", "mm_1"),
        ("_sm_sort", "sm_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hw_human_review", "hw_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hbw_get_empty_bucket", "hbw_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hbw_store", "hbw_1"),
    ],
    "WF_108": [
        ("_hbw_unload", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_2"),
        ("_hbw_store_empty_bucket", "hbw_2"),
        ("_ov_burn", "ov_2"),
        ("_wt_pick_up_and_transport", "wt_2"),
        ("_mm_drill", "mm_2"),
        ("_mm_deburr", "mm_2"),
        ("_sm_sort", "sm_2"),
        ("_vgr_pick_up_and_transport", "vgr_2"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hw_human_review", "hw_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hbw_get_empty_bucket", "hbw_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hbw_store", "hbw_1"),
    ],
    "WF_109": [
        ("_hbw_unload", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_2"),
        ("_hbw_store_empty_bucket", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_ov_burn", "ov_1"),
        ("_ov_temper", "ov_1"),
        ("_wt_pick_up_and_transport", "wt_1"),
        ("_mm_mill", "mm_1"),
        ("_mm_deburr", "mm_1"),
        ("_sm_transport", "sm_1"),
        ("_pm_punch_ribbing", "pm_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hw_human_review", "hw_1"),
        ("_hbw_get_empty_bucket", "hbw_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hbw_store", "hbw_1"),
    ],
    "WF_1106": [
        ("_hbw_unload", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_2"),
        ("_hbw_store_empty_bucket", "hbw_2"),
        ("_ov_burn", "ov_2"),
        ("_wt_pick_up_and_transport", "wt_2"),
        ("_mm_transport_from_to", "mm_2"),
        ("_sm_transport", "sm_2"),
        ("_dm_drill", "dm_2"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hw_human_review", "hw_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hbw_get_empty_bucket", "hbw_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hbw_store", "hbw_1"),
    ],
    "WF_1107": [
        ("_hbw_unload", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_2"),
        ("_hbw_store_empty_bucket", "hbw_2"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_ov_burn", "ov_1"),
        ("_mm_transport_from_to", "mm_1"),
        ("_sm_transport", "sm_1"),
        ("_pm_punch_gill", "pm_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hw_human_review", "hw_1"),
        ("_hbw_get_empty_bucket", "hbw_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_vgr_pick_up_and_transport", "vgr_1"),
        ("_hbw_store", "hbw_1"),
    ],
}

# WF_104 rework loop: additional steps after human review failure
WF_104_REWORK = [
    ("_vgr_pick_up_and_transport", "vgr_2"),
    ("_hbw_store_empty_bucket", "hbw_2"),
    ("_ov_burn", "ov_2"),
    ("_wt_pick_up_and_transport", "wt_2"),
    ("_mm_mill", "mm_2"),
    ("_sm_sort", "sm_2"),
    ("_vgr_pick_up_and_transport", "vgr_2"),
    ("_vgr_pick_up_and_transport", "vgr_1"),
    ("_vgr_pick_up_and_transport", "vgr_1"),
]

# WF_1106 alternative routing (conditional branch)
WF_1106_ALT = [
    ("_hbw_unload", "hbw_2"),
    ("_vgr_pick_up_and_transport", "vgr_2"),
    ("_hbw_store_empty_bucket", "hbw_2"),
    ("_ov_burn", "ov_2"),
    ("_mm_mill", "mm_2"),
    ("_sm_transport", "sm_2"),
    ("_dm_drill", "dm_2"),
    ("_vgr_pick_up_and_transport", "vgr_1"),
    ("_hw_human_review", "hw_1"),
    ("_vgr_pick_up_and_transport", "vgr_1"),
    ("_hbw_get_empty_bucket", "hbw_1"),
    ("_vgr_pick_up_and_transport", "vgr_1"),
    ("_hbw_store", "hbw_1"),
]

# Probability of taking the alternative WF_1106 routing
WF_1106_ALT_PROB = 0.2

# Probability of WF_104 rework loop after human review failure
WF_104_REWORK_PROB = 0.3


def _sample_service_time(activity, resource, rng):
    """Sample a service time from the fitted distribution."""
    key = (activity, resource)
    if key in SERVICE_TIMES:
        mean, std = SERVICE_TIMES[key]
        # Use log-normal to keep positive values
        if std < 0.01:
            return max(0.1, mean)
        # Convert to log-normal parameters
        sigma = np.sqrt(np.log(1 + (std / mean) ** 2))
        mu = np.log(mean) - sigma ** 2 / 2
        return max(0.1, rng.lognormal(mu, sigma))
    return max(0.1, rng.exponential(10.0))


def _pick_variant(rng):
    """Pick a variant based on the variant mix."""
    variants = list(VARIANT_MIX.keys())
    probs = np.array([VARIANT_MIX[v] for v in variants])
    probs /= probs.sum()
    return rng.choice(variants, p=probs)


def _get_routing(variant, rng):
    """Get the routing for a variant, with conditional branches."""
    if variant == "WF_1106" and rng.random() < WF_1106_ALT_PROB:
        return list(WF_1106_ALT)
    return list(ROUTING[variant])


def run_single_replication(seed: int) -> pd.DataFrame:
    """Run one replication of the simulation and return the event log."""
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    capacities = RESOURCE_CAPACITIES

    # Seed RNGs
    rng = np.random.default_rng(seed)
    random.seed(seed)

    env = simpy.Environment()

    # Create resources
    resources = {name: simpy.Resource(env, capacity=cap) for name, cap in capacities.items()}

    # Event log
    events = []
    case_counter = [0]

    def _log_event(case_id, variant, activity, resource, case_arrival,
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

    def _process_case(case_id, variant, case_arrival, routing):
        """Process a single case through its routing."""
        for i, (activity, resource) in enumerate(routing):
            if env.now >= sim_time:
                return
            res = resources[resource]
            queue_enter = env.now
            req = res.request()
            yield req
            start = env.now

            # Sample service time
            dur = _sample_service_time(activity, resource, rng)

            # Check for failure
            failed = False
            if failures_enabled:
                fail_rate = FAILURE_RATES.get((activity, resource), 0.0)
                if rng.random() < fail_rate:
                    failed = True

            yield env.timeout(dur)
            end = env.now
            res.release(req)

            state = "failure" if failed else "success"
            _log_event(case_id, variant, activity, resource, case_arrival,
                       queue_enter, start, end, state)

            # Handle WF_104 rework loop
            if (variant == "WF_104" and activity == "_hw_human_review"
                    and failed and rng.random() < WF_104_REWORK_PROB):
                # Append rework steps
                for r_act, r_res in WF_104_REWORK:
                    if env.now >= sim_time:
                        return
                    r_res_obj = resources[r_res]
                    r_qe = env.now
                    r_req = r_res_obj.request()
                    yield r_req
                    r_start = env.now
                    r_dur = _sample_service_time(r_act, r_res, rng)
                    r_failed = False
                    if failures_enabled:
                        r_fail_rate = FAILURE_RATES.get((r_act, r_res), 0.0)
                        if rng.random() < r_fail_rate:
                            r_failed = True
                    yield env.timeout(r_dur)
                    r_end = env.now
                    r_res_obj.release(r_req)
                    r_state = "failure" if r_failed else "success"
                    _log_event(case_id, variant, r_act, r_res, case_arrival,
                               r_qe, r_start, r_end, r_state)
                return

            # If failed and not rework, stop the case (scrap)
            if failed:
                return

    def _arrival_process():
        """Generate case arrivals."""
        # Initial WIP: 9 cases at t≈0-8s (one per variant)
        initial_variants = ["WF_101", "WF_102", "WF_103", "WF_104", "WF_105",
                            "WF_1106", "WF_1107", "WF_108", "WF_109"]
        for i, variant in enumerate(initial_variants):
            case_counter[0] += 1
            case_id = f"case_{case_counter[0]}"
            arrival_time = i * 0.9
            routing = _get_routing(variant, rng)
            env.process(_process_case(case_id, variant, arrival_time, routing))

        # Ongoing arrivals: batch Poisson process
        # Observed: ~28 cases over ~4650s after initial 9, rate ≈ 0.006 cases/s
        # Arrivals are bursty: batches of 1-5 cases with inter-batch gaps ~400s
        base_rate = 0.006  # cases/s (overall rate after initial WIP)
        rate = base_rate * arrival_scale
        while True:
            # Inter-batch gap: exponential with mean ~400s
            gap = rng.exponential(400.0 / arrival_scale)
            yield env.timeout(gap)
            if env.now >= sim_time:
                return
            # Batch size: 1-5 cases (geometric-like)
            batch_size = 1
            for _ in range(4):
                if rng.random() < 0.4:
                    batch_size += 1
            for _ in range(batch_size):
                if env.now >= sim_time:
                    return
                case_counter[0] += 1
                case_id = f"case_{case_counter[0]}"
                variant = _pick_variant(rng)
                routing = _get_routing(variant, rng)
                env.process(_process_case(case_id, variant, env.now, routing))
                # Small gap within batch
                if _ < batch_size - 1:
                    yield env.timeout(rng.exponential(1.0))

    env.process(_arrival_process())
    env.run(until=sim_time)

    df = pd.DataFrame(events)
    if df.empty:
        df = pd.DataFrame(columns=["case_id", "variant", "activity", "resource",
                                    "case_arrival", "queue_enter", "time:timestamp",
                                    "operation_end_time", "lifecycle:state"])
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Events: {len(df)}")
    print(f"Cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"Time range: {df['time:timestamp'].min():.2f} - {df['operation_end_time'].max():.2f}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
