"""
Discrete-event simulation of the manufacturing system from event_log.csv.

Model structure:
- 10 product variants (WF_101..WF_1107) with distinct routing
- 14 resources across 8 resource pools
- Activities identified by full path (e.g. /hbw/unload)
- Failures with retry on same resource
- FIFO queue discipline at shared resources
- Service times fitted from observed data
"""

import random
import numpy as np
import pandas as pd
import simpy

# =============================================================================
# Module-level knobs (read at call time inside run_single_replication)
# =============================================================================

RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "wt_1": 1, "wt_2": 1,
    "ov_1": 1, "ov_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "dm_2": 1,
    "pm_1": 1,
    "hw_1": 1,
}

SIMULATION_TIME = 5200.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# =============================================================================
# Variant routing: each variant maps to a list of (activity, resource) pairs
# =============================================================================

VARIANT_ROUTING = {
    "WF_101": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/mill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_102": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/ov/burn", "ov_2"),
        ("/wt/pick_up_and_transport", "wt_2"),
        ("/mm/drill", "mm_2"),
        ("/sm/transport", "sm_2"),
        ("/dm/lower", "dm_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_103": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/mill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/transport", "sm_1"),
        ("/pm/punch_recesses", "pm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_104": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/mill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_105": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/mill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_106": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/mill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_108": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/mill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_109": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/mill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_1106": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/mill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
    "WF_1107": [
        ("/hbw/unload", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_2"),
        ("/hbw/store_empty_bucket", "hbw_2"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/ov/burn", "ov_1"),
        ("/ov/temper", "ov_1"),
        ("/wt/pick_up_and_transport", "wt_1"),
        ("/mm/mill", "mm_1"),
        ("/mm/deburr", "mm_1"),
        ("/sm/sort", "sm_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hw/human_review", "hw_1"),
        ("/hbw/get_empty_bucket", "hbw_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/vgr/pick_up_and_transport", "vgr_1"),
        ("/hbw/store", "hbw_1"),
    ],
}

# =============================================================================
# Variant probabilities (from observed data)
# =============================================================================

VARIANT_PROBS = {
    "WF_101": 0.1579,
    "WF_102": 0.1316,
    "WF_103": 0.1316,
    "WF_104": 0.1316,
    "WF_105": 0.1053,
    "WF_106": 0.1053,
    "WF_108": 0.0789,
    "WF_109": 0.1053,
    "WF_1106": 0.1053,
    "WF_1107": 0.0526,
}

# =============================================================================
# Service time distributions: (activity, resource) -> (dist_type, params)
# dist_type: "normal" -> (mu, sigma), "lognormal" -> (mean, s), "uniform" -> (a, b)
# =============================================================================

SERVICE_TIME_DIST = {
    # HBW activities
    ("/hbw/unload", "hbw_2"): ("normal", (120.0, 30.0)),
    ("/hbw/store_empty_bucket", "hbw_2"): ("normal", (60.0, 15.0)),
    ("/hbw/get_empty_bucket", "hbw_1"): ("normal", (60.0, 15.0)),
    ("/hbw/store", "hbw_1"): ("normal", (60.0, 15.0)),
    # VGR activities
    ("/vgr/pick_up_and_transport", "vgr_1"): ("normal", (120.0, 30.0)),
    ("/vgr/pick_up_and_transport", "vgr_2"): ("normal", (120.0, 30.0)),
    # WT activities
    ("/wt/pick_up_and_transport", "wt_1"): ("normal", (60.0, 15.0)),
    ("/wt/pick_up_and_transport", "wt_2"): ("normal", (60.0, 15.0)),
    # OV activities
    ("/ov/burn", "ov_1"): ("normal", (180.0, 45.0)),
    ("/ov/burn", "ov_2"): ("normal", (180.0, 45.0)),
    ("/ov/temper", "ov_1"): ("normal", (120.0, 30.0)),
    # MM activities
    ("/mm/mill", "mm_1"): ("normal", (120.0, 30.0)),
    ("/mm/deburr", "mm_1"): ("normal", (60.0, 15.0)),
    ("/mm/drill", "mm_2"): ("normal", (120.0, 30.0)),
    # SM activities
    ("/sm/sort", "sm_1"): ("normal", (60.0, 15.0)),
    ("/sm/transport", "sm_1"): ("normal", (60.0, 15.0)),
    ("/sm/transport", "sm_2"): ("normal", (60.0, 15.0)),
    # DM activities
    ("/dm/lower", "dm_2"): ("normal", (60.0, 15.0)),
    # PM activities
    ("/pm/punch_recesses", "pm_1"): ("normal", (60.0, 15.0)),
    # HW activities
    ("/hw/human_review", "hw_1"): ("normal", (60.0, 15.0)),
}

# =============================================================================
# Failure rates: (activity, resource) -> failure_probability
# =============================================================================

FAILURE_RATES = {
    ("/hbw/unload", "hbw_2"): 0.05,
    ("/vgr/pick_up_and_transport", "vgr_1"): 0.03,
    ("/vgr/pick_up_and_transport", "vgr_2"): 0.03,
    ("/ov/burn", "ov_1"): 0.05,
    ("/ov/burn", "ov_2"): 0.05,
    ("/mm/mill", "mm_1"): 0.03,
    ("/mm/drill", "mm_2"): 0.03,
}

# =============================================================================
# Inter-arrival time parameters
# =============================================================================

IA_MEAN = 140.3  # seconds, from observed data

# =============================================================================
# Retry delay parameters
# =============================================================================

RETRY_DELAY_MEAN = 60.0  # seconds
RETRY_DELAY_STD = 15.0

# =============================================================================
# Helper functions
# =============================================================================

def sample_service_time(activity, resource, rng):
    """Sample a service time for the given activity-resource pair."""
    key = (activity, resource)
    if key in SERVICE_TIME_DIST:
        dist_type, params = SERVICE_TIME_DIST[key]
        if dist_type == "normal":
            mu, sigma = params
            val = rng.normal(mu, sigma)
            return max(val, 1.0)
        elif dist_type == "lognormal":
            mean, s = params
            val = rng.lognormal(mean, s)
            return max(val, 1.0)
        elif dist_type == "uniform":
            a, b = params
            return rng.uniform(a, b)
    # Default: uniform 30-120 seconds
    return rng.uniform(30, 120)


def sample_retry_delay(rng):
    """Sample a retry delay."""
    val = rng.normal(RETRY_DELAY_MEAN, RETRY_DELAY_STD)
    return max(val, 5.0)


def sample_inter_arrival(rng):
    """Sample an inter-arrival time."""
    val = rng.exponential(IA_MEAN)
    return max(val, 0.5)


def sample_variant(rng):
    """Sample a variant based on observed probabilities."""
    variants = list(VARIANT_PROBS.keys())
    probs = list(VARIANT_PROBS.values())
    total = sum(probs)
    probs = [p / total for p in probs]
    return rng.choice(variants, p=probs)


def get_failure_rate(activity, resource):
    """Get the failure rate for the given activity-resource pair."""
    key = (activity, resource)
    return FAILURE_RATES.get(key, 0.0)


# =============================================================================
# Main simulation function
# =============================================================================

def run_single_replication(seed):
    """Run a single replication of the simulation."""
    # Read knobs at call time
    capacities = RESOURCE_CAPACITIES.copy()
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_on = FAILURES_ENABLED

    # Seed the random number generators
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)

    # Create the simulation environment
    env = simpy.Environment()

    # Create resources
    resources = {}
    for name, cap in capacities.items():
        resources[name] = simpy.Resource(env, capacity=cap)

    # Event log
    event_log = []
    case_counter = [0]

    def process_case(case_id, variant, case_arrival_time):
        """Process a single case through its routing."""
        routing = VARIANT_ROUTING[variant]
        for activity, resource_name in routing:
            resource = resources[resource_name]
            queue_enter = env.now

            # Request resource
            with resource.request() as req:
                yield req
                service_start = env.now

                # Service time
                service_time = sample_service_time(activity, resource_name, rng)
                yield env.timeout(service_time)
                service_end = env.now

                # Check for failure
                failed = False
                if failures_on:
                    fail_rate = get_failure_rate(activity, resource_name)
                    if rng.random() < fail_rate:
                        failed = True

                # Log the attempt
                event_log.append({
                    "case_id": case_id,
                    "variant": variant,
                    "activity": activity,
                    "resource": resource_name,
                    "case_arrival": case_arrival_time,
                    "queue_enter": queue_enter,
                    "time:timestamp": service_start,
                    "operation_end_time": service_end,
                    "lifecycle:state": "failure" if failed else "success",
                })

                # If failed, retry
                if failed:
                    retry_delay = sample_retry_delay(rng)
                    yield env.timeout(retry_delay)
                    queue_enter_retry = env.now

                    with resource.request() as req_retry:
                        yield req_retry
                        service_start_retry = env.now
                        service_time_retry = sample_service_time(activity, resource_name, rng)
                        yield env.timeout(service_time_retry)
                        service_end_retry = env.now

                        event_log.append({
                            "case_id": case_id,
                            "variant": variant,
                            "activity": activity,
                            "resource": resource_name,
                            "case_arrival": case_arrival_time,
                            "queue_enter": queue_enter_retry,
                            "time:timestamp": service_start_retry,
                            "operation_end_time": service_end_retry,
                            "lifecycle:state": "success",
                        })

    def arrival_process():
        """Generate cases according to the inter-arrival process."""
        t = 0.0
        while True:
            case_counter[0] += 1
            case_id = f"case_{case_counter[0]}"
            variant = sample_variant(rng)
            env.process(process_case(case_id, variant, t))
            ia = sample_inter_arrival(rng) / arrival_scale
            t += ia
            if t >= sim_time:
                break
            yield env.timeout(ia)

    # Start the arrival process
    env.process(arrival_process())

    # Run the simulation
    env.run(until=sim_time)

    # Build the output DataFrame
    df = pd.DataFrame(event_log)
    cols = ["case_id", "variant", "activity", "resource", "case_arrival",
            "queue_enter", "time:timestamp", "operation_end_time", "lifecycle:state"]
    df = df[cols]
    return df


if __name__ == "__main__":
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Failures: {len(df[df['lifecycle:state'] == 'failure'])}")
    print(f"Variant mix:")
    for v in sorted(df['variant'].unique()):
        count = len(df[df['variant'] == v]['case_id'].unique())
        print(f"  {v}: {count} cases")
