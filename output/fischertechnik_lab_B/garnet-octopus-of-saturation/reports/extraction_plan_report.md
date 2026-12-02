# Extraction Plan Report — Fischertechnik Lab B

## 1. Scope & Objectives

Extract stochastic parameters from the cleaned event log (1383 rows, 461 activity instances, 38 cases, 20 activities, 15 resources, ~5944 s horizon) to populate the SimPy simulation model. This plan covers service times, inter-arrival times, failure probabilities, and planned durations.

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| durations-processing-times-agent | **YES** | Actual service times available via `actual_duration` (start→complete). Planned durations available via `planned_operation_time`. Need per-activity extraction with resource-level splitting where justified. |
| inter-arrival-times-agent | **YES** | All 38 cases (including 3 failure-only cases) are real system inputs. Bursty arrival pattern requires two-regime extraction (burst IAT, gap IAT, burst size). |
| quantities-quality-agent | **NO** | No quantity or quality columns exist in the dataset. Batch sizes are always 1. Quality is binary (success/failure) and handled via failure probability extraction. |
| distribution-fitting-agent | **YES** | Required for all extracted parameters: service times per activity, inter-arrival times (two regimes), burst sizes, and failure probabilities. |

## 3. Service Time Extraction (durations-processing-times-agent)

### 3.1 Primary Grouping: Activity Level

Extract actual service times (`actual_duration`) grouped by **activity type** (`concept:name`). This is the default grouping for all 20 activity types.

**Rationale**: Most activities are performed by a single resource or resource class with consistent durations. Activity-level grouping maximizes sample size and statistical reliability.

### 3.2 Secondary Grouping: Activity × Resource (Conditional Split)

Split to **activity × resource** level only where:
- The activity is performed by multiple resources (e.g., `/vgr/pick_up_and_transport` on `vgr_1` vs `vgr_2`, `/ov/burn` on `ov_1` vs `ov_2`)
- The duration difference between resources is **real and measurable** (statistically significant given sample sizes)

**Activities requiring resource-level review** (performed by multiple resources):
- `/vgr/pick_up_and_transport`: vgr_1 (high volume, ~80 instances) vs vgr_2 (~15 instances)
- `/ov/burn`: ov_1 vs ov_2
- `/wt/pick_up_and_transport`: wt_1 vs wt_2
- `/mm/mill`: mm_1 vs mm_2
- `/mm/deburr`: mm_1 vs mm_2
- `/sm/sort`: sm_1 vs sm_2
- `/sm/transport`: sm_1 vs sm_2

**Decision rule**: If the mean duration ratio between resources exceeds 1.2× or the distributions are visually distinct, keep the split. Otherwise, pool at activity level.

### 3.3 Low-Sample Pooling

For activity × resource combinations with **fewer than 5 observations**, pool within the **resource class** (e.g., all `mm` activities on `mm_2` if individual activity samples are too small). This preserves resource-specific behavior while maintaining statistical reliability.

### 3.4 Planned Durations (Separate Extraction)

Extract `planned_operation_time` values per activity type as a **separate parameter set** for comparison and validation. These represent the system's expected processing times and serve as:
- Sanity checks against extracted actual durations
- Potential deterministic fallback values for low-sample activities
- Input for planned vs. actual performance analysis

**Output**: A table mapping each activity type to its planned duration (in seconds), alongside the extracted actual duration statistics.

### 3.5 Failure Cases

Exclude failed activity instances from service time estimation. The 9 failures (at `/hbw/unload` and `/vgr/pick_up_and_transport`) may have atypical durations due to error conditions. Failure behavior is captured separately via failure probability extraction.

## 4. Inter-Arrival Time Extraction (inter-arrival-times-agent)

### 4.1 Case Selection

Use **all 38 cases**, including the 3 failure-only cases (cases that fail at `/hbw/unload` and exit immediately). These are real system inputs and must be included in the arrival process.

### 4.2 Two-Regime Arrival Process

The topology report identifies a bursty arrival pattern with two distinct regimes:

| Regime | Parameter | Observed Value | Extraction Method |
|--------|-----------|----------------|-------------------|
| **Burst** | Burst IAT | ~2.4 s (mean) | Extract IATs between consecutive arrivals within bursts |
| **Burst** | Burst size | ~2.7 (mean), range 1–9 | Count cases per burst |
| **Gap** | Gap IAT | ~395 s (mean) | Extract IATs between bursts |

**Burst detection**: Use the gap IAT threshold (e.g., IAT > 100 s indicates a gap between bursts) to segment the arrival stream into bursts and gaps.

### 4.3 Extraction Steps

1. Sort all 38 cases by their first event timestamp (`/hbw/unload` scheduled time)
2. Compute inter-arrival times between consecutive case starts
3. Segment into bursts and gaps using a threshold (e.g., IAT > 100 s = gap)
4. Extract:
   - Burst IAT distribution (within-burst inter-arrival times)
   - Gap IAT distribution (between-burst inter-arrival times)
   - Burst size distribution (number of cases per burst)
