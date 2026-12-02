
"""
Discrete-event simulation of the manufacturing system from event_log.csv.

Model structure:
- Cases arrive according to a lognormal inter-arrival process.
- Each case follows a routing determined by its variant.
- Activities are performed by specific resources (capacity 1 each).
- Some activities run in parallel (e.g., store_empty_bucket + burn).
- Failures occur with activity-specific probabilities; failed attempts are retried.
- Service times follow lognormal distributions fitted from the data.
"""

import random
import numpy as np
import pandas as pd
import simpy
from scipy import stats

# ============================================================
# MODULE-LEVEL KNOBS (read at call time inside run_single_replication)
# ============================================================

RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1,
    "vgr_1": 1, "vgr_2": 1,
    "ov_1": 1, "ov_2": 1,
    "wt_1": 1, "wt_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "dm_2": 1,
    "hw_1": 1,
    "pm_1": 1,
}

SIMULATION_TIME = 5500.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# ============================================================
# SERVICE TIME DISTRIBUTIONS (per activity, fitted from data)
# ============================================================
# Format: (dist_type, params) where params are for scipy.stats
SERVICE_DISTRIBUTIONS = {
    "/hbw/unload": ("lognorm", (1.755, 0, 26.145)),
    "/vgr/pick_up_and_transport": ("lognorm", (0.398, 0, 35.586)),
    "/hbw/store_empty_bucket": ("lognorm", (0.243, 0, 36.175)),
    "/ov/burn": ("lognorm", (0.452, 0, 29.182)),
    "/ov/temper": ("lognorm", (0.024, 0, 52.672)),
    "/wt/pick_up_and_transport": ("lognorm", (0.059, 0, 27.271)),
    "/mm/mill": ("lognorm", (0.448, 0, 6.794)),
    "/mm/deburr": ("lognorm", (0.040, 0, 14.382)),
    "/sm/sort": ("lognorm", (0.414, 0, 12.599)),
    "/mm/drill": ("lognorm", (0.533, 0, 9.777)),
    "/hbw/get_empty_bucket": ("lognorm", (0.118, 0, 39.120)),
    "/sm/transport": ("lognorm", (0.289, 0, 18.950)),
    "/dm/lower": ("lognorm", (0.007, 0, 13.933)),
    "/hw/human_review": ("lognorm", (1.785, 0, 6.050)),
    "/hbw/store": ("lognorm", (0.071, 0, 37.634)),
    "/pm/punch_recesses": ("lognorm", (0.007, 0, 23.346)),
    "/dm/cylindrical_drill": ("lognorm", (0.078, 0, 30.727)),
    "/pm/punch_gill": ("lognorm", (0.014, 0, 27.748)),
    "/pm/punch_ribbing": ("lognorm", (0.123, 0, 24.550)),
    "/mm/transport_from_to": ("lognorm", (0.309, 0, 14.901)),
}

# ============================================================
# FAILURE RATES (per activity, from observed data)
# ============================================================
FAILURE_RATES = {
    "/hbw/store_empty_bucket": 2/37,
    "/hbw/unload": 2/38,
    "/vgr/pick_up_and_transport": 1/127,
    "/wt/pick_up_and_transport": 4/41,
}

# ============================================================
# INTER-ARRIVAL DISTRIBUTION
# ============================================================
IA_SHAPE, IA_LOC, IA_SCALE = 0.982, 0.0, 119.338

# ============================================================
# ROUTING DEFINITIONS
# Each variant is a list of steps. Each step is either:
#   - A single activity: (activity, resource)
#   - Parallel activities: [("parallel", [(activity, resource), ...])]
# ============================================================

