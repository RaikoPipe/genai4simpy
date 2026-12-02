# Extraction Plan Report — Fischertechnik Lab A

## 1. Scope and Data Summary

| Parameter | Value |
|-----------|-------|
| Source | Fischertechnik Lab A event log |
| Rows | 576 (192 scheduled + 192 start + 192 complete) |
| Cases | 18 (3 complete, 3 right-censored, 12 incomplete interior) |
| Variants | 9 (uniform mix, 1/9 each) |
| Observation window | 3183.2 s (~53 min) |
| Layout | Lifecycle (start/complete timestamps per event_id) |

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| **durations-processing-times-agent** | **YES** | Lifecycle layout provides start→complete timestamps for all 192 activity instances. Extract service times per activity. |
| **inter-arrival-times-agent** | **YES** | Bursty arrival pattern confirmed (bursts of 1–8 cases, mean gap 377 s). Extract inter-arrival times and burst structure. |
| **quantities-quality-agent** | **NO** | No quantity or quality columns in the cleaned dataset. `parameter_hbw_slot` and `parameter_use_nfc` are variant configuration parameters, not quality outcomes. `burn_workpiece_size` is context-dependent (categorical at `/ov/burn`, numeric at drill steps) and handled as a variant parameter, not a quality metric. |
| **distribution-fitting-agent** | **YES** | Required to fit distributions to extracted service times, inter-arrival times, and failure rates. |

## 3. Service Time Extraction

### 3.1 Grouping Strategy

**Primary grouping: per activity** (activity name from `concept:name`).

**Resource-specific pooling rules:**
- **VGR transport**: Pool all `/vgr/pick_up_and_transport` durations across vgr_1 and vgr_2 into a single transport-time distribution (identical hardware). **Flag for revisit** at modeling stage — vgr_2 performs first transport from hbw_2, vgr_1 performs all subsequent transports, which may have different distance profiles.
- **Machine pairs performing the same activity**: Pool only when the activity is identical (e.g., `/mm/mill` on mm_1 and mm_2; `/mm/drill` on mm_1 and mm_2). Never pool across different activities.
- **All other activities**: Single resource per activity, no pooling needed.

### 3.2 Activity List for Extraction

Extract service times for all activities observed in the routing sequences:

| Activity | Resources | Pooling |
|----------|-----------|---------|
| `/hbw/unload` | hbw_2 | Single resource |
| `/hbw/store_empty_bucket` | hbw_2 | Single resource |
| `/hbw/get_empty_bucket` | hbw_1 | Single resource |
| `/hbw/store` | hbw_1 | Single resource |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | **Pool** (identical hardware) |
| `/ov/burn` | ov_1, ov_2 | Pool (same activity) |
| `/ov/temper` | ov_1 | Single resource |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | Pool (same activity) |
| `/mm/mill` | mm_1, mm_2 | Pool (same activity) |
| `/mm/drill` | mm_1, mm_2 | Pool (same activity) |
| `/mm/deburr` | mm_1, mm_2 | Pool (same activity) |
| `/mm/transport_from_to` | mm_2 | Single resource |
| `/sm/sort` | sm_1, sm_2 | Pool (same activity) |
| `/sm/transport` | sm_1, sm_2 | Pool (same activity) |
| `/pm/punch_recesses` | pm_1 | Single resource |
| `/pm/punch_gill` | pm_1 | Single resource |
| `/pm/punch_ribbing` | pm_1 | Single resource |
| `/dm/lower` | dm_2 | Single resource |
| `/dm/cylindrical_drill` | dm_2 | Single resource |
| `/hw/human_review` | hw_1 | Single resource |

### 3.3 Censoring and Exclusion

**Excluded from processing time estimation:**
- Right-censored cases with minimal activity: WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (4 cases)
- Any activity instance that is right-censored (started but not completed within the window)

**Included:**
- All 3 complete cases (WF_101_30, WF_102_31, WF_1106_22)
- Partially completed activities from truncated cases (where start→complete pair exists)
- Failed attempts (lifecycle:state = "failure") — include their duration as they represent actual processing time before retry

**Note on retries:** Each `event_id` represents one attempt. Failed attempts (response codes 418/401) have their own start→complete duration and should be included in service time estimation. The retry appears as a new `event_id` with the same activity name.

## 4. Failure Rate Extraction

### 4.1 Failure Events

| Response Code | Count | Affected Cases |
|--------------|-------|----------------|
| 418 | 7 | WF_103_29, WF_103_30, WF_104_20, WF_105_22, WF_109_15, WF_1106_21 |
| 401 | 1 | WF_108_18 |

### 4.2 Extraction Strategy