5. Fit appropriate distributions to each regime

## 5. Failure Probability Extraction

### 5.1 Explicit Failure Parameters

Extract failure probabilities as **explicit parameters** rather than deferring to manual modeling:

| Activity | Failure Count | Total Attempts | Failure Probability |
|----------|--------------|----------------|---------------------|
| `/hbw/unload` | 3 | 38 | 3/38 ≈ 7.9% |
| `/vgr/pick_up_and_transport` | 6 | ~95 | 6/95 ≈ 6.3% |
| **Overall** | **9** | **461** | **9/461 ≈ 1.95%** |

### 5.2 Failure Behavior

- Failed cases **exit immediately** with no retry on the same resource
- No rework loops observed in the data
- Model failures as probabilistic termination at the failing activity
- Extract failure probability per activity (not pooled across activities)

### 5.3 Retry Delay

No retry delays observed (failed cases do not re-enter). Set retry delay = 0 or model as immediate exit.

## 6. Distribution Fitting (distribution-fitting-agent)

### 6.1 Parameters to Fit

| Parameter | Data Source | Sample Size | Notes |
|-----------|-------------|-------------|-------|
| Service times per activity | `actual_duration` (success only) | Varies (3–80+ per activity) | Use activity-level grouping; split by resource only where justified |
| Burst IAT | Within-burst inter-arrival times | ~25–30 observations | Short durations (~2.4 s mean) |
| Gap IAT | Between-burst inter-arrival times | ~13 observations | Long durations (~395 s mean) |
| Burst size | Cases per burst | 14 bursts | Discrete distribution |
| Failure probabilities | Success/failure counts per activity | 9 failures total | Binomial proportions |

### 6.2 Distribution Candidates

- **Service times**: Exponential, Lognormal, Gamma, Weibull (test for right-skew common in processing times)
- **Burst IAT**: Exponential, Uniform (short, potentially bounded)
- **Gap IAT**: Exponential, Lognormal (long, potentially heavy-tailed)
- **Burst size**: Poisson, Geometric, Negative Binomial (discrete count)
- **Failure probabilities**: Binomial (proportion estimation with confidence intervals)

### 6.3 Low-Sample Handling

For activities with fewer than 10 observations:
1. Use the planned duration as a prior or constraint
2. Pool within resource class if activity-level samples are insufficient
3. Report wider confidence intervals and flag for manual review

## 7. Cases to Exclude

| Case Type | Count | Action | Reason |
|-----------|-------|--------|--------|
| Failed activity instances | 9 | Exclude from service time estimation | Atypical durations due to error conditions |
| Failed cases (arrival process) | 3 | **Include** in arrival extraction | Real system inputs; arrivals are independent of downstream failures |
| Early-exit cases | 24 | Include for service times up to exit point | Early exits are real process behavior, not window truncation |
| WF_103, WF_109 (no complete cases) | 9 | Include for service times | Partial sequences provide valid duration data for activities they reach |

## 8. Grouping Strategy Summary

| Parameter | Primary Grouping | Secondary Split | Pooling Rule |
|-----------|-----------------|-----------------|--------------|
| Service times | Activity type | Activity × Resource (if difference > 20%) | Within resource class if < 5 samples |
| Inter-arrival times | Two-regime (burst/gap) | N/A | N/A |
| Failure probabilities | Activity type | N/A | N/A (use exact proportions) |
| Planned durations | Activity type | N/A | N/A (deterministic values) |

## 9. Output Artifacts

The extraction phase will produce:

1. **`service_times.csv`**: Per-activity (and per-activity×resource where split) actual duration statistics (mean, std, min, max, sample size, fitted distribution)
2. **`planned_durations.csv`**: Per-activity planned duration values for comparison
3. **`inter_arrival_times.csv`**: Burst IAT, gap IAT, and burst size statistics with fitted distributions
4. **`failure_probabilities.csv`**: Per-activity failure counts, totals, and estimated probabilities
5. **`distribution_fitting_report.md`**: Goodness-of-fit results, selected distributions, and parameter estimates for all fitted distributions

## 10. Assumptions & Risks

| Assumption | Risk | Mitigation |
|------------|------|------------|
| Activity-level grouping is sufficient for most activities | Resource-specific duration differences may be masked | Review activity×resource splits for high-volume activities; split only where difference is measurable |
| Two-regime arrival model captures bursty pattern | Burst/gap threshold may misclassify some IATs | Validate threshold sensitivity; consider mixture models if needed |
| Failure probabilities are stationary | Failure rates may vary over time or by variant | Check for time/variant-dependent failure patterns; flag if detected |
| Planned durations are accurate references | Planned values may be outdated or incorrect | Compare planned vs. actual; flag large discrepancies for review |
| Low-sample pooling within resource class is valid | Resource class may mask meaningful differences | Use planned durations as priors; report wider confidence intervals |