# Variant probabilities (from observed data)
# Main variants (simplified from 26 unique sequences to canonical routes)
VARIANT_DEFS = {
    # Variant A: mill -> deburr -> transport -> punch_recesses -> review (4 cases)
    "A": {
        "prob": 4/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/ov/temper", "ov_2"),
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/mill", "mm_2"),
            ("/mm/deburr", "mm_1"),
            ("/sm/transport", "sm_1"),
            ("/pm/punch_recesses", "pm_1"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
        ]
    },
    # Variant B: mill -> deburr -> transport -> punch_ribbing -> review (3 cases)
    "B": {
        "prob": 3/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/ov/temper", "ov_2"),
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/mill", "mm_2"),
            ("/mm/deburr", "mm_1"),
            ("/sm/transport", "sm_1"),
            ("/pm/punch_ribbing", "pm_1"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
        ]
    },
    # Variant C: mill -> deburr -> sort -> review (3 cases)
    "C": {
        "prob": 3/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/ov/temper", "ov_2"),
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/mill", "mm_2"),
            ("/mm/deburr", "mm_1"),
            ("/sm/sort", "sm_2"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
        ]
    },
    # Variant D: drill -> transport -> lower -> review -> store (2 cases)
    "D": {
        "prob": 2/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/drill", "mm_2"),
            ("/sm/transport", "sm_2"),
            ("/dm/lower", "dm_2"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
            [("parallel", [
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/hbw/get_empty_bucket", "hbw_1"),
            ])],
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hbw/store", "hbw_1"),
        ]
    },
    # Variant E: drill -> deburr -> sort -> review -> store (2 cases)
    "E": {
        "prob": 2/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/drill", "mm_2"),
            ("/mm/deburr", "mm_1"),
            ("/sm/sort", "sm_2"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
            [("parallel", [
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/hbw/get_empty_bucket", "hbw_1"),
            ])],
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hbw/store", "hbw_1"),
        ]
    },
    # Variant F: mill -> deburr -> sort -> review -> store (2 cases)
    "F": {
        "prob": 2/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/mill", "mm_2"),
            ("/mm/deburr", "mm_1"),
            ("/sm/sort", "sm_2"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
            [("parallel", [
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/hbw/get_empty_bucket", "hbw_1"),
            ])],
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hbw/store", "hbw_1"),
        ]
    },
    # Variant G: truncated/unload only (2 cases - treat as real behavior)
    "G": {
        "prob": 2/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
        ]
    },
    # Variant H: mill -> deburr -> sort (2 cases - truncated)
    "H": {
        "prob": 2/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/mill", "mm_2"),
            ("/mm/deburr", "mm_1"),
            ("/sm/sort", "sm_2"),
        ]
    },
    # Variant I: burn only (1 case - truncated)
    "I": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/ov/burn", "ov_2"),
            ])],
        ]
    },
    # Variant J: burn only (1 case - truncated)
    "J": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/ov/burn", "ov_2"),
            ])],
        ]
    },
    # Variant K: complex with punch_gill (1 case)
    "K": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/mill", "mm_2"),
            ("/sm/sort", "sm_2"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/deburr", "mm_1"),
            ("/sm/transport", "sm_1"),
            ("/pm/punch_gill", "pm_1"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            [("parallel", [
                ("/hbw/get_empty_bucket", "hbw_1"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
            ])],
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hbw/store", "hbw_1"),
        ]
    },
    # Variant L: drill -> transport -> lower -> store_empty_bucket -> review (1 case)
    "L": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/wt/pick_up_and_transport", "wt_2"),
            ])],
            ("/mm/drill", "mm_2"),
            ("/sm/transport", "sm_2"),
            ("/dm/lower", "dm_2"),
            ("/hbw/store_empty_bucket", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
        ]
    },
    # Variant M: transport_from_to -> transport -> punch_ribbing -> review -> store (1 case)
    "M": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/transport_from_to", "mm_2"),
            ("/sm/transport", "sm_1"),
            ("/pm/punch_ribbing", "pm_1"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
            [("parallel", [
                ("/hbw/get_empty_bucket", "hbw_1"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
            ])],
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hbw/store", "hbw_1"),
        ]
    },
    # Variant N: drill -> transport -> lower (1 case - truncated)
    "N": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/drill", "mm_2"),
            ("/sm/transport", "sm_2"),
            ("/dm/lower", "dm_2"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
        ]
    },
    # Variant O: drill -> cylindrical_drill -> review -> store (1 case)
    "O": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/drill", "mm_2"),
            ("/sm/transport", "sm_2"),
            ("/dm/cylindrical_drill", "dm_2"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
        ]
    },
    # Variant P: transport_from_to -> transport -> cylindrical_drill -> review -> store (1 case)
    "P": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/transport_from_to", "mm_2"),
            ("/sm/transport", "sm_1"),
            ("/dm/cylindrical_drill", "dm_2"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
            [("parallel", [
                ("/hbw/get_empty_bucket", "hbw_1"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
            ])],
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hbw/store", "hbw_1"),
        ]
    },
    # Variant Q: mill -> sort -> review -> store (1 case)
    "Q": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/mill", "mm_2"),
            ("/sm/sort", "sm_2"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
            [("parallel", [
                ("/hbw/get_empty_bucket", "hbw_1"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
            ])],
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hbw/store", "hbw_1"),
        ]
    },
    # Variant R: drill -> deburr -> sort -> review (1 case)
    "R": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/drill", "mm_2"),
            ("/mm/deburr", "mm_1"),
            ("/sm/sort", "sm_2"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
        ]
    },
    # Variant S: mill -> transport -> punch_ribbing -> review (1 case)
    "S": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/ov/temper", "ov_2"),
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/mill", "mm_2"),
            ("/mm/deburr", "mm_1"),
            ("/sm/transport", "sm_1"),
            ("/pm/punch_ribbing", "pm_1"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
        ]
    },
    # Variant T: mill -> transport -> punch_recesses -> review -> store (1 case)
    "T": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/mill", "mm_2"),
            ("/sm/transport", "sm_1"),
            ("/pm/punch_recesses", "pm_1"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
            [("parallel", [
                ("/hbw/get_empty_bucket", "hbw_1"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
            ])],
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hbw/store", "hbw_1"),
        ]
    },
    # Variant U: transport_from_to -> transport -> cylindrical_drill -> review -> store (1 case)
    "U": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/transport_from_to", "mm_2"),
            ("/sm/transport", "sm_1"),
            ("/dm/cylindrical_drill", "dm_2"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
            [("parallel", [
                ("/hbw/get_empty_bucket", "hbw_1"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
            ])],
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hbw/store", "hbw_1"),
        ]
    },
    # Variant V: mill -> sort -> punch_gill -> review -> store (1 case)
    "V": {
        "prob": 1/38,
        "steps": [
            ("/hbw/unload", "hbw_2"),
            ("/vgr/pick_up_and_transport", "vgr_2"),
            [("parallel", [
                ("/hbw/store_empty_bucket", "hbw_2"),
                ("/ov/burn", "ov_2"),
            ])],
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/mill", "mm_2"),
            ("/sm/sort", "sm_2"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/wt/pick_up_and_transport", "wt_2"),
            ("/mm/deburr", "mm_1"),
            ("/sm/transport", "sm_1"),
            ("/pm/punch_gill", "pm_1"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hw/human_review", "hw_1"),
            ("/vgr/pick_up_and_transport", "vgr_1"),
            [("parallel", [
                ("/hbw/get_empty_bucket", "hbw_1"),
                ("/vgr/pick_up_and_transport", "vgr_1"),
            ])],
            ("/vgr/pick_up_and_transport", "vgr_1"),
            ("/hbw/store", "hbw_1"),
        ]
    },
}

# Build variant selection table
VARIANT_NAMES = sorted(VARIANT_DEFS.keys())
VARIANT_PROBS = [VARIANT_DEFS[v]["prob"] for v in VARIANT_NAMES]


def sample_service_time(activity, rng):
    """Sample a service time for the given activity."""
    dist_type, params = SERVICE_DISTRIBUTIONS[activity]
    if dist_type == "lognorm":
        shape, loc, scale = params
        return rng.lognormal(mean=np.log(scale) - 0.5 * shape**2, sigma=shape) + loc
    elif dist_type == "uniform":
        return rng.uniform(*params)
    else:
        return params[0]


def should_fail(activity, rng):
    """Determine if an activity attempt fails."""
    if not FAILURES_ENABLED:
        return False
    rate = FAILURE_RATES.get(activity, 0.0)
    return rng.random() < rate


def execute_step(env, activity, resource, res_dict, case_id, variant, case_arrival, event_log, rng):
    """Execute a single step with failure/retry logic."""
    queue_enter = env.now
    with res_dict[resource].request() as req:
        yield req
        service_start = env.now
        duration = sample_service_time(activity, rng)
        yield env.timeout(duration)
        service_end = env.now
        
        failed = should_fail(activity, rng)
        state = "failure" if failed else "success"
        
        event_log.append({
            "case_id": case_id,
            "variant": variant,
            "activity": activity,
            "resource": resource,
            "case_arrival": case_arrival,
            "queue_enter": queue_enter,
            "time:timestamp": service_start,
            "operation_end_time": service_end,
            "lifecycle:state": state,
        })
        
        if failed:
            # Retry after a short delay
            retry_delay = rng.uniform(5, 15)
            yield env.timeout(retry_delay)
            # Retry the same step
            queue_enter = env.now
            with res_dict[resource].request() as req:
                yield req
                service_start = env.now
                duration = sample_service_time(activity, rng)
                yield env.timeout(duration)
                service_end = env.now
                event_log.append({
                    "case_id": case_id,
                    "variant": variant,
                    "activity": activity,
                    "resource": resource,
                    "case_arrival": case_arrival,
                    "queue_enter": queue_enter,
                    "time:timestamp": service_start,
                    "operation_end_time": service_end,
                    "lifecycle:state": "success",
                })


def run_case(env, case_id, variant, case_arrival, res_dict, event_log, rng):
    """Run a single case through its routing."""
    steps = VARIANT_DEFS[variant]["steps"]
    
    for step in steps:
        if isinstance(step, tuple):
            # Single activity
            activity, resource = step
            yield execute_step(env, activity, resource, res_dict, case_id, variant, case_arrival, event_log, rng)
        elif isinstance(step, list) and step[0][0] == "parallel":
            # Parallel activities
            parallel_activities = step[0][1]
            processes = []
            for activity, resource in parallel_activities:
                proc = env.process(execute_step(env, activity, resource, res_dict, case_id, variant, case_arrival, event_log, rng))
                processes.append(proc)
            yield simpy.AllOf(env, processes)


def run_single_replication(seed):
    """Run a single replication of the simulation."""
    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    
    # Create environment
    env = simpy.Environment()
    
    # Create resources
    res_dict = {}
    for name, cap in RESOURCE_CAPACITIES.items():
        res_dict[name] = simpy.Resource(env, capacity=cap)
    
    # Event log
    event_log = []
    
    # Case counter
    case_counter = [0]
    
    def arrival_process():
        """Generate cases according to the inter-arrival distribution."""
        while True:
            case_counter[0] += 1
            case_id = f"case_{case_counter[0]}"
            case_arrival = env.now
            
            # Select variant
            variant = rng.choice(VARIANT_NAMES, p=VARIANT_PROBS)
            
            # Start the case
            env.process(run_case(env, case_id, variant, case_arrival, res_dict, event_log, rng))
            
            # Schedule next arrival
            ia = rng.lognormal(mean=np.log(IA_SCALE) - 0.5 * IA_SHAPE**2, sigma=IA_SHAPE)
            ia = ia / arrival_scale
            yield env.timeout(ia)
    
    env.process(arrival_process())
    env.run(until=sim_time)
    
    return pd.DataFrame(event_log)


if __name__ == "__main__":
    # Quick validation
    df = run_single_replication(42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Activities: {df['activity'].nunique()}")
    print(f"Resources: {df['resource'].nunique()}")
    print(f"Failures: {(df['lifecycle:state'] == 'failure').sum()}")
    
    # Compare with observed data
    orig_df = pd.read_csv('data/event_log.csv')
    orig_df['time:timestamp'] = pd.to_datetime(orig_df['time:timestamp'], format='mixed')
    orig_df['operation_end_time'] = pd.to_datetime(orig_df['operation_end_time'], format='mixed')
    t_min = orig_df['time:timestamp'].min()
    orig_df['ts_seconds'] = (orig_df['time:timestamp'] - t_min).dt.total_seconds()
    orig_df['end_seconds'] = (orig_df['operation_end_time'] - t_min).dt.total_seconds()
    orig_df['activity'] = orig_df['concept:name']
    orig_df['resource'] = orig_df['org:resource']
    
    starts = orig_df[orig_df['lifecycle:transition'] == 'start'].copy()
    starts['duration'] = starts['end_seconds'] - starts['ts_seconds']
    starts = starts[starts['duration'] > 0]
    
    print(f"\nObserved: {len(starts)} start events, {starts['case'].nunique()} cases")
    print(f"Simulated: {len(df)} events, {df['case_id'].nunique()} cases")
    
    # Compare service times
    print("\nService time comparison (mean):")
    for act in sorted(df['activity'].unique()):
        sim_mean = df[df['activity'] == act]['operation_end_time'].mean() - df[df['activity'] == act]['time:timestamp'].mean()
        obs_mean = starts[starts['activity'] == act]['duration'].mean()
        print(f"  {act}: sim={sim_mean:.1f}s, obs={obs_mean:.1f}s")
