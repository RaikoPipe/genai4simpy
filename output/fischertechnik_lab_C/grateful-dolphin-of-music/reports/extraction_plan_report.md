# Extraction Plan Report

## 1. Overview

This plan defines parameter extraction for the Fischertechnik Lab C digital twin. The event log contains 379 activity instances across 37 workpieces (9 variants) observed over ~91 minutes. Only 13 cases completed fully; 20 are incomplete (success state, missing data); 4 are real scrap (failure state).

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | Start/complete timestamps exist for all 379 instances. Extract service times per activity. |
| `inter-arrival-times-agent` | **YES** | Bursty arrival pattern into `/hbw/unload`. Extract global inter-arrival times, then split by variant proportions. |
| `quantities-quality-agent` | **NO** | No quantity or quality columns in the cleaned dataset. Quality is captured via lifecycle:state (success/failure) and modeled as early exits. |
| `distribution-fitting-agent` | **YES** | Fit distributions to extracted service times and inter-arrival times. |

## 3. Service Time Extraction

### 3.1 Grouping Strategy

**Group by activity name only** (not activity × resource). Rationale:

- Resources within each class are functionally identical (mm_1 ≈ mm_2, wt_1 ≈ wt_2, etc.).
- The topology shows no resource-specific behavior differences.
- Activities like `/vgr/pick_up_and_transport`, `/mm/deburr`, `/sm/sort`, `/sm/transport`, and `/wt/pick_up_and_transport` span multiple resources of the same class; pooling increases sample size for small-N activities.

### 3.2 Duration Computation

Per column mapping report:
- **Service start** = `time:timestamp` on the `start` lifecycle row.
- **Service end** = `time:timestamp` on the `complete` lifecycle row.
- **Duration** = end − start (computed from lifecycle transitions).

Alternative: `operation_end_time` − `time:timestamp(start)` from the start row only (per context instructions). This captures the system's planned duration proxy.

**Decision**: Use `time:timestamp(complete)` − `time:timestamp(start)` as the primary duration measure (actual observed processing time). This aligns with building a digital twin of actual behavior.

### 3.3 Special Cases

| Activity | Treatment | Source |
|---|---|---|
| `/ov/burn` | Use actual observed mean (~31s), not planned (222s) | Context file — digital twin of actual behavior |
| `/hbw/unload` 0.03s outlier | Exclude as data error | Context file |
| Failure-state instances (5) | Exclude from duration estimation | Topology report — real scrap, not representative of normal processing |

### 3.4 Activities Requiring Extraction

All 21 distinct activities:

| Activity | Resource Class | Est. Instances | Notes |
|---|---|---|---|
| `/hbw/unload` | hbw | ~37 | Exclude 0.03s outlier |
| `/hbw/store_empty_bucket` | hbw | ~37 | Priority queue (higher priority) |
| `/hbw/get_empty_bucket` | hbw | ~24 | Shop-floor-1 only |
| `/hbw/store` | hbw | ~13 | Terminal activity |
| `/vgr/pick_up_and_transport` | vgr | ~120+ | Most frequent; pooled across vgr_1/vgr_2 |
| `/ov/burn` | ov | ~37 | Use observed ~31s mean |
| `/ov/temper` | ov | ~14 | Shop-floor-1 only |
| `/wt/pick_up_and_transport` | wt | ~37 | Pooled across wt_1/wt_2 |
| `/mm/mill` | mm | ~14 | Pooled across mm_1/mm_2 |
| `/mm/deburr` | mm | ~28 | Pooled across mm_1/mm_2 |
| `/mm/drill` | mm | ~8 | Shop-floor-2 only |
| `/mm/transport_from_to` | mm | ~8 | Pooled across mm_1/mm_2 |
| `/sm/sort` | sm | ~14 | Pooled across sm_1/sm_2 |
| `/sm/transport` | sm | ~14 | Pooled across sm_1/sm_2 |
| `/pm/punch_recesses` | pm | ~2 | Very low N (WF_103 only) |
| `/pm/punch_gill` | pm | ~4 | Low N (WF_104, WF_1107) |
| `/pm/punch_ribbing` | pm | ~2 | Very low N (WF_109 only) |
| `/dm/lower` | dm | ~5 | Shop-floor-2 only |
| `/dm/drill` | dm | ~5 | Shop-floor-2 only |
| `/dm/cylindrical_drill` | dm | ~0-1 | May not appear in data |
| `/hw/human_review` | hw | ~30 | Shared resource |

