"""SimPy model compiled from the simulation spec by src/genai4simpy_agent/compiler.py.

Implements output contract v2. All parameters live in SPEC (generated, do not edit by hand).
"""
import json
import random

import numpy as np
import pandas as pd
import scipy.stats
import simpy

SPEC = json.loads(r"""{
 "window": {
  "t0": "2021-07-06T15:08:27.914751+00:00",
  "horizon_s": 3183.202249,
  "terminal_activity": "/hbw/store",
  "first_activity": "/hbw/unload"
 },
 "resources": [
  {
   "name": "dm_2",
   "resource_class": "dm",
   "capacity": 1
  },
  {
   "name": "hbw_1",
   "resource_class": "hbw",
   "capacity": 1
  },
  {
   "name": "hbw_2",
   "resource_class": "hbw",
   "capacity": 1
  },
  {
   "name": "hw_1",
   "resource_class": "hw",
   "capacity": 1
  },
  {
   "name": "mm_1",
   "resource_class": "mm",
   "capacity": 1
  },
  {
   "name": "mm_2",
   "resource_class": "mm",
   "capacity": 1
  },
  {
   "name": "ov_1",
   "resource_class": "ov",
   "capacity": 1
  },
  {
   "name": "ov_2",
   "resource_class": "ov",
   "capacity": 1
  },
  {
   "name": "pm_1",
   "resource_class": "pm",
   "capacity": 1
  },
  {
   "name": "sm_1",
   "resource_class": "sm",
   "capacity": 1
  },
  {
   "name": "sm_2",
   "resource_class": "sm",
   "capacity": 1
  },
  {
   "name": "vgr_1",
   "resource_class": "vgr",
   "capacity": 1
  },
  {
   "name": "vgr_2",
   "resource_class": "vgr",
   "capacity": 1
  },
  {
   "name": "wt_1",
   "resource_class": "wt",
   "capacity": 1
  },
  {
   "name": "wt_2",
   "resource_class": "wt",
   "capacity": 1
  }
 ],
 "assumptions": [
  "Canonical return sequence: every variant ends with /vgr/pick_up_and_transport (vgr_1) -> /hbw/get_empty_bucket (hbw_1) -> /vgr/pick_up_and_transport (vgr_1) -> /hbw/store (hbw_1); absence in the log is window truncation, not optionality (context file).",
  "No early exits modelled: the 12 cases ending mid-process inside the window are truncated observations of the canonical return sequence, not scrap/abandonment (context file overrides detect_censoring 'incomplete_interior' flag).",
  "The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference only; they are retained for arrival/service-time estimation (context file).",
  "WF_104 cross-line routing (line-2 burn/mill/sort then line-1 deburr/transport/punch) is intentional two-stage design; cross-line routing allowed for WF_104 only (context file).",
  "Role-based VGR assignment: vgr_2 performs the first transport of a case, vgr_1 performs the rest; documented exceptions in source data (WF_104_20 and WF_108_17 use vgr_2 for a second transport) are honored as observed per-step resource shares (context file).",
  "Sorting ejection position is stochastic: uniform over {1,2,3} (parameter_sorting_machine_ejection_position) (context file).",
  "The 8 failure events (7x HTTP 418, 1x HTTP 401) are retryable: the operation retries under a new event_id and eventually succeeds; the workpiece continues. Failure/retry rates are out of scope for topology (context file).",
  "hbw queue discipline is activity priority (store > store_empty_bucket > get_empty_bucket > unload), not FIFO: test_dispatching_rules agreement 0.971 vs 0.559 over 34 decision points; FIFO rejected.",
  "vgr queue discipline is FIFO (agreement 1.0 over 10 decision points); all other resource classes show no contention (100% extraneous waiting) and are modelled as plain capacity-1 resources with FIFO.",
  "Releases are open (no WIP cap, no completion trigger) but bursty: two-regime arrivals with burst IAT mean 1.59 s (n=11) and gap IAT mean 377.46 s (n=6), burst size mean 2.57 (values 8,1,1,2,2,3,1); model the gap process between bursts, not the mixed mean IAT.",
  "Intra-case concurrency: the next step is requested before the previous step releases its resource for the pairs (store_empty_bucket -> burn), (store_empty_bucket -> vgr transport), (vgr transport -> get_empty_bucket); overlaps observed in 50% of cases, up to ~40 s mean overlap.",
  "Waiting-time decomposition: 64% of all waiting is extraneous (resource idle while case waits), dominated by hbw (mean wait 289 s, p90 924 s) and vgr (mean wait 26.4 s); queueing contention is material only for vgr (46%) and hbw (18%).",
  "Initial WIP at window start is 0 (detect_censoring: no left-censored cases); the simulation starts empty.",
  "Variant mix estimated from all 18 released cases (uniform 1/9 per variant in the log; 3 complete cases only, so per-variant routing confidence is low - flagged).",
  "WF_1106 main sequence taken from the single complete case WF_1106_22 (burn before wt transport, get_empty_bucket before mm transport); WF_1106_21 (store_empty_bucket, no burn) is an alternative routing not modelled as a branch due to n=1.",
  "Resource capacities are all 1 (single concrete resource per class observed; no parallel servers evidenced).",
  "Service times: duration = operation_end_time - time:timestamp on the 'start' row only (complete_service_time includes queueing and is never used; planned_operation_time is reference only). Successful attempts only (184 instances); the 8 failed attempts (7x HTTP 418, 1x HTTP 401) are censored partial attempts, excluded from service-time samples, and feed failure_probability (per-activity failed/total attempts, on_failure='retry').",
  "Service-time sample sets pool same-class machine pairs performing the same activity (identical hardware): /ov/burn (ov_1+ov_2), /mm/mill, /mm/deburr, /mm/drill, /sm/sort, /sm/transport (mm_1+mm_2), /wt/pick_up_and_transport (wt_1+wt_2); no per-activity x resource splits (topology shows no resource-specific behaviour). No pooling across different activities.",
  "/vgr/pick_up_and_transport uses ONE pooled transport-time distribution across vgr_1 and vgr_2 (identical hardware). Flagged for revisit at the modeling stage: transport time may depend on route length (start/end positions); a single pooled distribution is a deliberate simplification.",
  "Low-confidence service-time groups (n <= 2 after pooling, flagged): /pm/punch_gill (n=1), /pm/punch_recesses (n=2), /pm/punch_ribbing (n=2), /dm/lower (n=2), /dm/cylindrical_drill (n=2), /mm/transport_from_to (n=2); /ov/temper (n=5) also small. No cross-activity pooling permitted; consider longer observation before finalizing.",
  "The 4 incomplete cases are retained in service-time estimation wherever their start rows have valid operation_end_time (9 valid rows: /hbw/unload x3, /hbw/store_empty_bucket x2, /vgr/pick_up_and_transport x2, /ov/burn x1); the 1 failed attempt among them (WF_108_18 /hbw/unload, HTTP 401) is excluded from samples but counted in the failure rate.",
  "Outliers are kept (real variability, not removed): Tukey far-fence (k=3) flags on the 184 success samples: /sm/sort 245.7 s, /hw/human_review 62.25 s, /vgr/pick_up_and_transport 88.375 s, /mm/mill 14.437 s, /hbw/get_empty_bucket 30.797/43.624/48.594 s, /ov/temper 51.453/51.61 s (degenerate IQR=0). No data-defect removals were applied.",
  "[evidence override, source=user] arrivals: the spec implies ~30 released cases over the window, observed 18 (+64%) \u2014 check gap / burst parameters \u2014 justification: Binding user decision (re-delegation): the context file requires a two-phase arrival process with an INITIAL NEAR-SIMULTANEOUS BURST OF 8 CASES as a guaranteed phase, followed by steady-state burst/gap arrivals kept 'per spec'. The validator's ~30-vs-18 total-release concern is a PRE-EXISTING steady-state-rate deviation (the current model already implies ~26 releases because inter_burst_gap mean 377 s yields ~9 steady-state bursts x mean size 2.57); the user explicitly instructed to keep the steady-state burst_size and inter_burst_gap unchanged ('per spec') and to NOT tune arrival numbers to close KPI gaps. The purpose of this field is to fix the release-spacing defect (sim median 36.9 s vs observed 2.0 s) by guaranteeing the first 7 inter-release gaps are drawn from the small intra_burst_iat (~1.59 s) rather than the steady-state gap. The completed_cases / total-release gap is an accepted, documented consequence of the binding no-early-exit decision and is out of scope for this change.",
  "Two-phase arrival process (binding user decision, context file): phase 1 is a GUARANTEED initial near-simultaneous burst of 8 cases (arrivals.initial_burst = constant 8), with within-burst IATs drawn from intra_burst_iat (phase-1 sample, mean 1.59 s); phase 2 is the steady-state two_regime_bursts process (burst_size + inter_burst_gap, unchanged per spec). This guarantees the first 7 inter-release gaps are small (~1.59 s) so the release-spacing median reflects the initial burst (observed 2.0 s) instead of the steady-state gap (mean 377 s).",
  "Sampled activity attributes (binding user decision): /sm/sort samples ejection_position ~ uniform {1,2,3} (stochastic, parameter_sorting_machine_ejection_position); /ov/burn samples burn_workpiece_size as a categorical DETERMINISTIC per variant (variant->size mapping from quantities_quality_report.md); /mm/drill and /dm/cylindrical_drill sample burn_workpiece_size as a numeric per the finalized spec distribution. These attributes are recorded in the simulation output (per-case attributes) for verifiability but do NOT affect routing or durations (no data evidence they do; variant routings stay fixed per topology).",
  "RESOLVED (supersedes the PLACEHOLDER entry): the variant->burn_workpiece_size mapping and the drill-step burn_workpiece_size distribution are now set from the rewritten quantities_quality_report.md (re-verified against eventlog_cleaned.parquet). /ov/burn: categorical, deterministic per variant \u2014 WF_101: regular, WF_102: middle, WF_103: large, WF_104: maxi, WF_105: regular, WF_108: maxi, WF_109: regular, WF_1106: middle, WF_1107: large (no conflicts across cases). Drill steps: numeric (hole diameter, mm), empirical samples, low-n flagged, NOT deterministic per variant \u2014 /mm/drill [30,30,30,40] (n=4, mean 32.5, std 5.0); /dm/cylindrical_drill [50,60] (n=2, mean 55.0, std 7.07). These attributes do NOT affect routing or durations; spec-level update only, no KPI re-tuning.",
  "E3 re-verified (quantities_quality_report.md rewritten after downstream read failures; all values recomputed from eventlog_cleaned.parquet, superseding the PLACEHOLDER entry): (1) parameter_quantity is NOT constant \u2014 11 instances on drill/punch activities only, raw values [4,4,4,6,6,6,6,6,6,8,10] (n=11, min 4, max 10, mean 6.0, std 1.79); per-activity: /mm/drill [6,4,6,6], /dm/cylindrical_drill [4,4], /pm/punch_gill [8], /pm/punch_recesses [6,6], /pm/punch_ribbing [10,6]; model as per-activity discrete distribution. (2) parameter_burn_workpiece_size at /ov/burn is categorical and DETERMINISTIC per variant (nunique=1 for all 9 variants, no conflicts): WF_101: regular, WF_102: middle, WF_103: large, WF_104: maxi, WF_105: regular, WF_108: maxi, WF_109: regular, WF_1106: middle, WF_1107: large. (3) parameter_burn_workpiece_size at drill steps is NUMERIC (mm): /mm/drill [30,30,30,40] (n=4, min 30, max 40, mean 32.5, std 5.0); /dm/cylindrical_drill [50,60] (n=2, min 50, max 60, mean 55.0, std 7.07); pooled [30,30,30,40,50,60] (n=6, mean 40.0, std 12.65); not deterministic per variant (WF_1106: 60 in WF_1106_21, 50 in WF_1106_22); low-n flagged. (4) parameter_burn_workpiece_thickness is NOT globally constant (thin x8, thick x5) but deterministic per variant: WF_101 thin, WF_102 thin, WF_103 thin, WF_104 thin, WF_105 thick, WF_108 thick, WF_109 thin, WF_1106 thick, WF_1107 thick. (5) parameter_sorting_machine_ejection_position observed frequencies: 1 x2, 2 x2, 3 x2 (n=6) \u2014 uniform over {1,2,3} confirmed. (6) parameter_temper_intensity constant: ov_1_temper_high on all 5 /ov/temper instances. (7) parameters column is a Python-repr string (ast.literal_eval, {'value':None,'children':[(k,v),...]}), identical across the 3 lifecycle rows of every instance (0/192 mismatches); /hw/human_review (14 instances) has empty dicts.",
  "parameter_quantity is NOT constant (observed, no simulation role): values {4,6,8,10} on drill/punch activities only (11 instances, mean 6.0, std 1.79); recorded for completeness, not sampled in the simulation.",
  "parameter_burn_workpiece_thickness is deterministic per variant (observed, no simulation role): thin = WF_101, WF_102, WF_103, WF_104, WF_109; thick = WF_105, WF_108, WF_1106, WF_1107; recorded for completeness, not sampled in the simulation.",
  "Ejection position uniform {1,2,3} confirmed by observation: frequencies 1 x2, 2 x2, 3 x2 (n=6) \u2014 consistent with the uniform sampling already modelled at /sm/sort."
 ],
 "variants": [
  {
   "name": "WF_101",
   "probability": 0.1333,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/temper",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/sort",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.0,
   "early_exit_after_n_steps": {},
   "early_exit_after": {}
  },
  {
   "name": "WF_102",
   "probability": 0.1333,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/drill",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/dm/lower",
     "probability": 1.0,
     "resources": {
      "dm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.0,
   "early_exit_after_n_steps": {},
   "early_exit_after": {}
  },
  {
   "name": "WF_103",
   "probability": 0.1333,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/temper",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/pm/punch_recesses",
     "probability": 1.0,
     "resources": {
      "pm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.0,
   "early_exit_after_n_steps": {},
   "early_exit_after": {}
  },
  {
   "name": "WF_104",
   "probability": 0.0667,
   "steps": [
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/sort",
     "probability": 1.0,
     "resources": {
      "sm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/pm/punch_gill",
     "probability": 1.0,
     "resources": {
      "pm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.0,
   "early_exit_after_n_steps": {},
   "early_exit_after": {}
  },
  {
   "name": "WF_105",
   "probability": 0.1333,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/sort",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.0,
   "early_exit_after_n_steps": {},
   "early_exit_after": {}
  },
  {
   "name": "WF_108",
   "probability": 0.0667,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/drill",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/sort",
     "probability": 1.0,
     "resources": {
      "sm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.0,
   "early_exit_after_n_steps": {},
   "early_exit_after": {}
  },
  {
   "name": "WF_109",
   "probability": 0.0667,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/temper",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/pm/punch_ribbing",
     "probability": 1.0,
     "resources": {
      "pm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.0,
   "early_exit_after_n_steps": {},
   "early_exit_after": {}
  },
  {
   "name": "WF_1106",
   "probability": 0.1333,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/transport_from_to",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/dm/cylindrical_drill",
     "probability": 1.0,
     "resources": {
      "dm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.0,
   "early_exit_after_n_steps": {},
   "early_exit_after": {}
  },
  {
   "name": "WF_1107",
   "probability": 0.1333,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/drill",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/pm/punch_ribbing",
     "probability": 1.0,
     "resources": {
      "pm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.0,
   "early_exit_after_n_steps": {},
   "early_exit_after": {}
  }
 ],
 "control_policies": {
  "queue_discipline": {
   "hbw": "priority",
   "vgr": "fifo"
  },
  "priority_order": {
   "hbw": [
    "/hbw/store",
    "/hbw/store_empty_bucket",
    "/hbw/get_empty_bucket",
    "/hbw/unload"
   ]
  },
  "release_rule": "open (bursty releases)",
  "intra_case_concurrency": "/hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket",
  "evidence": {
   "hbw_fifo_agreement": 0.559,
   "vgr_fifo_agreement": 1.0,
   "hbw_best_rule": "activity_priority",
   "vgr_best_rule": "FIFO",
   "overlapping_steps_per_completed_case": null
  }
 },
 "initial_state": {
  "wip_at_start": 0,
  "cases_in_progress": []
 },
 "arrivals": {
  "model": "two_regime_bursts",
  "burst_size": {
   "family": "categorical",
   "params": {},
   "values": [
    1.0,
    2.0,
    3.0,
    8.0
   ],
   "probs": [
    0.4286,
    0.2857,
    0.1429,
    0.1429
   ],
   "mean": 2.571,
   "n": 7,
   "source": "extract_inter_arrival_times",
   "fit_statistic": "empirical categorical over observed burst sizes (8,1,1,2,2,3,1); no parametric fit (n=7)",
   "confidence": "low"
  },
  "intra_burst_iat": {
   "family": "empirical_quantiles",
   "params": {},
   "quantiles": [
    0.509594,
    0.575105,
    0.640615,
    0.664057,
    0.687498,
    0.750211,
    0.812923,
    0.85458,
    0.896236,
    0.901069,
    0.905903,
    1.195332,
    1.484762,
    1.570263,
    1.655765,
    1.827914,
    2.000064,
    2.179526,
    2.358989,
    3.945091,
    5.531192
   ],
   "quantile_probs": [
    0.0,
    0.05,
    0.1,
    0.15,
    0.2,
    0.25,
    0.3,
    0.35,
    0.4,
    0.45,
    0.5,
    0.55,
    0.6,
    0.65,
    0.7,
    0.75,
    0.8,
    0.85,
    0.9,
    0.95,
    1.0
   ],
   "mean": 1.5894,
   "n": 11,
   "source": "extract_inter_arrival_times",
   "fit_statistic": "fallback empirical quantile table (n<30); reproduces sample mean/std exactly",
   "confidence": "low"
  },
  "inter_burst_gap": {
   "family": "triang",
   "params": {
    "c": 0.291535,
    "loc": 93.406176,
    "scale": 706.550449
   },
   "mean": 377.4584,
   "n": 6,
   "source": "extract_inter_arrival_times",
   "fit_statistic": "fallback triang(min,median,max); n<30, no parametric gate applicable; fit mean 397.584 vs emp 377.458 (5.3%), fit std 148.344 vs emp 280.866 (47.2% under)",
   "confidence": "low"
  },
  "initial_burst": {
   "family": "constant",
   "params": {
    "value": 8.0
   },
   "mean": 8.0,
   "n": 1,
   "source": "user binding decision (re-delegation): guaranteed initial near-simultaneous burst of 8 cases as phase 1 of the two-phase arrival process; within-burst IATs drawn from intra_burst_iat (phase-1 sample, mean 1.59 s). Context file requires a two-phase arrival process.",
   "confidence": "high"
  }
 },
 "activities": [
  {
   "name": "/dm/cylindrical_drill",
   "eligible_resources": [
    "dm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.5,
     "loc": 21.969,
     "scale": 4.046
    },
    "mean": 23.992,
    "n": 2,
    "source": "fit_activity_durations",
    "confidence": "low",
    "fit_statistic": "fallback triang(min,median,max); n<30, no parametric gate applicable; fit mean 23.992 vs emp 23.992 (0.0%), fit std 0.826 vs emp 2.861 (71.1% under)"
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "attributes": {
    "burn_workpiece_size": {
     "affects_routing_or_duration": false,
     "family": "empirical",
     "values": [
      50,
      60
     ],
     "mean": 55.0,
     "std": 7.07,
     "n": 2,
     "source": "quantities_quality_report.md (rewritten, re-verified against eventlog_cleaned.parquet): parameter_burn_workpiece_size at /dm/cylindrical_drill is NUMERIC (hole diameter, mm); empirical samples [50,60]; low-n flagged, NOT deterministic per variant"
    }
   }
  },
  {
   "name": "/dm/lower",
   "eligible_resources": [
    "dm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.5,
     "loc": 13.875,
     "scale": 0.266
    },
    "mean": 14.008,
    "n": 2,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback triang(min,median,max); n<30, no parametric gate applicable; fit mean 14.008 vs emp 14.008 (0.0%), fit std 0.054 vs emp 0.188 (71.1% under)",
    "confidence": "low"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/hbw/get_empty_bucket",
   "eligible_resources": [
    "hbw_1"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     30.797,
     31.1795,
     31.562,
     33.2655,
     34.969,
     35.3985,
     35.828,
     35.9115,
     35.995,
     36.107,
     36.219,
     36.3285,
     36.438,
     36.6095,
     36.781,
     36.8275,
     36.874,
     40.249,
     43.624,
     46.109,
     48.594
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 37.0619,
    "n": 11,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback empirical quantile table (n<30); reproduces sample mean/std exactly; best parametric candidate lognorm AIC 55.24 (invalid moments)",
    "confidence": "medium"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/hbw/store",
   "eligible_resources": [
    "hbw_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.30222,
     "loc": 34.641,
     "scale": 7.703
    },
    "mean": 37.9847,
    "n": 3,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback triang(min,median,max); n<30, no parametric gate applicable; fit mean 37.985 vs emp 37.985 (0.0%), fit std 1.613 vs emp 3.951 (59.2% under)",
    "confidence": "low"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/hbw/store_empty_bucket",
   "eligible_resources": [
    "hbw_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     32.641,
     33.7936,
     34.9214,
     35.9996,
     36.4718,
     36.641,
     36.7658,
     37.1636,
     38.1074,
     39.3156,
     40.656,
     40.7124,
     40.7844,
     40.8876,
     41.572,
     42.547,
     42.556,
     43.009,
     44.35,
     44.825,
     44.867
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 39.4288,
    "n": 13,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback empirical quantile table (n<30); reproduces sample mean/std exactly; best parametric candidate uniform AIC 69.09 (invalid moments)",
    "confidence": "medium"
   },
   "failure_probability": 0.1333,
   "on_failure": "retry"
  },
  {
   "name": "/hbw/unload",
   "eligible_resources": [
    "hbw_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     32.735,
     32.8865,
     33.078,
     33.676,
     35.047,
     35.96125,
     36.3705,
     36.48125,
     36.5,
     37.88975,
     38.4265,
     38.51175,
     38.547,
     38.664,
     39.0705,
     40.69575,
     44.469,
     45.60525,
     47.6165,
     49.99875,
     52.248
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 39.2919,
    "n": 16,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback empirical quantile table (n<30); reproduces sample mean/std exactly; best parametric candidate weibull_min AIC 86.24 (invalid moments)",
    "confidence": "medium"
   },
   "failure_probability": 0.0588,
   "on_failure": "retry"
  },
  {
   "name": "/hw/human_review",
   "eligible_resources": [
    "hw_1"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     0.438,
     1.2297,
     1.6596,
     1.6674,
     1.7832,
     1.86775,
     1.8879,
     2.0538,
     2.4278,
     3.2104,
     3.75,
     5.0822,
     9.2994,
     11.75575,
     13.6515,
     16.76825,
     21.5766,
     28.02975,
     41.5335,
     52.8354,
     62.25
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 13.9959,
    "n": 14,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback empirical quantile table (n<30); reproduces sample mean/std exactly; best parametric candidate gamma AIC 80.24 (invalid moments)",
    "confidence": "medium"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/mm/deburr",
   "eligible_resources": [
    "mm_1",
    "mm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.35964,
     "loc": 14.046,
     "scale": 1.001
    },
    "mean": 14.4631,
    "n": 9,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback triang(min,median,max); n<30, no parametric gate applicable; fit mean 14.500 vs emp 14.463 (0.3%), fit std 0.207 vs emp 0.361 (42.7% under)",
    "confidence": "low"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/mm/drill",
   "eligible_resources": [
    "mm_1",
    "mm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.672512,
     "loc": 5.281,
     "scale": 15.625
    },
    "mean": 14.4412,
    "n": 4,
    "source": "fit_activity_durations",
    "confidence": "low",
    "fit_statistic": "fallback triang(min,median,max); n<30, no parametric gate applicable; fit mean 13.992 vs emp 14.441 (3.1%), fit std 3.252 vs emp 6.570 (50.5% under)"
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "attributes": {
    "burn_workpiece_size": {
     "affects_routing_or_duration": false,
     "family": "empirical",
     "values": [
      30,
      30,
      30,
      40
     ],
     "mean": 32.5,
     "std": 5.0,
     "n": 4,
     "source": "quantities_quality_report.md (rewritten, re-verified against eventlog_cleaned.parquet): parameter_burn_workpiece_size at /mm/drill is NUMERIC (hole diameter, mm); empirical samples [30,30,30,40]; low-n flagged, NOT deterministic per variant"
    }
   }
  },
  {
   "name": "/mm/mill",
   "eligible_resources": [
    "mm_1",
    "mm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.005911,
     "loc": 5.047,
     "scale": 9.39
    },
    "mean": 6.6722,
    "n": 6,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback triang(min,median,max); n<30, no parametric gate applicable; fit mean 8.196 vs emp 6.672 (22.8% over), fit std 2.207 vs emp 3.805 (42.0% under)",
    "confidence": "low"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/mm/transport_from_to",
   "eligible_resources": [
    "mm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.5,
     "loc": 12.594,
     "scale": 0.547
    },
    "mean": 12.8675,
    "n": 2,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback triang(min,median,max); n<30, no parametric gate applicable; fit mean 12.867 vs emp 12.868 (0.0%), fit std 0.112 vs emp 0.387 (71.1% under)",
    "confidence": "low"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/ov/burn",
   "eligible_resources": [
    "ov_1",
    "ov_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     21.422,
     21.5528,
     21.6402,
     21.6408,
     23.5722,
     26.469,
     26.5254,
     26.6292,
     26.8278,
     28.7612,
     31.562,
     31.6268,
     31.7048,
     31.8092,
     33.7752,
     36.672,
     36.7842,
     36.8592,
     36.8598,
     38.8288,
     41.782
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 30.1445,
    "n": 13,
    "source": "fit_activity_durations",
    "confidence": "medium",
    "fit_statistic": "fallback empirical quantile table (n<30); reproduces sample mean/std exactly; best parametric candidate lognorm AIC 74.90 (invalid moments)"
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "attributes": {
    "burn_workpiece_size": {
     "affects_routing_or_duration": false,
     "family": "categorical",
     "deterministic_per_variant": true,
     "values": [
      "regular",
      "middle",
      "large",
      "maxi"
     ],
     "per_variant": {
      "WF_101": "regular",
      "WF_102": "middle",
      "WF_103": "large",
      "WF_104": "maxi",
      "WF_105": "regular",
      "WF_108": "maxi",
      "WF_109": "regular",
      "WF_1106": "middle",
      "WF_1107": "large"
     },
     "n": 9,
     "source": "quantities_quality_report.md (rewritten, re-verified against eventlog_cleaned.parquet): parameter_burn_workpiece_size at /ov/burn is categorical and DETERMINISTIC per variant (nunique=1 for all 9 variants, no conflicts)"
    }
   }
  },
  {
   "name": "/ov/temper",
   "eligible_resources": [
    "ov_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.592357,
     "loc": 51.453,
     "scale": 0.157
    },
    "mean": 51.5374,
    "n": 5,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback triang(min,median,max); n<30, no parametric gate applicable; fit mean 51.536 vs emp 51.537 (0.0%), fit std 0.032 vs emp 0.056 (42.6% under); near-constant process (CV 0.001)",
    "confidence": "low"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/pm/punch_gill",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "constant",
    "params": {
     "value": 27.484
    },
    "mean": 27.484,
    "n": 1,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback constant (n=1, zero spread); no fit statistic",
    "confidence": "low"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/pm/punch_recesses",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.5,
     "loc": 23.453,
     "scale": 0.375
    },
    "mean": 23.6405,
    "n": 2,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback triang(min,median,max); n<30, no parametric gate applicable; fit mean 23.640 vs emp 23.641 (0.0%), fit std 0.077 vs emp 0.265 (71.1% under)",
    "confidence": "low"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/pm/punch_ribbing",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.5,
     "loc": 23.562,
     "scale": 7.657
    },
    "mean": 27.3905,
    "n": 2,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback triang(min,median,max); n<30, no parametric gate applicable; fit mean 27.391 vs emp 27.391 (0.0%), fit std 1.563 vs emp 5.414 (71.1% under)",
    "confidence": "low"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/sm/sort",
   "eligible_resources": [
    "sm_1",
    "sm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.015929,
     "loc": 8.36,
     "scale": 237.34
    },
    "mean": 50.1455,
    "n": 6,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback triang(min,median,max); n<30, no parametric gate applicable; fit mean 88.734 vs emp 50.146 (77.0% over, outlier 245.7 s drives skew), fit std 55.501 vs emp 95.827 (42.1% under)",
    "confidence": "low"
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "attributes": {
    "ejection_position": {
     "family": "categorical",
     "values": [
      1,
      2,
      3
     ],
     "probs": [
      0.3333,
      0.3333,
      0.3334
     ],
     "mean": 2.0,
     "n": 3,
     "source": "user binding decision: uniform over {1,2,3} (parameter_sorting_machine_ejection_position, context file)",
     "affects_routing_or_duration": false
    }
   }
  },
  {
   "name": "/sm/transport",
   "eligible_resources": [
    "sm_1",
    "sm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.537006,
     "loc": 14.39,
     "scale": 7.188
    },
    "mean": 17.5233,
    "n": 9,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback triang(min,median,max); n<30, no parametric gate applicable; fit mean 18.073 vs emp 17.523 (3.1%), fit std 1.469 vs emp 3.011 (51.2% under)",
    "confidence": "low"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/vgr/pick_up_and_transport",
   "eligible_resources": [
    "vgr_1",
    "vgr_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     13.109,
     19.69005,
     24.3436,
     35.9146,
     36.4466,
     36.69925,
     37.1669,
     38.23905,
     40.6844,
     42.0459,
     42.7875,
     43.28035,
     43.5968,
     43.9038,
     44.2546,
     46.1175,
     48.8516,
     51.1126,
     53.1308,
     59.9139,
     88.375
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 41.965,
    "n": 50,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback empirical quantile table: n=50 >= 30 but NO parametric fit passed the moment/tail gate + bootstrap KS (norm/lognorm/gamma all rejected, bootstrap KS p=0.01); reproduces sample mean/std exactly; pooled vgr_1+vgr_2, flagged for route-length revisit",
    "confidence": "medium"
   },
   "failure_probability": 0.0909,
   "on_failure": "retry"
  },
  {
   "name": "/wt/pick_up_and_transport",
   "eligible_resources": [
    "wt_1",
    "wt_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     25.906,
     25.9268,
     25.9425,
     25.95225,
     25.9716,
     26.0155,
     26.0974,
     26.12705,
     26.1846,
     26.3263,
     26.362,
     26.7415,
     28.373,
     28.8822,
     28.9118,
     29.047,
     29.1406,
     29.20375,
     29.2135,
     29.22395,
     29.235
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 27.3769,
    "n": 14,
    "source": "fit_activity_durations",
    "fit_statistic": "fallback empirical quantile table (n<30); reproduces sample mean/std exactly; best parametric candidate weibull_min AIC 16.18 (invalid moments)",
    "confidence": "medium"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  }
 ]
}""")

