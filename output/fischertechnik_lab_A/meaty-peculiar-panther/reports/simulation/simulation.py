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
  "[evidence override, source=context_file] variant WF_101: spec early_exit_probability 0.00 vs observed 0.50 (1 of 2 cases stop mid-process inside the window \u2014 not censored) \u2014 justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.",
  "[evidence override, source=context_file] variant WF_102: spec early_exit_probability 0.00 vs observed 0.50 (1 of 2 cases stop mid-process inside the window \u2014 not censored) \u2014 justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.",
  "[evidence override, source=context_file] variant WF_103: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window \u2014 not censored) \u2014 justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.",
  "[evidence override, source=context_file] variant WF_104: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window \u2014 not censored) \u2014 justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.",
  "[evidence override, source=context_file] variant WF_105: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window \u2014 not censored) \u2014 justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.",
  "[evidence override, source=context_file] variant WF_108: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window \u2014 not censored) \u2014 justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.",
  "[evidence override, source=context_file] variant WF_109: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window \u2014 not censored) \u2014 justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.",
  "[evidence override, source=context_file] variant WF_1106: spec early_exit_probability 0.00 vs observed 0.50 (1 of 2 cases stop mid-process inside the window \u2014 not censored) \u2014 justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.",
  "[evidence override, source=context_file] variant WF_1107: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window \u2014 not censored) \u2014 justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.",
  "Canonical warehouse-return tail: for every variant the end-of-process sequence hbw_1/get_empty_bucket -> vgr_1/pick_up_and_transport -> hbw_1/store is mandatory; its absence in a case is time-window truncation, not optionality (context).",
  "WF_104 cross-line routing is intentional (two-stage design: line-2 burn/mill/sort then line-1 deburr/transport/punch_gill); cross-line routing is allowed for WF_104 only (context).",
  "Role-based VGR assignment: vgr_2 performs the first transport of each case (hbw_2 -> first machine), vgr_1 performs all subsequent transports; documented source-data exceptions are honored (context).",
  "Sorting-machine ejection position is modelled as stochastic, uniform over {1,2,3} (context).",
  "The 8 failure events (HTTP 418 precondition / 401 auth) are modelled as retryable: the operation retries and eventually succeeds, and the workpiece continues (context).",
  "The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference only; they are retained for service-time and arrival estimation (context).",
  "Variant mix is uniform 1/9 per variant: 18 released cases, exactly 2 per variant (detect_censoring all_cases variant_mix).",
  "Release control is open with bursty releases (7 bursts, mean burst size 2.6, gap IAT mean ~377 s, burst IAT mean ~1.6 s); no WIP cap and no completion-triggered release detected (detect_release_control).",
  "hbw queue discipline is activity priority (FIFO rejected: 56% vs 97% agreement), order /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload; vgr is FIFO (100% agreement) (test_dispatching_rules).",
  "Intra-case concurrency: /hbw/store_empty_bucket overlaps the next step /ov/burn (4 cases, mean 38.7 s) and /vgr/pick_up_and_transport (3 cases, mean 35.1 s); these are modelled as concurrent, not a strictly sequential chain (detect_intra_case_concurrency).",
  "Waiting is dominated by extraneous (resource-idle) delay: 64% overall, driven by hbw (mean 289 s, p90 924 s) and vgr (contention 46%); this is hand-off/transport/release delay, not queueing (decompose_waiting_times).",
  "WF_104 head: the only non-excluded WF_104 case (WF_104_20) is flagged missing_first_activity (no /hbw/unload). Since the context makes only the warehouse-return TAIL canonical, the /hbw/unload head for WF_104 is an inference: all 8 other variants and the system-level inferred first_activity start with /hbw/unload, so WF_104_20's missing head is treated as left-truncation (case released at/just before window start) and /hbw/unload is included as WF_104's first step.",
  "quantity (holes/punches) is deterministic per activity in the observed sample: /dm/cylindrical_drill=4 (n=2), /pm/punch_recesses=6 (n=2), /pm/punch_gill=8 (n=1), /pm/punch_ribbing in {6,10} (n=2, one each), /mm/drill in {4,6} (n=4: 3x6, 1x4). No stochastic distribution is fitted; per-value samples are too sparse (n<=4) to separate (quantities_quality_report, run_python on eventlog_cleaned.parquet).",
  "No evidence that quantity drives processing time: pooled drill-family (/mm/drill + /dm/cylindrical_drill) mean duration is 17.76 s at quantity 4 (n=3) vs 17.49 s at quantity 6 (n=3), corr(quantity,dur) = -0.020; the 5.28 s /mm/drill outlier at quantity 4 dominates the spread. Duration dependence on quantity is unverified and not modelled (quantities_quality_report).",
  "workpiece_size at /ov/burn is deterministic per variant (13 burn instances, 1 unique size per variant): WF_101=regular, WF_102=middle, WF_103=large, WF_104=maxi, WF_105=regular, WF_108=maxi, WF_109=regular, WF_1106=middle, WF_1107=large. Modelled as a variant->size lookup, no distribution (quantities_quality_report).",
  "Burn duration increases monotonically with workpiece size (pooled ov_1+ov_2): regular 23.55 s (n=5), middle 29.37 s (n=2), large 33.30 s (n=3), maxi 38.50 s (n=3); within-size spread is small (std <= 3.5 s). Size is a candidate duration modifier at /ov/burn, to be revisited at the modeling stage (quantities_quality_report).",
  "burn_workpiece_thickness (thin/thick) shows no independent duration effect at /ov/burn: thin 28.57 s (n=8) vs thick 32.67 s (n=5), but thickness is confounded with size (e.g. all 3 regular burns are thin/thick mixed, all maxi are thin except one thick); not modelled separately (quantities_quality_report).",
  "Drill diameter (workpiece_size numeric 30/40/50/60 at /mm/drill and /dm/cylindrical_drill) shows a positive duration trend (corr 0.815, n=6: 30->12.29 s n=3, 40->20.91 s, 50->21.97 s, 60->26.02 s) but per-value samples are too sparse (n<=3) to separate from quantity effects; pooled within activity and noted as unverified dependence (quantities_quality_report).",
  "temper_intensity is constant 'ov_1_temper_high' on all 5 observed /ov/temper instances (all on ov_1; durations 51.45-51.61 s, std 0.056 s) - no variation to test; recorded for reference only, not a stochastic model input (quantities_quality_report).",
  "No quality extraction: the log contains no defect/rework/scrap/quality columns (confirmed via column mapping report and cleaned schema); quality is not modelled (quantities_quality_report).",
  "Skipped parameters (not stochastic model inputs): hbw_slot, use_nfc, start_position, end_position (deterministic routing/position data); sorting_machine_ejection_position (already specified stochastic uniform over {1,2,3}); temper_intensity and burn_workpiece_thickness (reference only, see above) (quantities_quality_report).",
  "Service times (E1): duration = operation_end_time - time:timestamp on the `start` lifecycle row only (complete_service_time never used - it includes queueing). 184 successful attempts sampled; the 8 failed attempts (5x /vgr/pick_up_and_transport @ vgr_1, 2x /hbw/store_empty_bucket @ hbw_2, 1x /hbw/unload @ hbw_2; HTTP 418/401) are precondition failures excluded from duration samples (they feed failure rates / retry delay).",
  "Service times: machine-pair pooling applied where the same activity runs on both identical-hardware machines (vgr_1+vgr_2, ov_1+ov_2, wt_1+wt_2, mm_1+mm_2, sm_1+sm_2); never pooled across different activities. Single-resource activities kept separate (fit_activity_durations, group_by=activity, exclude_case_ids=[]).",
  "VGR pooling flag (revisit at modeling stage): one transport-time distribution pools vgr_1 (all subsequent transports, n=32, mean 42.64 s, std 15.81 s) and vgr_2 (first transport of each case, n=18, mean 40.76 s, std 3.73 s); identical hardware per binding rule, but vgr_1's spread is ~4x vgr_2's - the role split (first vs subsequent transport) may deserve separate distributions.",
  "workpiece_size at /ov/burn is categorical and deterministic per variant (1 unique size per variant, 13 burn instances): WF_101=regular, WF_102=middle, WF_103=large, WF_104=maxi, WF_105=regular, WF_108=maxi, WF_109=regular, WF_1106=middle, WF_1107=large. Modelled as a variant->size lookup (no distribution). Burn duration increases monotonically with size (regular 23.55 s n=5, middle 29.37 s n=2, large 33.30 s n=3, maxi 38.50 s n=3) - candidate size modifier to revisit at modeling stage.",
  "Drill diameter (workpiece_size numeric 30/40/50/60 at /mm/drill, /dm/cylindrical_drill; /dm/lower rows have no size populated) shows a positive duration trend (corr 0.815, n=6) but per-value samples are too sparse (n<=3) to separate from quantity effects; pooled within activity and noted as unverified dependence.",
  "Sparse estimates flagged (n < 5, deterministic/bounded fallback per binding rule 7): /mm/drill (n=4), /mm/transport_from_to (n=2), /pm/punch_recesses (n=2), /pm/punch_gill (n=1, constant 27.484 s), /pm/punch_ribbing (n=2), /dm/lower (n=2), /dm/cylindrical_drill (n=2), /hbw/store (n=3).",
  "Outliers kept (real variability, no data defect): /sm/sort 245.7 s (WF_108_17 @ sm_2, start 15:30:40.099 -> end 15:34:45.799, clean lifecycle, HTTP 200) and /mm/mill 14.437 s (WF_104_20 @ mm_2, maxi workpiece vs ~5.1 s on mm_1). No durations were removed.",
  "The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are RETAINED for service-time estimation (binding rule 6; excluded from routing inference only). WF_108_18's only in-window instance is the failed /hbw/unload, so it contributes 0 duration samples; the other 3 contribute 8 successful samples.",
  "Resource-level differences observed but pooled per binding rule (revisit at modeling stage): /sm/transport sm_1 mean 19.92 s (n=5) vs sm_2 14.53 s (n=4); /mm/mill mm_1 5.12 s (n=5) vs mm_2 14.44 s (n=1); /sm/sort sm_1 11.70 s (n=4) vs sm_2 127.03 s (n=2, driven by the 245.7 s outlier); /wt/pick_up_and_transport wt_1 26.09 s (n=8) vs wt_2 29.09 s (n=6).",
  "Failure probabilities (failed attempts / all attempts, unified 418/401 retry mechanism): /vgr/pick_up_and_transport 5/55 = 0.0909, /hbw/store_empty_bucket 2/15 = 0.1333, /hbw/unload 1/17 = 0.0588; all other activities 0. on_failure='retry' for all activities.",
  "[evidence override, source=tool_evidence] arrivals: the spec implies ~25 released cases over the window, observed 18 (+39%) \u2014 check gap / burst parameters \u2014 justification: The burst_size / intra_burst_iat / inter_burst_gap parameters are copied verbatim from the extract_inter_arrival_times tool's `recommended` block, which is the binding instruction for the two_regime_bursts model. The tool's rate check (~25 implied vs 18 observed) is a small-sample artifact: the window is short (3183 s, 18 cases) and the inter_burst_gap triang is fit to only n=6 gaps, so its mean (377.5 s) underestimates the true gap and overstates the implied rate. The observed sample is the ground truth (18 cases); the parameters are the best available fit to it and are not adjusted to force a rate match, per the 'copy numbers verbatim from tool results' rule."
 ],
 "variants": [
  {
   "name": "WF_101",
   "probability": 0.1111,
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
   "probability": 0.1111,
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
   "probability": 0.1111,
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
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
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
   "probability": 0.1111,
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
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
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
   "probability": 0.1111,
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
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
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
   "probability": 0.1111,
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
   "probability": 0.1111,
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
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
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
   "probability": 0.1111,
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
   "probability": 0.1111,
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
  "intra_case_concurrency": "/hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport",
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
 "activities": [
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
    "std": 5.7976,
    "min": 32.735,
    "max": 52.248
   },
   "failure_probability": 0.0588,
   "on_failure": "retry",
   "retry_delay": {
    "family": "constant",
    "params": {
     "value": 26.53
    },
    "mean": 26.53,
    "n": 8,
    "source": "run_python (per-failure start-scheduled gap, 8 pooled 418/401-unified; simulation value = 7x418 precondition-retry mean 26.53 s)",
    "note": "SPARSE (n=8), PROXY. Basis: mean of the 7x418 precondition-retry start-scheduled gaps (robust to the single atypical 401 auth-recovery of 1140.5 s, which is retained in the n=8 pool but excluded from the central value). E4 definition (scheduled(retry) - complete(failed)) yields n=0 because the retry is not a separately-logged event; the start-scheduled gap is used as the proxy. The 8-pooled 418/401-unified mean is 165.78 s (outlier-dominated by the 401). Not present in the extraction reports (deferred to E4)."
   }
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
    "std": 12.7954,
    "min": 13.109,
    "max": 88.375
   },
   "failure_probability": 0.0909,
   "on_failure": "retry",
   "retry_delay": {
    "family": "constant",
    "params": {
     "value": 26.53
    },
    "mean": 26.53,
    "n": 8,
    "source": "run_python (per-failure start-scheduled gap, 8 pooled 418/401-unified; simulation value = 7x418 precondition-retry mean 26.53 s)",
    "note": "SPARSE (n=8), PROXY. Basis: mean of the 7x418 precondition-retry start-scheduled gaps (robust to the single atypical 401 auth-recovery of 1140.5 s, which is retained in the n=8 pool but excluded from the central value). E4 definition (scheduled(retry) - complete(failed)) yields n=0 because the retry is not a separately-logged event; the start-scheduled gap is used as the proxy. The 8-pooled 418/401-unified mean is 165.78 s (outlier-dominated by the 401). Not present in the extraction reports (deferred to E4)."
   },
   "flag": "vgr_pooling_revisit: single transport-time distribution pooling vgr_1 (all subsequent transports, n=32, mean 42.64 s, std 15.81) and vgr_2 (first transport of each case, n=18, mean 40.76 s, std 3.73); identical hardware, pooled per binding rule; revisit split at the modeling stage"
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
    "std": 3.8518,
    "min": 32.641,
    "max": 44.867
   },
   "failure_probability": 0.1333,
   "on_failure": "retry",
   "retry_delay": {
    "family": "constant",
    "params": {
     "value": 26.53
    },
    "mean": 26.53,
    "n": 8,
    "source": "run_python (per-failure start-scheduled gap, 8 pooled 418/401-unified; simulation value = 7x418 precondition-retry mean 26.53 s)",
    "note": "SPARSE (n=8), PROXY. Basis: mean of the 7x418 precondition-retry start-scheduled gaps (robust to the single atypical 401 auth-recovery of 1140.5 s, which is retained in the n=8 pool but excluded from the central value). E4 definition (scheduled(retry) - complete(failed)) yields n=0 because the retry is not a separately-logged event; the start-scheduled gap is used as the proxy. The 8-pooled 418/401-unified mean is 165.78 s (outlier-dominated by the 401). Not present in the extraction reports (deferred to E4)."
   }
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
    "std": 6.665,
    "min": 21.422,
    "max": 41.782
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "context_parameters": {
    "workpiece_size": {
     "kind": "deterministic_variant_lookup",
     "mapping": {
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
     "note": "categorical, deterministic per variant (1 unique size per variant across 13 burn instances); no distribution. Duration increases monotonically with size (regular 23.55 s n=5, middle 29.37 s n=2, large 33.30 s n=3, maxi 38.50 s n=3) - candidate size modifier to revisit at modeling stage"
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
    "std": 0.0561,
    "min": 51.453,
    "max": 51.61
   },
   "failure_probability": 0.0,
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
    "std": 1.546,
    "min": 25.906,
    "max": 29.235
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
    "family": "triang",
    "params": {
     "c": 0.005911,
     "loc": 5.047,
     "scale": 9.39
    },
    "mean": 6.6722,
    "n": 6,
    "source": "fit_activity_durations",
    "std": 3.8049,
    "min": 5.047,
    "max": 14.437
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "note": "mm_1 n=5 mean 5.12 s (tight); single mm_2 sample 14.44 s (WF_104_20, maxi workpiece) inflates pooled spread; triang fallback mean 8.20 s vs empirical 6.67 s - revisit at modeling stage"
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
    "std": 0.3611,
    "min": 14.046,
    "max": 15.047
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
    "std": 6.5698,
    "min": 5.281,
    "max": 20.906
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "sparse_estimate": true,
   "note": "n=4 < 5: bounded triang fallback, flagged. workpiece_size (diameter 30/40) and quantity (4/6) per-value samples too sparse to separate; pooled. 5.281 s sample (qty 4, dia 30) is a genuine low, kept"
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
    "std": 0.3868,
    "min": 12.594,
    "max": 13.141
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "sparse_estimate": true,
   "note": "n=2 < 5: bounded triang fallback, flagged"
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
    "std": 95.8274,
    "min": 8.36,
    "max": 245.7
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "sparse_estimate": true,
   "note": "SPARSE (n=6) AND outlier-dominated: 245.7 s sample (WF_108_17 @ sm_2, start 15:30:40 -> end 15:34:45) is genuine long service, kept (no data defect); sm_1 n=4 mean 11.70 s vs sm_2 n=2 mean 127.03 s - revisit at modeling stage; triang fallback mean 88.73 s vs empirical 50.15 s (the single 245.7 s outlier pulls the triangular mean up). Kept pooled (no resource split, no mixture), outlier included."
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
    "std": 3.0105,
    "min": 14.39,
    "max": 21.578
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "note": "sm_1 n=5 mean 19.92 s vs sm_2 n=4 mean 14.53 s - possible resource difference, pooled per binding rule; revisit at modeling stage"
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
    "std": 0.2652,
    "min": 23.453,
    "max": 23.828
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "sparse_estimate": true,
   "note": "n=2 < 5: bounded triang fallback, flagged"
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
    "std": 0.0,
    "min": 27.484,
    "max": 27.484
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "sparse_estimate": true,
   "note": "n=1 < 5: deterministic single observation, flagged"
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
    "std": 5.4143,
    "min": 23.562,
    "max": 31.219
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "sparse_estimate": true,
   "note": "n=2 < 5: bounded triang fallback, flagged"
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
    "std": 0.1881,
    "min": 13.875,
    "max": 14.141
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "sparse_estimate": true,
   "note": "n=2 < 5: bounded triang fallback, flagged; workpiece_size/quantity not populated for these rows"
  },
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
    "std": 2.861,
    "min": 21.969,
    "max": 26.015
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "sparse_estimate": true,
   "note": "n=2 < 5: bounded triang fallback, flagged; diameter 50/60 per-value samples too sparse to separate; pooled"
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
    "std": 19.21,
    "min": 0.438,
    "max": 62.25
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "note": "highly right-skewed (median 3.75 s, max 62.25 s) - human review time is highly variable; empirical quantiles preserve the skew"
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
    "std": 5.0379,
    "min": 30.797,
    "max": 48.594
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
    "std": 3.9507,
    "min": 34.641,
    "max": 42.344
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "sparse_estimate": true,
   "note": "n=3 < 5: bounded triang fallback, flagged"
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
   "source": "extract_inter_arrival_times"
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
   "family": "triang",
   "params": {
    "c": 0.291535,
    "loc": 93.406176,
    "scale": 706.550449
   },
   "mean": 377.4584,
   "n": 6,
   "source": "extract_inter_arrival_times"
  },
  "primary_model": "two_phase_binding",
  "model_note": "PRIMARY model (per logged decision, autonomous mode): the binding two-phase structure, parameterized by the observed data (phase1_initial_burst + phase2_steady_state). The tool's generic two_regime_bursts form (burst_size + intra_burst_iat + inter_burst_gap) over-generates cases (~25 vs 18 observed over the 3183 s window) and is retained ONLY as the documented alternative. The top-level model enum is kept as 'two_regime_bursts' for schema compatibility only (the schema requires the three generic fields at top level for this enum value).",
  "documented_alternative_note": "The top-level burst_size / intra_burst_iat / inter_burst_gap are the tool's generic two_regime_bursts parameters, kept verbatim from the extract_inter_arrival_times recommended block. Per the logged decision (autonomous mode) they are a DOCUMENTED ALTERNATIVE ONLY, not the primary model: the generic form over-generates cases (~25 vs 18 observed over the 3183 s window). The primary model is the binding two-phase structure in phase1_initial_burst + phase2_steady_state.",
  "phase1_initial_burst": {
   "n_cases": 8,
   "release": "near-simultaneous at window start (t=0)",
   "burst_spread_s": 6.905798,
   "spread_definition": "max - min of the 8 first-/hbw/unload arrival times",
   "distribution": {
    "family": "uniform",
    "params": {
     "loc": 0.0,
     "scale": 6.905798
    },
    "mean": 3.4529,
    "n": 8,
    "source": "run_python (binding rule: max-min of first 8 /hbw/unload arrivals)"
   },
   "intra_burst_iat_observed_s": [
    0.906,
    1.656,
    1.485,
    0.641,
    0.813,
    0.51,
    0.896
   ],
   "intra_burst_iat_mean_s": 0.9865,
   "note": "Each of the 8 cases is released at a uniform time within [0, 6.905798] s."
  },
  "phase2_steady_state": {
   "n_cases": 10,
   "n_iat": 9,
   "arrival_mode": "individual cases (one at a time)",
   "interarrival": {
    "family": "empirical",
    "params": {
     "values_s": [
      1751.328,
      2.359,
      0.812,
      138.298,
      0.687,
      93.406,
      5.531,
      2.0,
      280.906
     ]
    },
    "mean": 252.814,
    "median": 5.531,
    "min": 0.687,
    "max": 1751.328,
    "std": 569.947,
    "cv": 2.254,
    "n": 9,
    "source": "run_python (binding rule: 9 inter-arrival times of the 10 steady-state cases)"
   },
   "sparse_flag": "SPARSE (n=9): the 9 IATs mix within-sub-burst spacing (~0.7-7.5 s) and inter-burst gaps (~93-1751 s); deterministic-mean fallback acceptable if fitting is poor.",
   "note": "Do NOT use the tool's inter_burst_gap (triang, mean 377.4584 s, n=6) as the primary steady-state parameter; it belongs to the documented alternative only."
  },
  "variant_mix": {
   "family": "categorical",
   "values": [
    "WF_101",
    "WF_102",
    "WF_103",
    "WF_104",
    "WF_105",
    "WF_108",
    "WF_109",
    "WF_1106",
    "WF_1107"
   ],
   "probs": [
    0.1111,
    0.1111,
    0.1111,
    0.1111,
    0.1111,
    0.1111,
    0.1111,
    0.1111,
    0.1111
   ],
   "n": 18,
   "source": "run_python (variant mix check on eventlog_cleaned.parquet)",
   "note": "Uniform 1/9 per variant; exactly 2 cases per variant (18 total). Confirmed, no separate extraction needed."
  },
  "flags": [
   "PRIMARY model switched to the binding two-phase structure (two_phase_binding) per logged decision (autonomous mode): the tool's generic two_regime_bursts form over-generates cases (~25 vs 18 observed over the 3183 s window). Top-level model enum kept as 'two_regime_bursts' for schema compatibility only.",
   "Arrival time = scheduled time of the case's first /hbw/unload (binding rule). The extract_inter_arrival_times tool used earliest-timestamp-per-case as a proxy; the two definitions differ for WF_104_20 and WF_1106_22 (see flags).",
   "WF_104_20 is LEFT-TRUNCATED: it has no /hbw/unload event (first observed event is a vgr_2 /vgr/pick_up_and_transport at 640.4 s). It is excluded from the arrival sample (17 observed /hbw/unload arrivals) but RETAINED for service-time estimation. Treated as released at/just before window start (left-censored).",
   "WF_1106_22 ANOMALY: its /hbw/get_empty_bucket (a_33643) is scheduled at 1440.4 s, BEFORE its /hbw/unload (a_33479) at 1761.4 s. This is a log ordering anomaly; the unload time (1761.4 s) is used as the arrival per the binding rule.",
   "Two-phase structure (binding): Phase 1 = initial burst of 8 cases (spread 6.905798 s, near-simultaneous at window start); Phase 2 = steady state (10 individual cases, 9 IATs, n=9, sparse).",
   "Phase 2 steady-state IAT sample is sparse (n=9); deterministic-mean fallback acceptable if fitting is poor. The tool's inter_burst_gap triang (n=6, mean 377.4584 s) is NOT the primary parameter - it belongs to the documented alternative only.",
   "The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are RETAINED for arrival estimation (excluded from routing inference only).",
   "Release control is open with bursty releases (no WIP cap, no completion-triggered release); 7 bursts, mean burst size 2.571, gap IAT mean ~377 s, burst IAT mean ~1.6 s (detect_release_control / extract_inter_arrival_times)."
  ]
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
