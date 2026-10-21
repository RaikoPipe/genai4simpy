# Extraction Plan Report

## 1. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | Start/end timestamps exist for all 184 successful activity instances. Service time = `operation_end_time` − `time:timestamp` on 'start' row. |
| `inter-arrival-times-agent` | **YES** | 18 case releases observed. Bursty arrival pattern (gap IAT ~377s, burst size ~2.6) requires extraction of burst parameters. |
| `quantities-quality-agent` | **NO** | No quantity or quality columns in the retained schema. Each case processes a single workpiece; success/failure is already captured in routing (early exits, retries). |
| `distribution-fitting-agent` | **YES** | Required to fit distributions to extracted service times and inter-arrival times. Small sample sizes (some activities ≤5 observations) will require careful model selection. |

---

## 2. durations-processing-times-agent

### 2.1 What to Extract

For each **successful** activity instance (`lifecycle:state = 'success'` on the 'complete' row):

- **Service time** = `operation_end_time` − `time:timestamp` on the 'start' row
- Group by **activity** (primary), then by **activity × resource** where resource-specific behaviour is expected

### 2.2 Grouping Strategy

**Per-activity grouping** (default for all activities):

Most activities are served by a single resource, so grouping by activity alone is sufficient:

| Activity | Resource(s) | Observations (est.) |
|---|---|---|
| `/hbw/unload` | hbw_2 | ~15 |
| `/hbw/store_empty_bucket` | hbw_2 | ~12 |
| `/hbw/get_empty_bucket` | hbw_1 | ~10 |
| `/hbw/store` | hbw_1 | 3 |
| `/ov/burn` | ov_1, ov_2 | ~18 |
| `/ov/temper` | ov_1 | ~5 |
| `/mm/mill` | mm_1, mm_2 | ~7 |
| `/mm/deburr` | mm_1, mm_2 | ~8 |
| `/mm/drill` | mm_1, mm_2 | ~4 |
| `/mm/transport_from_to` | mm_2 | 1 |
| `/sm/sort` | sm_1, sm_2 | ~5 |
| `/sm/transport` | sm_1, sm_2 | ~6 |
| `/pm/punch_recesses` | pm_1 | 2 |
| `/pm/punch_gill` | pm_1 | 2 |
| `/pm/punch_ribbing` | pm_1 | 2 |
| `/dm/lower` | dm_2 | 2 |
| `/dm/cylindrical_drill` | dm_2 | 1 |
| `/hw/human_review` | hw_1 | ~12 |

**Per-activity × resource grouping** (where resource-specific behaviour is expected):

| Activity | Resources | Reason |
|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | Different shop floors; vgr_1 handles post-processing transport (longer distances), vgr_2 handles initial transport. Service times likely differ. |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | Different shop floors; may have different transport distances. |

For `/ov/burn`, `/mm/mill`, `/mm/deburr`, `/sm/sort`, `/sm/transport`, `/mm/drill`: these span both `_1` and `_2` resources but the operation is the same physical process. Group by **activity** (pool across resources) unless the distribution-fitting-agent finds significant heterogeneity.

### 2.3 Cases to Exclude

- **Failed instances** (8 of 192, `lifecycle:state = 'failure'`): exclude from service time extraction. These represent precondition failures (418) or authorization failures (401), not actual processing. Retries appear as separate successful instances.
- **Right-censored cases** (WF_104_21, WF_108_18, WF_109_16): include their completed activity instances in service time extraction (those service times are complete), but exclude from routing estimation.
- **`planned_operation_time`**: retain as a reference column for comparison with observed service times, but do not use as the simulation parameter.

### 2.4 Low-Confidence Activities

Activities with ≤3 observations require caution:
- `/hbw/store` (3 obs — only from complete cases)
- `/mm/transport_from_to` (1 obs)
- `/dm/cylindrical_drill` (1 obs)
- `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing` (2 obs each)
- `/dm/lower` (2 obs)
- `/mm/drill` (4 obs)

For these, the distribution-fitting-agent should consider using the `planned_operation_time` as a prior or fallback, and flag parameters as low-confidence.

---

## 3. inter-arrival-times-agent

### 3.1 What to Extract

- **Case release timestamps**: `time:timestamp` on the 'scheduled' row of each case's first activity (`/hbw/unload` for most variants, `/vgr/pick_up_and_transport` for WF_104)
- **Burst parameters**: burst sizes and inter-burst gaps
- **Variant mix**: proportion of each `process_model_id` among releases

