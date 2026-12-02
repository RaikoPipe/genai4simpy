# Extraction Plan Report — Fischertechnik Lab A

## 1 Scope

Extract simulation parameters from `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases) to support Phase 4 stochastic model parameterisation.

## 2 Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | ✅ YES | Service times computable from start→complete timestamps for all 192 activity instances. 8 failed attempts excluded from duration estimation but used for failure-rate estimation. |
| **inter-arrival-times-agent** | ✅ YES | Two-phase arrival process: initial burst (first 8 cases, ~1.6 s mean IAT) followed by steady-state (6 bursts, mean gap IAT ~453 s). Requires separate modelling of burst phase and inter-burst intervals. |
| **quantities-quality-agent** | ✅ YES | `parameter_quantity` (4, 6, 8, 10) and `parameter_burn_workpiece_size` exist in the `parameters` column. These are deterministic per variant, not stochastic — extract for validation and variant-specific routing, not for distribution fitting. |
| **distribution-fitting-agent** | ✅ YES | Required for service-time distributions (per activity) and inter-arrival distributions (burst IAT + gap IAT). Small sample sizes per activity require careful goodness-of-fit assessment. |

## 3 Service Time Extraction

### 3.1 Duration Computation

- **Formula:** `duration = operation_end_time − time:timestamp(start_row)`
- **Do NOT use** `complete_service_time` (includes queueing delay).
- Each `event_id` has 3 lifecycle rows (scheduled → start → complete); use the `start` and `complete` rows only.

### 3.2 Grouping Strategy

**Pool by activity name** (not by activity × resource). Identical hardware performing the same activity shares one distribution.

| Activity | Resources (pooled) | Sample Size (est.) | Notes |
|---|---|---|---|
| `/hbw/unload` | hbw_2 | ~18 | All variants start here |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | ~70+ | Single transport-time distribution for all VGR moves |
| `/hbw/store_empty_bucket` | hbw_2 | ~14 | Not in WF_102, WF_1106 |
| `/ov/burn` | ov_1, ov_2 | ~16 | Pool both ovens; `burn_workpiece_size` is categorical here |
| `/ov/temper` | ov_1 | ~6 | Line 1 only |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | ~16 | Pool both water treatment stations |
| `/mm/mill` | mm_1, mm_2 | ~6 | Pool both mills |
| `/mm/deburr` | mm_1, mm_2 | ~14 | Pool both deburr stations |
| `/mm/drill` | mm_1, mm_2 | ~5 | Pool; `burn_workpiece_size` is numeric here |
| `/sm/sort` | sm_1, sm_2 | ~8 | Pool both sorting machines |
| `/sm/transport` | sm_1, sm_2 | ~8 | Pool both transport steps |
| `/pm/punch_recesses` | pm_1 | ~2 | Very sparse |
| `/pm/punch_ribbing` | pm_1 | ~3 | Very sparse |
| `/pm/punch_gill` | pm_1 | ~2 | Very sparse |
| `/dm/lower` | dm_2 | ~2 | Very sparse |
| `/dm/cylindrical_drill` | dm_2 | ~2 | Very sparse |
| `/mm/transport_from_to` | mm_2 | ~1 | WF_1106 only |
| `/hw/human_review` | hw_1 | ~14 | Single human workstation |
| `/hbw/get_empty_bucket` | hbw_1 | ~16 | End-of-process |
| `/hbw/store` | hbw_1 | ~3 | Terminal step; very sparse in data |

### 3.3 Cases Excluded from Duration Estimation

- **Incomplete cases** (truncated by observation window): `WF_104_21`, `WF_108_18`, `WF_109_16`, `WF_1107_17` — excluded entirely per `initial_state` specification.
- **Failed attempts** (8 events): response codes 418 (×7) and 401 (×1) — excluded from duration estimation. These represent retryable precondition/auth failures; the retry appears as a new `event_id` and is counted as the successful attempt.

### 3.4 Sparse Data Handling

Activities with ≤3 observations (`/pm/punch_recesses`, `/pm/punch_ribbing`, `/pm/punch_gill`, `/dm/lower`, `/dm/cylindrical_drill`, `/mm/transport_from_to`, `/hbw/store`) have insufficient data for reliable distribution fitting. Strategy:
- Report raw durations and descriptive statistics.
- Flag for manual review at the modelling stage.
- Consider pooling with functionally similar activities only if domain knowledge supports it (e.g., all `/pm/*` punching activities share similar mechanics).

## 4 Arrival Process Extraction

### 4.1 Two-Phase Model

| Phase | Description | Extraction Target |
|---|---|---|
| **Burst phase** | First 8 cases arrive near-simultaneously (mean IAT ~1.6 s) | Extract within-burst IATs; model as near-zero or fixed small delay |
| **Steady-state** | 6 bursts of mean size 2.83, separated by mean gap IAT ~453 s | Extract inter-burst intervals and within-burst intervals separately |

### 4.2 Method

1. Identify burst boundaries from the `scheduled` timestamps of `/hbw/unload` events.
2. Separate within-burst IATs (short gaps, ~1.6 s) from inter-burst IATs (long gaps, ~453 s).
3. Fit distributions to each phase independently.

## 5 Quantities and Quality Parameters

### 5.1 `parameter_quantity`

- Values observed: 4, 6, 8, 10
- **Deterministic per variant** — extract as a lookup table (variant → quantity), not as a stochastic distribution.
- Used for batch-size modelling if relevant.

### 5.2 `parameter_burn_workpiece_size`

- **Context-dependent semantics:**
  - At `/ov/burn`: categorical (`regular`, `large`, `middle`, `maxi`) — deterministic per variant
  - At drill activities (`/mm/drill`, `/dm/cylindrical_drill`): numeric (`30`, `40`, `50`, `60`) — may affect processing time
- Extract separately by activity context. Do not pool categorical and numeric interpretations.

## 6 Failure Rate Extraction

- **8 failures** across 192 attempts (4.2% failure rate).
- Treat 418 and 401 as a single unified retry mechanism.
- Extract per-activity failure rates where failures occurred.
- Model as: on failure, the activity retries (new `event_id`) until success. No scrap or abandonment.

## 7 Distribution Fitting Strategy

### 7.1 Service Times

- Fit candidate distributions (exponential, lognormal, gamma, Weibull) per activity.
- Use AIC/BIC and Kolmogorov-Smirnov for selection.
- For activities with ≤3 observations, report raw data only and flag for manual review.
- Pool by activity name (not resource) as specified in §3.2.

### 7.2 Inter-Arrival Times

- Fit separate distributions for within-burst and inter-burst intervals.
- Within-burst: likely near-deterministic or exponential with very small mean.
- Inter-burst: fit exponential, lognormal, or gamma to the ~453 s mean gap.

### 7.3 Transport Times

- Single distribution for all `/vgr/pick_up_and_transport` events (pool vgr_1 and vgr_2).
- Flag for revisit at modelling stage if route-specific differences are suspected.

## 8 Execution Order

1. **durations-processing-times-agent** — Extract all service durations, grouped by activity name, excluding failed attempts and incomplete cases.
2. **inter-arrival-times-agent** — Extract arrival timestamps, identify burst boundaries, compute within-burst and inter-burst IATs.
3. **quantities-quality-agent** — Parse `parameters` column; extract `quantity` and `burn_workpiece_size` per variant and per activity context.
4. **distribution-fitting-agent** — Fit distributions to service times (per activity) and inter-arrival times (two-phase). Report goodness-of-fit metrics and flag sparse activities.

## 9 Risks and Caveats

| Risk | Mitigation |
|---|---|
| Very small samples for many activities (≤3 observations) | Report raw data; flag for manual review; consider pooling functionally similar activities at modelling stage |
| Right-censored cases may bias duration estimates for late-process activities | Exclude incomplete cases entirely; acknowledge truncation bias in report |
| Transport times pooled across vgr_1/vgr_2 may mask route-specific differences | Flag for revisit at modelling stage |
| `burn_workpiece_size` has dual semantics (categorical vs numeric) | Extract separately by activity context; do not pool |
| Failure rates estimated from only 8 events | Report with wide confidence intervals; treat as indicative |
