"""
Discrete-event simulation of a multi-variant manufacturing system.

Reproduces the behaviour observed in data/event_log.csv:
  * 9 product variants (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108,
    WF_109, WF_1106, WF_1107), each a DAG of activities on single-capacity
    machines.
  * Two shop floors: floor-1 variants use mm_1/ov_1/pm_1/sm_1/wt_1,
    floor-2 variants use mm_2/ov_2/sm_2/wt_2/dm_2.  Shared resources are
    hbw_1, hbw_2, hw_1, vgr_1, vgr_2.
  * Each case has a main workpiece chain plus two non-blocking side tasks
    (store_empty_bucket on hbw_2, get_empty_bucket on hbw_1).
  * WF_104 has a conditional rework loop (after human_review the case may
    go back through burn -> mill -> sort -> ... with ~33% probability).
  * Rare terminal failures: pick_up_and_transport on vgr_1 (~4.4%) and
    unload on hbw_2 (~5.4%).  A failed attempt ends the case.
  * Cases arrive in batches (bursts of 1-7 cases released within a few
    seconds, separated by gaps of ~135-990 s).  Nine cases are already in
    the system at t=0 (initial WIP).

The model generates its own cases (no trace replay).  Service times are
drawn from empirical distributions fitted to the log.
"""

import random
import numpy as np
import pandas as pd
import simpy

# ---------------------------------------------------------------------------
# Module-level knobs (read at call time by run_single_replication)
# ---------------------------------------------------------------------------
RESOURCE_CAPACITIES = {
    "hbw_1": 1, "hbw_2": 1, "hw_1": 1,
    "vgr_1": 1, "vgr_2": 1,
    "ov_1": 1, "ov_2": 1,
    "mm_1": 1, "mm_2": 1,
    "sm_1": 1, "sm_2": 1,
    "wt_1": 1, "wt_2": 1,
    "pm_1": 1, "dm_2": 1,
}

SIMULATION_TIME = 5461.0   # seconds (observation window length)
ARRIVAL_RATE_SCALE = 1.0   # divide inter-arrival / batch gaps by this
FAILURES_ENABLED = True

