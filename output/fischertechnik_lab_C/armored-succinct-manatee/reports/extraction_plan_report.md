# Extraction Plan Report — Fischertechnik Lab C

## 1. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | Service times computable from `operation_end_time` − `time:timestamp` on `start` rows. 374 successful instances across 21 activity types. |
| `inter-arrival-times-agent` | **YES** | Bursty arrival pattern confirmed: 12 bursts, mean burst size 3.08, burst IAT 1.97 s, gap IAT 418.8 s. Requires extraction of burst-level and gap-level IATs. |
| `quantities-quality-agent` | **NO** | No quantity or quality columns in the cleaned dataset. Failure outcomes (`response_status_code`) are already captured in the topology report and do not require separate extraction. |
| `distribution-fitting-agent` | **YES** | Required to fit distributions to extracted service times (per activity) and inter-arrival times (burst IAT, gap IAT, burst size). |

## 2. Service Time Extraction

### Grouping Strategy
- **Group by**: Activity type (`concept:name`).
- **Not by activity × resource**: The topology shows resources are deterministically assigned per variant (e.g., `/mm/mill` always on `mm_1` for WF_101, on `mm_2` for WF_104). Service time differences between shop floors for the same operation are not expected to be material. Pooling by activity type maximizes sample size for distribution fitting.
- **21 activity types** to estimate.

### Cases to Exclude
- **Failed instances** (5 of 379, 1.3%): Exclude from service time estimation. These have `lifecycle:state` = `failure` and `response_status_code` in {401, 418}. Their service times may be truncated or anomalous.
- **Retries**: Retried activity instances (new `identifier:id` for the same case) are **included** — they represent valid service attempts with complete start/end timestamps.
- **Early exit cases**: **Included** for the steps they completed. Early exits are real process terminations, not censoring. Completed steps have valid service times.

### Computation
- Service time = `operation_end_time` − `time:timestamp` on the `start` row for each activity instance.
- Parse `operation_end_time` and `time:timestamp` as datetime; compute difference in seconds.

### Sample Size Concerns
- Some activities have very few observations (e.g., `/dm/lower`, `/pm/punch_recesses`, `/pm/punch_ribbing` may have ≤3 observations each). The distribution-fitting agent should flag low-sample activities and consider pooling with similar activities or using a default distribution.

## 3. Inter-Arrival Time Extraction

### What to Extract
Three parameters for the bursty arrival model:

1. **Burst size**: Number of cases per burst (12 bursts observed; mean 3.08, range 1–9). Extract as a discrete distribution.
2. **Burst IAT**: Time between consecutive case releases *within* a burst (mean 1.97 s). Extract as a continuous distribution.
3. **Gap IAT**: Time between the last case of one burst and the first case of the next burst (mean 418.8 s). Extract as a continuous distribution.

### Computation
- **Case release time**: `time:timestamp` on the `scheduled` row of the first activity (`/hbw/unload`) for each case.
- **Burst detection**: Use the topology report's two-regime classification. A gap > threshold (e.g., >60 s, well between burst IAT of ~2 s and gap IAT of ~419 s) separates bursts.
- **All 37 cases** are used for arrival extraction, including early-exit cases (they were all released into the system).

### Alternative: Single IAT Distribution
- If the two-regime model is too complex, fit a single heavy-tailed distribution (e.g., lognormal, gamma) to all 36 inter-release times. The distribution-fitting agent should compare both approaches.

## 4. Distribution Fitting

### Inputs
- **Service times**: 374 successful instances, grouped by 21 activity types.
- **Burst sizes**: 12 observations (discrete).
- **Burst IATs**: ~24 observations across 12 bursts (continuous).
- **Gap IATs**: 11 observations between 12 bursts (continuous).

### Candidate Distributions
- **Service times**: Exponential, lognormal, gamma, Weibull. Select via AIC/BIC and goodness-of-fit (KS test).
- **Burst IAT**: Exponential or lognormal (short durations, likely right-skewed).
- **Gap IAT**: Exponential or lognormal (long durations, likely right-skewed).
- **Burst size**: Poisson or geometric (small integers, mean ~3).

### Low-Sample Handling
- Activities with <5 observations: flag for manual review. Consider using a global default (e.g., exponential with mean equal to the planned operation time from `planned_operation_time` column) or pooling with functionally similar activities.

## 5. What to Skip and Why

| Item | Skip? | Reason |
|---|---|---|
| Queue waiting times | **SKIP** | Queue discipline is already specified in the topology (priority for `hbw`, FIFO for `vgr` and others). Waiting emerges from resource contention in simulation; no separate waiting time distribution is needed. |
| Failure rates | **SKIP** | Already captured in topology (1.3% failure rate, retry behavior). Not a parameter requiring distribution fitting. |
| Early exit probabilities | **SKIP** | Already specified per variant in the spec (`early_exit_probability` and `early_exit_after`). |
| Variant mix | **SKIP** | Already specified in the spec (9 variants with probabilities). |
| `planned_operation_time` | **SKIP as primary** | Use only as a sanity check or fallback for low-sample activities. Observed service times are preferred. |
| `complete_service_time` | **SKIP** | This includes queueing time; we need pure service times only. |

## 6. Execution Order

1. **durations-processing-times-agent**: Extract service times per activity type from successful instances.
2. **inter-arrival-times-agent**: Extract burst sizes, burst IATs, and gap IATs from case release times.
3. **distribution-fitting-agent**: Fit distributions to all extracted samples; flag low-sample activities.

## 7. Data Quality Notes

- `planned_operation_time` and `complete_service_time` are stored as strings with inconsistent formats; parse carefully if used as reference.
- `response_status_code` is stored as float (200.0, 401.0, 418.0); cast to int for filtering.
- No missing values in key columns after cleaning.
- Time span is short (~91 min); 37 cases is a modest sample. Distribution fits should be interpreted with caution, especially for rare activities.