RESOURCE_CAPACITIES = {r["name"]: int(r.get("capacity", 1)) for r in SPEC["resources"]}
SIMULATION_TIME = float(SPEC.get("window", {}).get("horizon_s", 3600.0))
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True
MAX_ATTEMPTS = 20
CONCURRENCY_JOIN = "end"   # compiler semantics version, see case_process

COLUMNS = ["case_id", "variant", "activity", "resource", "case_arrival", "queue_enter",
           "time:timestamp", "operation_end_time", "lifecycle:state"]


def make_sampler(dist, rng):
    """Spec distribution -> zero-argument sampler (never negative)."""
    fam, p = dist["family"], dist.get("params", {})
    if fam == "constant":
        return lambda: float(p["value"])
    if fam == "categorical":
        v, pr = np.asarray(dist["values"], float), np.asarray(dist["probs"], float)
        return lambda: float(rng.choice(v, p=pr / pr.sum()))
    if fam == "empirical_quantiles":
        q, pr = np.asarray(dist["quantiles"], float), np.asarray(dist["quantile_probs"], float)
        return lambda: float(np.interp(rng.uniform(), pr, q))
    d = getattr(scipy.stats, fam)(**p)
    return lambda: max(0.0, float(d.rvs(random_state=rng)))


def run_single_replication(seed):
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    env = simpy.Environment()
    log = []

    cls_of = {r["name"]: r.get("resource_class", r["name"]) for r in SPEC["resources"]}
    cp = SPEC.get("control_policies", {}) or {}
    disc, prio = cp.get("queue_discipline", {}) or {}, cp.get("priority_order", {}) or {}
    res = {}
    for name, cap in RESOURCE_CAPACITIES.items():
        if disc.get(cls_of.get(name, name)) == "priority":
            res[name] = simpy.PriorityResource(env, capacity=int(cap))
        else:
            res[name] = simpy.Resource(env, capacity=int(cap))

    acts = {a["name"]: a for a in SPEC["activities"]}
    dur = {n: make_sampler(a["duration"], rng) for n, a in acts.items()}
    variants = SPEC["variants"]
    vprob = np.array([max(v.get("probability", 0.0), 0.0) for v in variants], float)
    vprob = vprob / vprob.sum() if vprob.sum() > 0 else np.full(len(variants), 1 / len(variants))

    def priority_of(resource, activity):
        order = prio.get(cls_of.get(resource, resource), [])
        return order.index(activity) if activity in order else len(order)

    def pick_resource(step, act):
        shares = {r: w for r, w in (step.get("resources") or {}).items() if r in res and w > 0}
        if shares:
            names = list(shares)
            w = np.array([shares[n] for n in names], float)
            return names[int(rng.choice(len(names), p=w / w.sum()))]
        elig = [r for r in act.get("eligible_resources", []) if r in res] or list(res)
        return min(elig, key=lambda r: (res[r].count + len(res[r].queue), rng.uniform()))

    def do_step(case, step):
        act = acts[step["activity"]]
        p_fail = float(act.get("failure_probability", 0.0)) if FAILURES_ENABLED else 0.0
        for _ in range(MAX_ATTEMPTS):
            r = pick_resource(step, act)
            q = env.now
            req = (res[r].request(priority=priority_of(r, act["name"]))
                   if isinstance(res[r], simpy.PriorityResource) else res[r].request())
            with req:
                yield req
                s = env.now
                yield env.timeout(dur[act["name"]]())
                e = env.now
            failed = rng.uniform() < p_fail
            log.append((case["id"], case["variant"], act["name"], r, case["arrival"], q, s, e,
                        "failure" if failed else "success"))
            if not failed:
                return True
            if act.get("on_failure", "retry") != "retry":
                return False
        return False

    def case_process(case, v, start_index=0):
        steps = v["steps"]
        exit_after = None
        if rng.uniform() < float(v.get("early_exit_probability", 0.0)):
            opts = v.get("early_exit_after_n_steps") or {}
            if opts:
                ks = list(opts)
                w = np.array([opts[k] for k in ks], float)
                exit_after = int(ks[int(rng.choice(len(ks), p=w / w.sum()))])
        background, done = [], 0
        for i in range(start_index, len(steps)):
            step = steps[i]
            if exit_after is not None and done >= exit_after:
                return
            if float(step.get("probability", 1.0)) < 1.0 and rng.uniform() > float(step["probability"]):
                continue
            # v2 ("next"): a background step overlaps only with the step(s) marked concurrent with
            # it; it is joined before the next step that is NOT concurrent_with_previous.
            # v1 ("end"): background steps were joined only before the last step of the case.
            if background and ((CONCURRENCY_JOIN == "next" and not step.get("concurrent_with_previous", False))
                               or i == len(steps) - 1):
                yield simpy.AllOf(env, background)
                background = []
            nxt_concurrent = i + 1 < len(steps) and steps[i + 1].get("concurrent_with_previous", False)
            if nxt_concurrent:
                background.append(env.process(do_step(case, step)))
                ok = True
            else:
                ok = yield env.process(do_step(case, step))
            if not ok:
                return
            done += 1

    counter = [0]

    def gated(case, v, start_index):
        with wip_gate.request() as token:
            yield token
            case["arrival"] = env.now
            yield env.process(case_process(case, v, start_index))

    def release(v=None, start_index=0):
        if v is None:
            v = variants[int(rng.choice(len(variants), p=vprob))]
        counter[0] += 1
        case = {"id": f"case_{counter[0]}", "variant": v["name"], "arrival": env.now}
        env.process(gated(case, v, start_index) if wip_gate is not None else case_process(case, v, start_index))

    arr = SPEC.get("arrivals", {}) or {}
    model = arr.get("model", "renewal")

    wip_gate = (simpy.Resource(env, capacity=int(arr["wip_cap"]))
                if model == "wip_controlled" and arr.get("wip_cap") else None)

    def arrivals():
        scale = float(ARRIVAL_RATE_SCALE)
        if arr.get("initial_burst"):
            k0 = max(1, int(round(make_sampler(arr["initial_burst"], rng)())))
            gap0 = make_sampler(arr["intra_burst_iat"], rng) if arr.get("intra_burst_iat") else (lambda: 1.0)
            for j in range(k0):
                release()
                yield env.timeout(gap0() / scale)
        if model in ("two_regime_bursts", "batch"):
            size, gap = make_sampler(arr["burst_size"], rng), make_sampler(arr["inter_burst_gap"], rng)
            intra = make_sampler(arr["intra_burst_iat"], rng) if arr.get("intra_burst_iat") else (lambda: 0.0)
            while True:
                k = max(1, int(round(size())))
                for j in range(k):
                    release()
                    if j < k - 1:
                        yield env.timeout(intra() / scale)
                yield env.timeout(gap() / scale)
        else:
            iat = make_sampler(arr["interarrival"], rng)
            while True:
                release()
                yield env.timeout(iat() / scale)

    # initial work in progress (no observed case ids are used)
    for c in (SPEC.get("initial_state", {}) or {}).get("cases_in_progress", []):
        v = next((x for x in variants if x["name"] == c.get("variant")), None)
        if v is None:
            continue
        idx = next((i for i, s in enumerate(v["steps"]) if s["activity"] == c.get("current_activity")), 0)
        release(v, idx)

    env.process(arrivals())
    env.run(until=SIMULATION_TIME)
    return pd.DataFrame(log, columns=COLUMNS)


if __name__ == "__main__":
    df = run_single_replication(1)
    print(df.groupby("activity").size().to_string())
    print("cases:", df["case_id"].nunique(), "rows:", len(df))
