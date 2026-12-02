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
  "Censoring: window 2021-07-06 15:08:27.914751Z -> 16:01:31.117Z; 18 cases, 3 complete (WF_101_30, WF_102_31, WF_1106_22, all ending /hbw/store on hbw_1), 3 right-censored (WF_104_20, WF_108_18, WF_109_16), 12 incomplete-interior. Initial WIP at window start = 0 (detect_censoring).",
  "Per binding context, the end-of-process warehouse-return sequence /hbw/get_empty_bucket(hbw_1) -> /vgr/pick_up_and_transport(vgr_1) -> /hbw/store(hbw_1) is canonical for every variant; its absence in incomplete cases is time-window truncation, not optionality. All 9 variant routings were therefore completed to this canonical tail (observed in all 3 complete cases).",
  "CORRECTION (supersedes the earlier 'no true early exits' assumption): the 12 incomplete-interior cases that stop mid-process inside the window are REAL early exits, not window truncation \u2014 detect_censoring found only 3 right-censored cases (WF_104_20, WF_108_18, WF_109_16), so mid-window stops cannot be truncation. Per-variant early_exit_probability set to the observed values from discover_variant_routings (n = cases per variant): WF_101=0.5 (1/2, after 12 steps at /hw/human_review), WF_102=0.5 (1/2, after 10 steps at /hw/human_review), WF_103=1.0 (2/2, after 13 steps at /vgr/pick_up_and_transport or 14 steps at /hbw/get_empty_bucket), WF_104=1.0 (1/1, after 15 steps at /vgr/pick_up_and_transport), WF_105=1.0 (2/2, after 9 steps at /vgr/pick_up_and_transport or 12 steps at /hw/human_review), WF_108=1.0 (1/1, after 13 steps at /hbw/get_empty_bucket), WF_109=1.0 (1/1, after 14 steps at /hbw/get_empty_bucket), WF_1106=0.5 (1/2, after 9 steps at /vgr/pick_up_and_transport), WF_1107=1.0 (2/2, after 3 steps at /hbw/store_empty_bucket or 13 steps at /hbw/get_empty_bucket). The last observed activity before each early exit is recorded per variant in early_exit_after (keyed by step count) so the simulation knows where the case stops. The 3 right-censored cases are handled separately as window truncation (excluded from routing/variant-mix estimation, retained for other estimates). Note: 3 of the 8 retryable failure events (418/401) sit inside these early-exit cases; the retry mechanism is unchanged, but the case does not resume to the terminal activity within the window.",
  "The 4 incomplete cases WF_104_21, WF_108_18, WF_109_16, WF_1107_17 are excluded from routing (step-sequence) inference only, per binding context; they are retained for all other estimates (dispatching, waiting, release, concurrency).",
  "Variant mix is uniform 0.111 per variant (2 of 18 released cases each; verbatim from detect_censoring.variant_mix.all_cases). discover_variant_routings.share_of_released (n=15) was rejected as biased by right-censoring (drops one case each of WF_104/WF_108/WF_109).",
  "WF_104 is the only cross-line (two-stage) variant: stage 1 on line-2 resources (ov_2, wt_2, mm_2, sm_2), stage 2 on line-1 resources (wt_1, mm_1, sm_1, pm_1), per binding context (intentional two-stage design). Its first step /hbw/unload(hbw_2) was restored from WF_104_21 (excluded from routing inference but retained) and the universal opening of all other variants.",
  "Role-based VGR assignment enforced per binding context: vgr_2 performs the first transport after /hbw/unload (and the cross-line handover transport in WF_104/WF_108); vgr_1 performs all remaining transports. Documented exceptions in the source data are honored (e.g. WF_1106_22 uses vgr_1 for the second transport).",
  "Sorting ejection position is modelled as stochastic, uniform over {1,2,3}, per binding context (not derivable from the log).",
  "Queue discipline: hbw class served by activity priority (test_dispatching_rules: activity_priority agreement 0.97 vs FIFO 0.56, FIFO rejected); all other resource classes FIFO (vgr 1.00, mm 1.00, ov 1.00, wt 1.00, sm 1.00, pm 1.00, dm 1.00, hw 1.00).",
  "Release control: open (no WIP cap, no completion-triggered release); releases are bursty (7 bursts, sizes [8,1,1,2,2,3,1], burst_iat mean 1.6 s, gap_iat mean 377 s) per detect_release_control.",
  "Intra-case concurrency: /hbw/get_empty_bucket overlaps the preceding /vgr/pick_up_and_transport in 2 of 3 complete cases (mean overlap 26.5 s) and is modelled concurrent_with_previous; /ov/burn overlaps the preceding /hbw/store_empty_bucket in 4 cases (WF_104/WF_108 line-2 burn starts while the bucket is stored) and is modelled concurrent_with_previous for WF_104 and WF_108. All other step pairs are sequential.",
  "All resources have capacity 1 (single physical unit per name; no evidence of parallel identical units).",
  "Failure/retry semantics: one event_id = one attempt; a failed attempt (lifecycle:state=failure, error 418/401) is followed by a new event_id repeating the same activity on the same resource until success; the workpiece continues. Retry durations are not modelled in the topology phase (no distribution fitting).",
  "Quantity is deterministic per variant x activity (11 instances, 33 rows, values {4,6,8,10}; constant across the 3 lifecycle rows of each instance; overall n=11, mean 6.0, std 1.7889, min 4, max 10; value counts 4:3, 6:6, 8:1, 10:1). Mapping: /dm/cylindrical_drill(WF_1106)=4; /mm/drill: WF_102=6, WF_108=4, WF_1107=6; /pm/punch_gill(WF_104)=8; /pm/punch_recesses(WF_103)=6; /pm/punch_ribbing: WF_109=6, WF_1107=10. No distribution fitting (source: run_python on eventlog_cleaned.parquet; compute_grouped_statistics is bound to the raw log where quantity is still inside the unparsed parameters string).",
  "burn_workpiece_size at /ov/burn is categorical and deterministic per variant (13 instances, 39 rows, constant per instance): WF_101=regular, WF_102=middle, WF_103=large, WF_104=maxi, WF_105=regular, WF_108=maxi, WF_109=regular, WF_1106=middle, WF_1107=large. No distribution fitting.",
  "burn_workpiece_size at drill steps is numeric (6 instances, 18 rows): /mm/drill is deterministic per variant (WF_102=30, WF_108=30, WF_1107=40); /dm/cylindrical_drill varies per case within WF_1106 (WF_1106_21=60, WF_1106_22=50) and is modelled as discrete uniform over {50, 60} (n=2, small-sample flag). Overall drill-size sample: n=6, values {30:3, 40:1, 50:1, 60:1}, mean 38.33, std 12.02.",
  "temper_intensity is constant 'ov_1_temper_high' on all 5 /ov/temper instances (resource ov_1 only) - deterministic, no distribution fitting.",
  "hbw_slot is deterministic per activity (46 instances): hbw_1_automatic_pos for /hbw/get_empty_bucket and /hbw/store; hbw_2_automatic_pos for /hbw/store_empty_bucket and /hbw/unload. use_nfc is deterministic per activity (52 instances): true on all 4 hbw activities, false on /sm/sort.",
  "burn_workpiece_thickness is deterministic per variant (13 instances, 39 rows): thin for WF_101, WF_102, WF_103, WF_104, WF_109; thick for WF_105, WF_108, WF_1106, WF_1107. No distribution fitting.",
  "sorting_machine_ejection_position: 6 observed instances with values {1:2, 2:2, 3:2}, consistent with the spec's stochastic uniform over {1,2,3}; kept as uniform per spec, not refit.",
  "Quality extraction SKIPPED: no quality/scrap column exists in the log; all 8 failures (7x HTTP 418, 1x HTTP 401) are retryable (retry = new event_id, same activity, same resource, eventually succeeds) - no scrap, no abandonment, no rework loop. Yield is 100% of completed cases by construction.",
  "Service times (Phase 4): source is actual_duration on 'start' rows only (operation_end_time - time:timestamp, verified identical to the actual_duration column, max abs diff 0.0 s); complete_service_time is NOT used (spans scheduled->complete, includes queueing). Sample = all 184 successful attempts; the 8 failed attempts (7x HTTP 418, 1x HTTP 401) are excluded from duration samples and their successful retries' durations are used. No censoring/exclusions: all 184 durations are used, including those from the 4 incomplete cases WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (their exclusion applies to routing inference only).",
  "Service-time grouping (Phase 4): one distribution per activity; identical-hardware machine pairs performing the SAME activity are pooled (vgr_1+vgr_2, wt_1+wt_2, ov_1+ov_2, mm_1+mm_2 for /mm/drill and /mm/deburr, sm_1+sm_2 for /sm/sort and /sm/transport); single-resource activities extracted as-is; never pooled across different activities. Per-resource means within pooled pairs show no systematic split (e.g. vgr_1 42.64 s n=32 vs vgr_2 40.76 s n=18; wt_1 26.09 s n=8 vs wt_2 29.09 s n=6), consistent with pooling.",
  "VGR transport (Phase 4): a single pooled transport-time distribution for vgr_1+vgr_2 (identical hardware) is used for /vgr/pick_up_and_transport (n=50, mean 41.965 s); flagged for revisit at the modeling stage per binding context (role-based vgr_1/vgr_2 assignment may imply different transport distances).",
  "Failure probabilities (Phase 4): per-activity failure rate = failed attempts / total attempts, with HTTP 418 and 401 treated as a single unified retry mechanism (operation retries under a new event_id and eventually succeeds; workpiece continues; on_failure='retry' for all activities). Overall 8/192 = 0.0417. Nonzero rates: /vgr/pick_up_and_transport 5/55 = 0.0909, /hbw/store_empty_bucket 2/15 = 0.1333, /hbw/unload 1/17 = 0.0588; all other 17 activities 0.0. Small-sample caveat: denominators are 1-55 attempts, so 0-failure activities carry wide confidence intervals (e.g. 95% upper bound ~3/11 for /hbw/get_empty_bucket) and the 1-2 failure rates are imprecise; rates are NOT pooled across activities. 3 of the 8 failures (WF_103_29 /hbw/store_empty_bucket, WF_105_22 /hbw/store_empty_bucket, WF_108_18 /hbw/unload) have no retry visible in the log because their cases are truncated by the observation window; the retry mechanism is still assumed per binding context.",
  "Outliers (Phase 4): flagged by Tukey far fences (k=3) and KEPT as real variability (no data-defect removals): /hbw/get_empty_bucket {30.797, 43.624, 48.594}, /hw/human_review {62.25}, /mm/mill {14.437}, /ov/temper {51.453, 51.61}, /sm/sort {245.7}, /vgr/pick_up_and_transport {88.375}. /sm/sort's 245.7 s observation (sm_2) drives its high CV (1.91) and the triang fallback's theoretical mean (88.7 s) exceeds the empirical mean (50.1 s) - small-sample flag for the modeling stage.",
  "Arrival process (Phase 4): two-phase model per binding extraction plan. (1) Initial near-simultaneous burst of the FIRST 8 cases (IAT mean 0.987 s, span 6.9 s) modeled as a fixed burst with small observed offsets (categorical over 8 offsets, equal prob, no parametric fit). (2) Steady-state arrivals of the remaining 10 cases in 6 bursts (sizes 1,1,2,2,3,1) separated by inter_burst_gap (empirical quantiles, mean 377.4584 s, n=6) with intra-burst spacing from intra_burst_iat (empirical quantiles, mean 1.5894 s, n=11). Per-case release time = earliest 'scheduled' timestamp. WF_104_20 (missing first activity) release proxied by its earliest observed 'scheduled' timestamp (second step) and assumed inside the initial burst. SMALL-SAMPLE FLAG: steady-state gap sample is n=6 (IAT n=9); the tool's triang fit (mean 397.6 s) is +5% biased vs the sample mean, so an empirical-quantile gap is used to preserve the exact mean; distribution review is MANDATORY at the modeling stage before any parametric arrival model is trusted.",
  "Distribution review (Phase 4 final): all 20 activity service-time distributions and the two-phase arrival model were re-verified against eventlog_cleaned.parquet (per-activity N/mean/std/min/max, all 7 empirical-quantile tables to 1e-6, failure rates 5/55, 2/15, 1/17 = 8/192 overall, all on_failure=retry). Two triangular fallbacks were replaced by the empirical-quantile form because their theoretical means deviated materially from the empirical mean: /sm/sort (triang 88.7 s vs empirical 50.1 s, +77%, driven by the single 245.7 s sm_2 observation) and /mm/mill (triang 8.20 s vs empirical 6.67 s, +23%, driven by the single 14.437 s mm_2 observation). All other distributions kept as written. Small-sample caveats handed to the modeling stage: N<=6 for /dm/cylindrical_drill, /dm/lower, /hbw/store, /mm/drill, /mm/mill, /mm/transport_from_to, /ov/temper, /pm/punch_gill (N=1, constant), /pm/punch_recesses, /pm/punch_ribbing, /sm/sort; steady-state arrivals n=6 inter-burst gaps / n=9 IATs (arrivals.small_sample_flag=true); per-activity failure denominators 1-55 (zero-failure activities have wide upper confidence bounds, e.g. /hbw/get_empty_bucket 0/11 -> 95% upper bound ~0.26).",
  "CONCURRENCY CORRECTION (Phase 5 re-examination, supersedes the earlier 2-pair intra-case concurrency assumption): per-case timeline reconstruction of eventlog_cleaned.parquet (start rows; end = operation_end_time) found 13 adjacent-in-time overlapping step pairs across the 18 cases = 6 distinct (previous || next) pairs: (1) /hbw/store_empty_bucket || /ov/burn \u2014 4 cases (WF_104_20, WF_104_21, WF_108_17, WF_102_32; mean overlap 35.1 s): the line-2/oven burn is released while the empty bucket is still being stored; (2) /hbw/store_empty_bucket || /vgr/pick_up_and_transport \u2014 3 cases (WF_101_30, WF_103_29, WF_105_21; mean 35.1 s): the second VGR transport (to the oven) starts while the bucket is still being stored; (3) /hbw/store_empty_bucket || /wt/pick_up_and_transport \u2014 1 case (WF_1106_21; 28.9 s): the workpiece transport starts while the bucket is stored; (4) /vgr/pick_up_and_transport || /hbw/get_empty_bucket \u2014 2 cases (WF_101_30, WF_1106_22; mean 26.5 s): the warehouse fetches the empty bucket while the VGR is still transporting; (5) /hbw/get_empty_bucket || /vgr/pick_up_and_transport \u2014 1 case (WF_104_20; 21.7 s): the VGR transport starts while the bucket is still being fetched; (6) /hbw/get_empty_bucket || /mm/transport_from_to \u2014 1 case (WF_1106_22; 13.1 s): the mm transport starts while the bucket is fetched. Pairs (1) and (4) were already in the spec; pairs (2), (3), (5), (6) were MISSING and are now flagged concurrent_with_previous in the variants section (WF_101/103/105 step 4, WF_1106 step 4, WF_104 step 17, WF_1106 step 5). Evidence: overlapping_steps_per_completed_case = 1.667 (3 complete cases: WF_101_30=2, WF_102_31=0, WF_1106_22=3) reproduces the Phase 5 observed metric 1.67; all-cases value 0.722 (13/18) matches detect_intra_case_concurrency. Physical reading: the hbw_2 bucket store and the hbw_1 bucket fetch are released ahead of time (next resource requested before the current one is released), so the following transport/machine step overlaps them. Only the intra-case concurrency was changed \u2014 service-time distributions, arrival process, failure rates and early-exit probabilities are untouched. Small-sample caveat: pairs (3)-(6) rest on n=1 case each; they are kept because the Phase 5 observed metric (1.67) requires the full set to be modelled."
 ],
 "variants": [
  {
   "name": "WF_101",
   "probability": 0.111,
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
   "early_exit_probability": 0.5,
   "early_exit_after_n_steps": {
    "12": 1.0
   },
   "early_exit_after": {
    "12": 12.0
   }
  },
  {
   "name": "WF_102",
   "probability": 0.111,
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
   "early_exit_probability": 0.5,
   "early_exit_after_n_steps": {
    "10": 1.0
   },
   "early_exit_after": {
    "10": 10.0
   }
  },
  {
   "name": "WF_103",
   "probability": 0.111,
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
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "13": 0.5,
    "14": 0.5
   },
   "early_exit_after": {
    "13": 13.0,
    "14": 14.0
   }
  },
  {
   "name": "WF_104",
   "probability": 0.111,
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
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "15": 1.0
   },
   "early_exit_after": {
    "15": 15.0
   }
  },
  {
   "name": "WF_105",
   "probability": 0.111,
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
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "9": 0.5,
    "12": 0.5
   },
   "early_exit_after": {
    "9": 9.0,
    "12": 12.0
   }
  },
  {
   "name": "WF_108",
   "probability": 0.111,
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
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "13": 1.0
   },
   "early_exit_after": {
    "13": 13.0
   }
  },
  {
   "name": "WF_109",
   "probability": 0.111,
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
     "concurrent_with_previous": false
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
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "14": 1.0
   },
   "early_exit_after": {
    "14": 14.0
   }
  },
  {
   "name": "WF_1106",
   "probability": 0.111,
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
     "concurrent_with_previous": true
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
   "early_exit_probability": 0.5,
   "early_exit_after_n_steps": {
    "9": 1.0
   },
   "early_exit_after": {
    "9": 9.0
   }
  },
  {
   "name": "WF_1107",
   "probability": 0.111,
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
     "concurrent_with_previous": false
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
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "3": 0.5,
    "13": 0.5
   },
   "early_exit_after": {
    "3": 3.0,
    "13": 13.0
   }
  }
 ],
 "control_policies": {
  "queue_discipline": {
   "hbw": "priority",
   "vgr": "fifo",
   "mm": "fifo",
   "sm": "fifo",
   "wt": "fifo",
   "ov": "fifo",
   "pm": "fifo",
   "dm": "fifo",
   "hw": "fifo"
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
  "intra_case_concurrency": "6 concurrent (previous || next) step pairs: /hbw/store_empty_bucket || /ov/burn (WF_104, WF_108); /hbw/store_empty_bucket || /vgr/pick_up_and_transport (WF_101, WF_103, WF_105); /hbw/store_empty_bucket || /wt/pick_up_and_transport (WF_1106); /vgr/pick_up_and_transport || /hbw/get_empty_bucket (WF_101, WF_1106); /hbw/get_empty_bucket || /vgr/pick_up_and_transport (WF_104); /hbw/get_empty_bucket || /mm/transport_from_to (WF_1106)",
  "evidence": {
   "hbw_fifo_agreement": 0.302,
   "hbw_activity_priority_agreement": 0.837,
   "hbw_best_rule": "activity_priority",
   "hbw_n_decision_points": 43,
   "vgr_fifo_agreement": 0.526,
   "vgr_n_decision_points": 19,
   "mm_fifo_agreement": 1.0,
   "sm_fifo_agreement": 1.0,
   "wt_fifo_agreement": 1.0,
   "note": "hbw FIFO rejected (activity_priority 84% vs FIFO 30% over 43 decisions); all other classes FIFO-consistent (vgr 19 decisions all same-activity, mm/sm/wt 1-2 decisions; ov/pm/dm/hw had no mixed-activity decision points).",
   "concurrency_overlapping_steps_per_completed_case": 1.667,
   "concurrency_overlapping_steps_per_case_all": 0.722,
   "concurrency_adjacent_overlap_pairs": 13,
   "concurrency_n_cases": 18,
   "concurrency_pairs": [
    {
     "pair": "/hbw/store_empty_bucket || /ov/burn",
     "n_cases": 4,
     "mean_overlap_s": 35.1
    },
    {
     "pair": "/hbw/store_empty_bucket || /vgr/pick_up_and_transport",
     "n_cases": 3,
     "mean_overlap_s": 35.1
    },
    {
     "pair": "/hbw/store_empty_bucket || /wt/pick_up_and_transport",
     "n_cases": 1,
     "mean_overlap_s": 28.9
    },
    {
     "pair": "/vgr/pick_up_and_transport || /hbw/get_empty_bucket",
     "n_cases": 2,
     "mean_overlap_s": 26.5
    },
    {
     "pair": "/hbw/get_empty_bucket || /vgr/pick_up_and_transport",
     "n_cases": 1,
     "mean_overlap_s": 21.7
    },
    {
     "pair": "/hbw/get_empty_bucket || /mm/transport_from_to",
     "n_cases": 1,
     "mean_overlap_s": 13.1
    }
   ],
   "concurrency_note": "Phase 5 re-examination: per-case timeline reconstruction (start rows, end = operation_end_time) found 13 adjacent-in-time overlaps across 18 cases; 1.667/case on the 3 complete cases matches the Phase 5 observed metric (1.67). 4 of the 6 pairs were missing from the original 2-pair spec; they are now flagged concurrent_with_previous in variants."
  }
 },
 "initial_state": {
  "wip_at_start": 0,
  "cases_in_progress": []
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
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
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
    "source": "fit_activity_durations"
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
    "source": "fit_activity_durations"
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
    "source": "fit_activity_durations"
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
    "source": "fit_activity_durations"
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
    "source": "fit_activity_durations"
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
    "source": "fit_activity_durations"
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
    "source": "fit_activity_durations"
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
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/mm/mill",
   "eligible_resources": [
    "mm_1",
    "mm_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     5.047,
     5.0508,
     5.0545,
     5.0582,
     5.062,
     5.066,
     5.07,
     5.074,
     5.078,
     5.0902,
     5.1025,
     5.1148,
     5.127,
     5.1658,
     5.2045,
     5.2432,
     5.282,
     7.5708,
     9.8595,
     12.1482,
     14.437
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
    "mean": 6.6722,
    "n": 6,
    "source": "fit_activity_durations",
    "note": "Review: replaced triang fallback (theoretical mean 8.20 s, +23% vs empirical 6.67 s) with empirical quantiles; single 14.437 s outlier (mm_2) biases the triangular mean. Small-sample flag n=6."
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
    "source": "fit_activity_durations"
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
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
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
    "source": "fit_activity_durations"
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
    "source": "fit_activity_durations"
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
    "source": "fit_activity_durations"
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
    "source": "fit_activity_durations"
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
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     8.36,
     8.4148,
     8.4695,
     8.5242,
     8.579,
     9.3523,
     10.1255,
     10.8988,
     11.672,
     11.9062,
     12.1405,
     12.3748,
     12.609,
     12.945,
     13.281,
     13.617,
     13.953,
     71.8897,
     129.8265,
     187.7632,
     245.7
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
    "mean": 50.1455,
    "n": 6,
    "source": "fit_activity_durations",
    "note": "Review: replaced triang fallback (theoretical mean 88.7 s, +77% vs empirical 50.1 s) with empirical quantiles; single 245.7 s outlier (sm_2) biases the triangular mean. Small-sample flag n=6."
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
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
    "source": "fit_activity_durations"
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
    "source": "fit_activity_durations"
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
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  }
 ],
 "arrivals": {
  "model": "two_regime_bursts",
  "burst_size": {
   "family": "categorical",
   "params": {},
   "values": [
    1.0,
    2.0,
    3.0
   ],
   "probs": [
    0.5,
    0.3333,
    0.1667
   ],
   "mean": 1.6667,
   "n": 6,
   "source": "extract_inter_arrival_times",
   "note": "Steady-state burst sizes only (1,1,2,2,3,1). The one-time initial burst of 8 is handled by initial_burst, not this distribution."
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
   "source": "extract_inter_arrival_times"
  },
  "inter_burst_gap": {
   "family": "empirical_quantiles",
   "params": {},
   "quantiles": [
    93.406176,
    118.914565,
    144.422954,
    169.931343,
    195.439732,
    220.948121,
    246.45651,
    271.964899,
    297.473288,
    322.981677,
    348.490066,
    373.998455,
    399.506844,
    425.015233,
    450.523622,
    476.032011,
    501.5404,
    527.048789,
    552.557178,
    578.065567,
    603.573956,
    629.082345,
    654.590734,
    680.099123,
    705.607512,
    731.115901,
    756.62429,
    782.132679,
    799.956625
   ],
   "quantile_probs": [
    0.0,
    0.0357,
    0.0714,
    0.1071,
    0.1429,
    0.1786,
    0.2143,
    0.25,
    0.2857,
    0.3214,
    0.3571,
    0.3929,
    0.4286,
    0.4643,
    0.5,
    0.5357,
    0.5714,
    0.6071,
    0.6429,
    0.6786,
    0.7143,
    0.75,
    0.7857,
    0.8214,
    0.8571,
    0.8929,
    0.9286,
    0.9643,
    1.0
   ],
   "mean": 377.4584,
   "n": 6,
   "source": "extract_inter_arrival_times",
   "note": "Empirical (no parametric fit) to preserve the exact sample mean 377.4584 s; n=6 is too small for a reliable triang/gamma fit (tool triang fit gave mean 397.6, +5% bias)."
  },
  "initial_burst": {
   "family": "constant",
   "params": {
    "value": 8.0
   },
   "mean": 8.0,
   "n": 8,
   "source": "extract_inter_arrival_times",
   "note": "Initial burst SIZE = 8 cases (binding constraint #6: 'initial near-simultaneous burst of the FIRST 8 cases'; arrivals.steady_state: '7 bursts, sizes [8,1,1,2,2,3,1]'). The compiler's two_regime_bursts handler reads initial_burst as a burst-size sampler and spaces the 8 cases with intra_burst_iat; the exact fixed observed offsets (0.0, 0.906, 2.562, 4.047, 4.688, 5.501, 6.011, 6.907 s; IAT mean 0.987 s, span 6.9 s) cannot be expressed in the current schema (compiler limitation) - spacing therefore uses intra_burst_iat (mean 1.59 s) instead of the observed initial-burst IAT. WF_104_20 (missing first activity) release proxied by its earliest observed 'scheduled' timestamp and assumed inside this burst."
  },
  "steady_state": {
   "n_cases": 10,
   "n_iat": 9,
   "gap_mean_s": 377.4584,
   "note": "Remaining 10 cases arrive in 6 bursts (sizes 1,1,2,2,3,1) separated by inter_burst_gap; intra-burst spacing from intra_burst_iat. Small sample (n=6 gaps, n=9 IAT) -> distribution review flag."
  },
  "small_sample_flag": true,
  "source": "extract_inter_arrival_times"
 }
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
