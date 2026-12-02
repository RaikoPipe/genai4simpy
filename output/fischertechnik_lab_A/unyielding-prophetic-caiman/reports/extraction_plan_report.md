# Extraction Plan Report — Fischertechnik Manufacturing Simulation

## 1. Scope and Data Overview

| Property | Value |
|---|---|
| Activity instances | 192 (576 lifecycle rows) |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Observation window | ~53 min (3183 s) |
| Success rate | 95.8% (184/192) |
| Right-censored cases (excluded) | 3 (WF_104_21, WF_108_18, WF_109_16) |

## 2. Parameter Extractions Required

### 2.1 Service Times (Processing Times) — **REQUIRED**

**Rationale**: Start and end timestamps are available for all 192 activity instances. Service time = `operation_end_time − time:timestamp(start)`.

**Grouping strategy**:
- **Per activity** for all processing activities (e.g., `/ov/burn`, `/mm/mill`, `/mm/drill`, `/pm/punch_recesses`, `/dm/lower`, `/dm/cylindrical_drill`, `/hw/human_review`, `/ov/temper`, `/sm/sort`).
- **Per activity × resource pair** only where the topology shows resource-specific behavior:
  - `/mm/mill`: performed on both `mm_1` (WF_101, WF_103, WF_109) and `mm_2` (WF_104) — pool only within same machine.
  - `/mm/drill`: performed on both `mm_2` (WF_102, WF_108) and `mm_1` (WF_1107) — pool only within same machine.
  - `/mm/deburr`: performed on both `mm_1` (WF_101, WF_103, WF_105, WF_104, WF_109, WF_1107) and `mm_2` (WF_108) — pool only within same machine.
  - `/ov/burn`: performed on both `ov_1` (WF_101, WF_103, WF_105, WF_109, WF_1107) and `ov_2` (WF_104, WF_108, WF_1106) — pool only within same oven.
  - `/sm/sort`: performed on both `sm_1` (WF_101, WF_105) and `sm_2` (WF_104, WF_108) — pool only within same machine.
  - `/sm/transport`: performed on both `sm_1` (WF_103, WF_109, WF_1107) and `sm_2` (WF_102, WF_1106) — pool only within same machine.