**Low-N warning**: Several activities (pm punch variants, dm activities) have ≤5 observations. Distribution fitting will be unreliable; consider using empirical means or pooling with domain knowledge.

## 4. Inter-Arrival Time Extraction

### 4.1 Arrival Process

- **Single global arrival process**: All orders enter through `/hbw/unload` (hbw_2).
- **Variant split**: After arrival, cases follow one of 9 process models with probabilities from the variant mix (WF_1106: 16.2%, WF_102/WF_103: 13.5% each, etc.).
- **Bursty pattern**: Releases come in bursts of ~3 cases (~2s apart) with gaps of ~419s between bursts.

### 4.2 Extraction Method

1. Extract `time:timestamp` of `start` events for `/hbw/unload` (first activity of every case).
2. Sort chronologically to get the global arrival sequence.
3. Compute inter-arrival times between consecutive arrivals.
4. Fit a distribution to the IATs (likely a compound process: burst size + burst gap).

### 4.3 Variant Proportions

Use observed case counts as variant probabilities (already in spec):
- WF_1106: 0.162, WF_102: 0.135, WF_103: 0.135, WF_101: 0.108, WF_105: 0.108, WF_1107: 0.108, WF_104: 0.081, WF_108: 0.081, WF_109: 0.081

## 5. Cases to Exclude from Estimation

| Category | Count | Action |
|---|---|---|
| Complete cases (end at `/hbw/store`) | 13 | **Include** — full duration data |
| Incomplete interior (success state) | 20 | **Exclude** — missing data, observation window didn't capture full process |
| Incomplete interior (failure state) | 4 | **Exclude from durations** — real scrap; model as early exits per variant |
| `/hbw/unload` 0.03s outlier | 1 | **Exclude** — data error |

**Effective sample**: ~13 complete cases + partial data from incomplete cases where individual activity instances have both start and complete timestamps. Even incomplete cases contribute valid durations for activities that were fully observed within the window.

## 6. Distribution Fitting

### 6.1 Scope

Fit distributions to:
1. **Service times** per activity (21 activities, pooled by activity name)
2. **Inter-arrival times** (global arrival process)

### 6.2 Approach

- For activities with ≥10 observations: fit parametric distributions (exponential, lognormal, gamma, Weibull) and select via AIC/BIC.
- For activities with 5–9 observations: fit but flag as low-confidence; prefer empirical mean with high variance.
- For activities with <5 observations: use empirical mean only; no reliable distribution fit.
- For IATs: model as a two-phase process (burst internal spacing ~2s, burst gap ~419s) or fit a single heavy-tailed distribution.

### 6.3 Special Handling

- `/ov/burn`: Fix mean to ~31s (observed), fit shape to remaining observations.
- `/hbw/unload`: Remove 0.03s outlier before fitting.
- Low-N activities: Report empirical statistics (mean, std, min, max) alongside any fitted distribution.

## 7. Decisions Log

| Decision | Answer | Source |
|---|---|---|
| `/ov/burn` duration source | Use observed mean (~31s), not planned (222s) | Context file |
| Inter-arrival model | Single global process, split by variant proportions | Context file |
| WF_104 rework | Model as probabilistic branch after human_review | Context file |
| `/hbw/unload` 0.03s | Exclude as data error | Context file |
| Grouping strategy | Per activity (not activity × resource) | Tool evidence — identical resource classes |
| Failure cases | Exclude from duration estimation; model as early exits | Topology report |
| Quantities/quality extraction | Skip — no relevant columns | Column mapping report |
| Incomplete success cases | Exclude as missing data | Topology report + context file |