# ---------------------------------------------------------------------------
# Empirical service-time samples per (activity, resource)
# ---------------------------------------------------------------------------
SERVICE_TIMES = {
    "burn|ov_1": [21.4, 21.4, 21.5, 21.6, 21.6, 26.4, 26.5, 26.7, 26.7, 31.6, 31.6, 31.6, 36.5, 36.8],
    "burn|ov_2": [26.4, 26.5, 26.5, 26.7, 26.8, 31.4, 31.4, 31.5, 31.5, 31.5, 31.6, 36.5, 36.5, 36.6, 36.7, 41.5, 41.5, 41.5],
    "cylindrical_drill|dm_2": [39.1, 46.8],
    "deburr|mm_1": [13.8, 13.9, 13.9, 13.9, 14.0, 14.0, 14.1, 14.3, 14.5, 14.6, 14.8, 15.1, 15.7, 66.6],
    "deburr|mm_2": [14.1, 14.1, 14.2, 14.2, 14.3],
    "drill|dm_2": [15.8, 23.8, 26.9, 42.0],
    "drill|mm_2": [5.1, 5.3, 5.3, 14.1, 15.4, 15.5, 16.9, 32.2],
    "get_empty_bucket|hbw_1": [33.0, 33.7, 34.2, 36.1, 36.1, 36.4, 36.6, 36.8, 39.8, 39.9, 41.5, 42.4, 42.8, 48.1],
    "human_review|hw_1": [0.0, 0.0, 0.3, 0.8, 0.9, 5.7, 5.9, 13.2, 17.5, 27.1, 34.8, 56.8, 61.3, 63.2, 113.9, 115.7, 185.1],
    "lower|dm_2": [13.8, 13.8, 13.8, 13.8],
    "mill|mm_1": [5.1, 5.3, 5.3, 5.3, 5.3, 6.1, 6.3],
    "mill|mm_2": [14.0, 14.3, 14.5, 14.5],
    "pick_up_and_transport|vgr_1": [10.8, 11.0, 11.2, 12.8, 12.8, 13.0, 13.1, 13.2, 19.1, 19.3, 19.3, 19.3, 19.3, 19.4, 19.5, 19.5, 19.5, 19.6, 20.8, 20.8, 20.9, 20.9, 21.0, 23.0, 24.1, 25.8, 25.8, 25.9, 26.0, 37.6, 37.9, 40.6, 40.7, 41.7, 41.8, 41.9, 41.9, 42.0, 42.5, 42.6, 42.8, 43.2, 43.3, 43.8, 45.6, 46.1, 46.4, 47.0, 47.1, 47.3, 47.4, 47.4, 48.1, 48.4, 48.5, 48.5, 49.0, 49.5, 49.5, 49.7, 49.9, 50.1, 50.1, 51.3, 51.4, 51.4, 51.6, 52.2],
    "pick_up_and_transport|vgr_2": [30.5, 31.4, 35.4, 35.6, 35.7, 35.8, 36.2, 36.2, 36.3, 36.5, 36.5, 36.9, 37.1, 37.7, 37.8, 38.0, 38.3, 38.9, 42.9, 43.3, 43.3, 43.3, 43.3, 43.4, 43.4, 43.5, 43.6, 43.8, 43.8, 43.9, 43.9, 43.9, 44.0, 44.1, 44.3, 46.4],
    "pick_up_and_transport|wt_1": [25.8, 25.9, 25.9, 25.9, 25.9, 26.0, 26.0, 26.0, 26.0, 26.0, 26.0, 26.0, 26.1, 26.1],
    "pick_up_and_transport|wt_2": [29.1, 29.2, 29.2, 29.2, 29.2, 29.2, 29.3, 29.3, 29.3, 29.4, 29.4, 29.4, 29.4, 29.5, 29.5],
    "punch_gill|pm_1": [23.9, 27.2, 27.5, 27.7],
    "punch_recesses|pm_1": [23.7, 23.8],
    "punch_ribbing|pm_1": [23.3, 23.8],
    "sort|sm_1": [10.8, 12.2, 12.4, 13.0, 13.3, 13.4],
    "sort|sm_2": [8.6, 8.6, 8.8, 10.2, 10.2, 10.4, 21.3],
    "store_empty_bucket|hbw_2": [31.7, 31.7, 31.8, 31.8, 32.2, 33.8, 33.9, 33.9, 34.0, 34.0, 34.2, 35.7, 35.8, 35.8, 35.8, 35.9, 36.1, 36.2, 36.4, 37.7, 37.8, 37.9, 37.9, 39.5, 39.7, 40.1, 40.1, 40.3, 41.5, 41.7, 41.7, 43.8, 43.9, 44.0],
    "store|hbw_1": [30.7, 31.5, 34.4, 34.7, 35.1, 38.7, 39.3, 39.3, 39.6, 39.9, 39.9, 40.2, 40.2],
    "temper|ov_1": [51.4, 51.5, 51.5, 51.5, 51.5, 51.6, 51.6, 53.0],
    "transport_from_to|mm_1": [12.4],
    "transport_from_to|mm_2": [12.2, 12.5],
    "transport|sm_1": [18.9, 19.0, 19.0, 19.0, 19.0, 19.1, 19.8, 20.5, 58.3],
    "transport|sm_2": [14.2, 14.3, 14.5, 14.7, 14.7, 14.8, 14.8, 14.9, 15.0, 15.0],
    "unload|hbw_2": [0.0, 0.0, 31.6, 32.0, 32.4, 32.5, 33.0, 33.2, 34.0, 34.0, 34.0, 34.4, 34.6, 35.4, 35.5, 35.6, 35.7, 35.8, 36.0, 36.0, 36.4, 36.6, 37.0, 38.3, 38.8, 40.3, 41.3, 41.5, 43.2, 44.8, 45.0, 45.0, 45.2, 45.3, 46.1, 46.9, 51.2],
}

# Failure probabilities per (activity, resource).  A failure is terminal:
# the case stops after the failed attempt.
FAILURE_RATES = {
    ("pick_up_and_transport", "vgr_1"): 0.044,
    ("unload", "hbw_2"): 0.054,
}