- **Model**: Per-activity failure rates (not per-resource)
- **Unified retry mechanism**: Treat 418 and 401 as a single retry trigger. A failure causes the operation to be re-attempted (new `event_id`), and the workpiece continues.
- **Calculation**: For each activity, compute failure rate = (number of failed attempts) / (total attempts including retries)
- **Sparse data handling**: With only 8 failures across 192 attempts, many activities will have zero observed failures. Report per-activity rates with confidence intervals; flag activities with zero failures as "insufficient data for rate estimation."

### 4.3 Activities with Observed Failures

Extract failure rates for all activities, but pay particular attention to:
- Activities in the affected cases (WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106)
- Identify which specific activities failed in each case

## 5. Inter-Arrival Time Extraction

### 5.1 Arrival Pattern

**Model**: Bursty arrival process (two-regime)

| Parameter | Value |
|-----------|-------|
| Burst size (mean) | 2.571 (range: 1–8) |
| Within-burst IAT (mean) | 1.589 s |
| Between-burst gap (mean) | 377.458 s |
| Burst-to-gap ratio | ~237 |

### 5.2 Extraction Strategy

- **Burst identification**: The first 8 cases form one burst at the start of the observation window (t₀ = 2021-07-06T15:08:27). This is part of the observed burst sizes, not an extra arrival stream.
- **Extract**: 
  1. Inter-arrival times between case releases (first `scheduled` transition per case)
  2. Burst sizes (number of cases per burst)
  3. Within-burst IATs (short gaps ≤ threshold)
  4. Between-burst gaps (long gaps > threshold)
- **Threshold**: Use the bimodal distribution of IATs to identify the gap between within-burst and between-burst regimes (likely around 30–60 s based on the 1.6 s vs 377 s means)

### 5.3 Release Control

- **Verdict**: Open system with bursty releases (NOT completion-triggered)
- **Max WIP**: 12
- **Time-averaged WIP**: 6.91

## 6. Quantity and Quality — Skipped

**Reason**: No quantity or quality columns exist in the cleaned dataset. The following parameters are variant configuration, not quality metrics:
- `parameter_hbw_slot`: HBW slot configuration (hbw_1_automatic_pos, hbw_2_automatic_pos, or NaN)
- `parameter_use_nfc`: NFC usage flag (true/false or NaN)
- `burn_workpiece_size`: Context-dependent parameter — categorical at `/ov/burn` (deterministic per variant), numeric at drill steps

These are handled as variant-specific parameters in the routing model, not as stochastic quality outcomes.

## 7. Distribution Fitting

### 7.1 Distributions to Fit

| Parameter | Data Source | Notes |
|-----------|-------------|-------|
| Service times per activity | start→complete durations | Pool by activity; pool VGR across resources |
| Within-burst IAT | Short gaps between case releases | Likely exponential or deterministic |
| Between-burst gaps | Long gaps between bursts | Likely exponential |
| Burst sizes | Count of cases per burst | Discrete distribution (Poisson or empirical) |
| Failure rates per activity | Failed attempts / total attempts | Binomial proportion with confidence intervals |

### 7.2 Sparse Data Handling

- **Small samples**: Many activities have fewer than 10 observations. Use non-parametric methods or empirical distributions where parametric fitting is unreliable.
- **Zero failures**: Activities with no observed failures should be flagged for sensitivity analysis rather than assumed to have zero failure rate.
- **VGR pooling**: Fit a single distribution for all VGR transport times, but flag for revisit if the pooled distribution has poor fit (may indicate different distance profiles for vgr_1 vs vgr_2).

## 8. Execution Order

1. **durations-processing-times-agent**: Extract service times per activity (with pooling rules)
2. **inter-arrival-times-agent**: Extract burst structure and IATs
3. **distribution-fitting-agent**: Fit distributions to all extracted parameters
4. **Failure rates**: Extract per-activity failure rates (can be done in parallel with step 1)

## 9. Open Questions for Modeling Stage

1. **VGR transport pooling**: Single distribution for vgr_1 and vgr_2 is flagged for revisit. If the pooled distribution fits poorly, split by resource.
2. **WF_102 routing variation**: WF_102_32 shows `/hbw/store_empty_bucket` → `/ov/burn` before line-2 machining. Is this a routing variant or data anomaly?
3. **WF_1106 routing variation**: WF_1106_21 includes `/hbw/store_empty_bucket` after first transport, but WF_1106_22 does not.
4. **Early exit rates**: 50% rejection at `/hw/human_review` for WF_101, WF_102, WF_105 is based on only 2 cases per variant. May be sampling noise.
5. **Burst stability**: The gap IAT (377 s) is long relative to the observation window (3183 s). Burst pattern may not be stable over longer periods.