- **NEVER pool across different activities** (e.g., `/mm/mill` and `/mm/drill` are distinct).
- **Transport activities** (`/vgr/pick_up_and_transport`): pool by VGR resource class (vgr_1 and vgr_2 are identical hardware). Flag for revisit at modeling stage whether to use a single transport-time distribution or separate distributions per VGR.
- **HBW activities**: extract per activity (`/hbw/unload`, `/hbw/store`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`).

**Sparse data handling**: For activities with very few observations (≤3 instances), pool only with the same activity on the same resource. Do not merge across activities. Report sample sizes and flag low-count activities for modeling-stage decisions.

**Exclusions**:
- Exclude 3 right-censored cases entirely: WF_104_21, WF_108_18, WF_109_16.
- Include completed activities from 12 incomplete interior cases (their processing steps are valid; only the missing return sequence is truncated).
- Exclude failed attempts from service time estimation (8 failures); model failures separately as per-activity failure rates.

### 2.2 Arrival Process — **REQUIRED**

**Rationale**: The system uses open, bursty releases. The first 8 cases form the initial burst at t0.

**Extraction targets**:
- **Burst sizes**: Observed burst sizes are [8, 1, 2, 2, 3, 1]. Extract the empirical distribution of burst sizes.
- **Inter-burst gaps**: Time between bursts (mean ~453 s). Extract gap durations and fit a distribution.
- **Within-burst spacing**: Time between consecutive releases within a burst (mean ~1.6 s). Extract intra-burst IATs.

**Note**: The first burst of 8 cases at t0 is part of the observed burst size distribution, not a separate arrival stream.

### 2.3 Quantities — **REQUIRED**

**Rationale**: The `quantity` column is parsed from parameters and available in the cleaned log.

**Extraction targets**:
- Extract quantity values per activity and per variant.
- Determine if quantity is constant (likely 1 for most activities) or varies.
- Report any variation in quantity across activities or variants.

### 2.4 Failure Rates — **REQUIRED**

**Rationale**: 8 failure events observed (4.2% of activity instances). Per context semantics, 418 and 401 are a unified retry mechanism.

**Extraction targets**:
- **Per-activity failure rate**: Compute failure rate for each activity type (failures / total attempts).
- Activities with failures: `/vgr/pick_up_and_transport` (5× 418), `/hbw/store_empty_bucket` (2× 418), `/hbw/unload` (1× 401).
- Model as per-activity Bernoulli failure probability with immediate retry.

### 2.5 Distribution Fitting — **REQUIRED**

**Rationale**: All extracted parameters (service times, inter-arrival times, burst sizes) need distribution fitting for simulation input.

**Extraction targets**:
- Fit candidate distributions to service times per activity group.
- Fit candidate distributions to inter-burst gaps.
- Fit candidate distributions to within-burst IATs.
- Report goodness-of-fit statistics (KS test, AIC/BIC) for each fit.
- Flag activities with very small samples (≤5 observations) where distribution fitting is unreliable.

## 3. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | **YES** | Extract service times per activity. Group by activity, with resource-specific sub-grouping where the same activity runs on different machines (mm, ov, sm). Pool VGR transport times across vgr_1/vgr_2 (identical hardware). Exclude right-censored cases and failed attempts. |
| **inter-arrival-times-agent** | **YES** | Model bursty arrival process: extract burst sizes [8,1,2,2,3,1], inter-burst gaps (~453 s mean), and within-burst spacing (~1.6 s mean). First burst of 8 is part of the distribution. |
| **quantities-quality-agent** | **YES** | Extract `quantity` column values per activity/variant. No explicit quality columns exist beyond `lifecycle:state` (success/failure), which is handled by failure rate extraction. |
| **distribution-fitting-agent** | **YES** | Fit distributions to all extracted parameters: service times (per activity group), inter-burst gaps, within-burst IATs, burst sizes. Report goodness-of-fit and flag low-sample activities. |

## 4. Cases and Data Handling

### 4.1 Cases to Exclude Entirely
- **WF_104_21** (right-censored at `/ov/burn`)
- **WF_108_18** (right-censored at `/hbw/unload`)
- **WF_109_16** (right-censored at `/hbw/unload`)

### 4.2 Cases with Partial Data (Include Completed Activities)
12 incomplete interior cases have valid processing times for their completed activities. Only the missing return sequence (`/hbw/get_empty_bucket`, `/vgr/pick_up_and_transport`, `/hbw/store`) is excluded:
- WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17

### 4.3 Failure Events
- 8 failed attempts are excluded from service time estimation.
- Failures are modeled as per-activity retry rates (418 + 401 unified).
- Retries appear as new `event_id` values and are included as successful attempts.

## 5. Context-Dependent Parameters

### 5.1 `burn_workpiece_size`
- **At `/ov/burn`**: Categorical and deterministic per variant (e.g., specific size for each WF_XXX). Extract as a lookup table: variant → burn_workpiece_size.
- **At drill steps** (`/mm/drill`, `/dm/cylindrical_drill`): Numeric parameter. Extract as a continuous variable and fit a distribution if there is variation.

### 5.2 `sorting_machine_ejection_position`
- Uniform over {1, 2, 3} (6 occurrences each). No distribution fitting needed; use discrete uniform.

### 5.3 `temper_intensity`
- Extract per variant/activity. If deterministic per variant, model as a lookup. If variable, fit a distribution.

## 6. Activities Requiring Special Attention

| Activity | Concern | Action |
|---|---|---|
| `/vgr/pick_up_and_transport` | Most frequent activity; performed by both vgr_1 and vgr_2 | Pool across VGRs (identical hardware). Flag for modeling-stage revisit. |
| `/mm/mill`, `/mm/drill`, `/mm/deburr` | Performed on both mm_1 and mm_2 | Extract per activity × resource. Do not pool across machines. |
| `/ov/burn` | Performed on both ov_1 and ov_2 | Extract per activity × resource. Do not pool across ovens. |
| `/sm/sort`, `/sm/transport` | Performed on both sm_1 and sm_2 | Extract per activity × resource. Do not pool across machines. |
| `/ov/temper` | Only on ov_1; few observations | Extract per activity. Flag low sample size. |
| `/pm/punch_*` | Only on pm_1; few observations per sub-type | Extract per activity. Flag low sample size. |
| `/dm/lower`, `/dm/cylindrical_drill` | Only on dm_2; very few observations | Extract per activity. Flag low sample size. |
| `/hw/human_review` | Only on hw_1; moderate observations | Extract per activity. |
| `/hbw/*` activities | HBW uses priority queueing | Extract per activity. Queue discipline handled in control policies, not in durations. |

## 7. Summary of Extraction Outputs

1. **Service time distributions** per activity group (with resource-specific sub-groups where needed)
2. **Arrival process parameters**: burst size distribution, inter-burst gap distribution, within-burst IAT distribution
3. **Quantity values** per activity/variant
4. **Per-activity failure rates** (unified 418/401 retry mechanism)
5. **Context-dependent parameter tables**: burn_workpiece_size (variant → size at /ov/burn), temper_intensity, sorting_machine_ejection_position (uniform {1,2,3})
6. **Distribution fit reports** with goodness-of-fit statistics and low-sample warnings