# ---------------------------------------------------------------------------
# Variant routing DAGs.
# Each entry: (activity, resource, [predecessor task indices]).
# Side tasks (store_empty_bucket, get_empty_bucket) have no successors, so
# they do not block the main flow.
# ---------------------------------------------------------------------------
VARIANT_DAGS = {
    "WF_101": [
        ("unload", "hbw_2", []),
        ("pick_up_and_transport", "vgr_2", [0]),
        ("store_empty_bucket", "hbw_2", [1]),
        ("pick_up_and_transport", "vgr_1", [1]),
        ("burn", "ov_1", [3]),
        ("temper", "ov_1", [4]),
        ("pick_up_and_transport", "wt_1", [5]),
        ("mill", "mm_1", [6]),
        ("deburr", "mm_1", [7]),
        ("sort", "sm_1", [8]),
        ("pick_up_and_transport", "vgr_1", [9]),
        ("human_review", "hw_1", [10]),
        ("pick_up_and_transport", "vgr_1", [11]),
        ("get_empty_bucket", "hbw_1", [11]),
        ("pick_up_and_transport", "vgr_1", [12]),
        ("store", "hbw_1", [14]),
    ],
    "WF_102": [
        ("unload", "hbw_2", []),
        ("pick_up_and_transport", "vgr_2", [0]),
        ("burn", "ov_2", [1]),
        ("store_empty_bucket", "hbw_2", [1]),
        ("pick_up_and_transport", "wt_2", [2]),
        ("drill", "mm_2", [4]),
        ("transport", "sm_2", [5]),
        ("lower", "dm_2", [6]),
        ("pick_up_and_transport", "vgr_1", [7]),
        ("human_review", "hw_1", [8]),
        ("pick_up_and_transport", "vgr_1", [9]),
        ("get_empty_bucket", "hbw_1", [9]),
        ("pick_up_and_transport", "vgr_1", [10]),
        ("store", "hbw_1", [12]),
    ],
    "WF_103": [
        ("unload", "hbw_2", []),
        ("pick_up_and_transport", "vgr_2", [0]),
        ("pick_up_and_transport", "vgr_1", [1]),
        ("store_empty_bucket", "hbw_2", [1]),
        ("burn", "ov_1", [2]),
        ("temper", "ov_1", [4]),
        ("pick_up_and_transport", "wt_1", [5]),
        ("mill", "mm_1", [6]),
        ("deburr", "mm_1", [7]),
        ("transport", "sm_1", [8]),
        ("punch_recesses", "pm_1", [9]),
        ("pick_up_and_transport", "vgr_1", [10]),
        ("human_review", "hw_1", [11]),
        ("pick_up_and_transport", "vgr_1", [12]),
        ("get_empty_bucket", "hbw_1", [12]),
        ("pick_up_and_transport", "vgr_1", [13]),
        ("store", "hbw_1", [15]),
    ],
    "WF_104": [
        ("unload", "hbw_2", []),
        ("pick_up_and_transport", "vgr_2", [0]),
        ("burn", "ov_2", [1]),
        ("store_empty_bucket", "hbw_2", [1]),
        ("pick_up_and_transport", "wt_2", [2]),
        ("mill", "mm_2", [4]),
        ("sort", "sm_2", [5]),
        ("pick_up_and_transport", "vgr_1", [6]),
        ("pick_up_and_transport", "wt_1", [7]),
        ("deburr", "mm_1", [8]),
        ("transport", "sm_1", [9]),
        ("punch_gill", "pm_1", [10]),
        ("pick_up_and_transport", "vgr_1", [11]),
        ("human_review", "hw_1", [12]),
        # --- conditional rework loop (executed with prob REWORK_PROB) ---
        ("pick_up_and_transport", "vgr_2", [13]),
        ("store_empty_bucket", "hbw_2", [14]),
        ("burn", "ov_2", [14]),
        ("pick_up_and_transport", "wt_2", [16]),
        ("mill", "mm_2", [17]),
        ("sort", "sm_2", [18]),
        ("pick_up_and_transport", "vgr_2", [19]),
        ("pick_up_and_transport", "vgr_1", [20]),
        ("pick_up_and_transport", "vgr_1", [21]),
        ("store", "hbw_1", [22]),
    ],
    "WF_105": [
        ("unload", "hbw_2", []),
        ("pick_up_and_transport", "vgr_2", [0]),
        ("pick_up_and_transport", "vgr_1", [1]),
        ("store_empty_bucket", "hbw_2", [1]),
        ("burn", "ov_1", [2]),
        ("pick_up_and_transport", "wt_1", [4]),
        ("deburr", "mm_1", [5]),
        ("sort", "sm_1", [6]),
        ("pick_up_and_transport", "vgr_1", [7]),
        ("human_review", "hw_1", [8]),
        ("get_empty_bucket", "hbw_1", [9]),
        ("pick_up_and_transport", "vgr_1", [9]),
        ("pick_up_and_transport", "vgr_1", [11]),
        ("store", "hbw_1", [12]),
    ],
    "WF_108": [
        ("unload", "hbw_2", []),
        ("pick_up_and_transport", "vgr_2", [0]),
        ("burn", "ov_2", [1]),
        ("store_empty_bucket", "hbw_2", [1]),
        ("pick_up_and_transport", "wt_2", [2]),
        ("drill", "mm_2", [4]),
        ("deburr", "mm_2", [5]),
        ("sort", "sm_2", [6]),
        ("pick_up_and_transport", "vgr_2", [7]),
        ("pick_up_and_transport", "vgr_1", [8]),
        ("human_review", "hw_1", [9]),
        ("pick_up_and_transport", "vgr_1", [10]),
        ("get_empty_bucket", "hbw_1", [10]),
        ("pick_up_and_transport", "vgr_1", [11]),
        ("store", "hbw_1", [13]),
    ],
    "WF_109": [
        ("unload", "hbw_2", []),
        ("pick_up_and_transport", "vgr_2", [0]),
        ("store_empty_bucket", "hbw_2", [1]),
        ("pick_up_and_transport", "vgr_1", [1]),
        ("burn", "ov_1", [3]),
        ("temper", "ov_1", [4]),
        ("pick_up_and_transport", "wt_1", [5]),
        ("mill", "mm_1", [6]),
        ("deburr", "mm_1", [7]),
        ("transport", "sm_1", [8]),
        ("punch_ribbing", "pm_1", [9]),
        ("pick_up_and_transport", "vgr_1", [10]),
        ("human_review", "hw_1", [11]),
        ("pick_up_and_transport", "vgr_1", [12]),
        ("get_empty_bucket", "hbw_1", [12]),
        ("pick_up_and_transport", "vgr_1", [13]),
        ("store", "hbw_1", [15]),
    ],
    "WF_1106": [
        ("unload", "hbw_2", []),
        ("pick_up_and_transport", "vgr_2", [0]),
        ("store_empty_bucket", "hbw_2", [1]),
        ("burn", "ov_2", [1]),
        ("pick_up_and_transport", "wt_2", [3]),
        ("transport_from_to", "mm_2", [4]),
        ("transport", "sm_2", [5]),
        ("drill", "dm_2", [6]),
        ("pick_up_and_transport", "vgr_1", [7]),
        ("human_review", "hw_1", [8]),
        ("get_empty_bucket", "hbw_1", [9]),
        ("pick_up_and_transport", "vgr_1", [9]),
        ("pick_up_and_transport", "vgr_1", [11]),
        ("store", "hbw_1", [12]),
    ],
    "WF_1107": [
        ("unload", "hbw_2", []),
        ("pick_up_and_transport", "vgr_2", [0]),
        ("store_empty_bucket", "hbw_2", [1]),
        ("pick_up_and_transport", "vgr_1", [1]),
        ("burn", "ov_1", [3]),
        ("transport_from_to", "mm_1", [4]),
        ("transport", "sm_1", [5]),
        ("punch_gill", "pm_1", [6]),
        ("pick_up_and_transport", "vgr_1", [7]),
        ("human_review", "hw_1", [8]),
        ("pick_up_and_transport", "vgr_1", [9]),
        ("get_empty_bucket", "hbw_1", [9]),
        ("pick_up_and_transport", "vgr_1", [10]),
        ("store", "hbw_1", [12]),
    ],
}

# WF_104 rework-loop probability (1 of 3 observed cases reworked)
REWORK_PROB = 1.0 / 3.0

# ---------------------------------------------------------------------------
# Arrival process parameters (fitted to the log)
# ---------------------------------------------------------------------------
INITIAL_WIP = 9
VARIANT_MIX = {
    "WF_101": 4 / 36, "WF_102": 5 / 36, "WF_103": 5 / 36, "WF_104": 3 / 36,
    "WF_105": 4 / 36, "WF_108": 3 / 36, "WF_109": 3 / 36, "WF_1106": 5 / 36,
    "WF_1107": 4 / 36,
}
BATCH_SIZES = [1, 5, 5, 2, 4, 1, 7, 3]
BATCH_GAPS = [989, 417, 493, 695, 135, 287, 886, 521]
WITHIN_BATCH_GAP = 2.0