### 3.2 Extraction Details

**Raw IATs**: Compute inter-arrival times between consecutive case releases (sorted by first-activity scheduled timestamp).

**Burst decomposition** (per Phase 2 findings):
- Identify bursts using a gap threshold (e.g., IAT > 60s separates bursts)
- Extract: burst sizes (mean ~2.6, range 1–8), gap IATs (mean ~377s), within-burst IATs (mean ~1.6s)
- Do NOT use the mixed mean IAT of 134s

**Variant mix**: Count releases per `process_model_id`. With 18 releases across 9 variants, expected ~2 per variant. Note that observed mix may not reflect steady-state proportions due to small sample.

### 3.3 Cases to Exclude

- **Right-censored cases** (WF_104_21, WF_108_18, WF_109_16): include in arrival extraction (their release timestamps are valid).
- No exclusions needed for arrival extraction.

---

## 4. distribution-fitting-agent

### 4.1 What to Fit

| Parameter | Data Source | N (est.) | Notes |
|---|---|---|---|
| Service times per activity | durations agent output | 1–18 per activity | Small samples; use AIC/BIC for model selection. Consider exponential, lognormal, gamma, uniform. |
| Service times per activity×resource (vgr, wt) | durations agent output | varies | Fit separately for vgr_1 vs vgr_2, wt_1 vs wt_2. |
| Gap IATs (between bursts) | inter-arrival agent output | ~6 gaps | Fit exponential or gamma. |
| Burst sizes | inter-arrival agent output | 7 bursts | Fit discrete distribution (Poisson, geometric). |
| Within-burst IATs | inter-arrival agent output | ~12 within-burst gaps | Fit exponential or uniform. |

### 4.2 Fitting Strategy

1. **Service times**: For each activity group, fit candidate distributions (exponential, lognormal, gamma, uniform, constant). Select by AIC. With very small samples (N ≤ 3), fall back to `planned_operation_time` as a constant or narrow uniform. Flag low-confidence fits.

2. **Arrival process**: Fit gap IATs and burst sizes separately (two-regime model). Do not fit a single Poisson process to the mixed IATs.

3. **Heterogeneity check**: For activities pooled across resources (e.g., `/ov/burn` on ov_1 and ov_2), perform a simple comparison (e.g., ratio of means, visual inspection) to check if pooling is justified. If significant difference found, recommend separate fits.

### 4.3 Reference Values

Use `planned_operation_time` as a sanity check: observed service times should be in the same order of magnitude. Large deviations may indicate data quality issues or that the planned time includes setup/teardown not captured in the event log.

---

## 5. Summary of Extraction Pipeline

```
eventlog.parquet
    │
    ├─→ durations-processing-times-agent
    │       ├─ Filter: lifecycle:state = 'success' only
    │       ├─ Compute: service_time = operation_end_time − start_timestamp
    │       ├─ Group: per activity (default), per activity×resource (vgr, wt)
    │       └─ Output: service time samples per group
    │
    ├─→ inter-arrival-times-agent
    │       ├─ Extract: first-activity scheduled timestamp per case
    │       ├─ Decompose: bursts vs gaps
    │       ├─ Extract: burst sizes, gap IATs, within-burst IATs
    │       └─ Output: arrival parameters (burst model)
    │
    └─→ distribution-fitting-agent
            ├─ Input: service time samples + arrival parameters
            ├─ Fit: candidate distributions per parameter
            ├─ Select: by AIC/BIC, with small-sample safeguards
            └─ Output: fitted distribution parameters for simulation
```

**quantities-quality-agent**: Not deployed — no relevant data columns.

---

## 6. Risk Register

| Risk | Impact | Mitigation |
|---|---|---|
| Very small samples for some activities (N ≤ 3) | Poor distribution fits | Use `planned_operation_time` as fallback; flag as low-confidence |
| 6/9 variants have no complete cases | Routing confidence low for these variants | Document assumptions; use partial routings with early exit probabilities |
| Bursty arrivals with only 7 bursts | Burst parameter estimates have high variance | Report confidence intervals; consider sensitivity analysis |
| Right-censored cases may bias early-stage service times | Slight bias if censored cases differ systematically | 3 censored cases is small relative to 18 total; monitor for outliers |
