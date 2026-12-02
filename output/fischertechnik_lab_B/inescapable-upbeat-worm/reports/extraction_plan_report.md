# Extraction Plan Report — Fischertechnik Lab B

**Phase 3 — Parameter Extraction Strategy**

---

## 1. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | Start/end timestamps available for all 461 activity instances. `actual_duration` (service time only) computable from `operation_end_time` − `time:timestamp` (start row). `planned_operation_time` available for all activities — extract as separate validation set. |
| `inter-arrival-times-agent` | **YES** | 38 cases with valid arrival timestamps. Bursty release pattern confirmed (14 bursts, mean size 2.7). All 38 cases included, including 3 failure-only cases — arrivals are real system inputs regardless of downstream outcome. |
| `quantities-quality-agent` | **NO** | No quantity or quality columns exist in the cleaned log. The `parameters` column (dropped during cleaning) contained positions and quantities but was not retained. No yield, defect count, or batch-size columns available. |
| `distribution-fitting-agent` | **YES** | Required for all extracted parameters: processing times, inter-arrival times (burst sizes, gap IATs, burst IATs), and retry delays. Statistical fitting needed to select appropriate distributions for simulation. |

---

## 2. Processing Time Extraction

### 2.1 Aggregation Strategy

**Primary level: Activity × Resource**

Processing times are extracted at the **activity-resource** level. This is the finest granularity justified by the data, given that:
- Most activities are bound to specific resources (e.g., `/ov/burn` → `ov_1` or `ov_2` depending on variant)
- The topology shows station-specific routing (station 1 vs. station 2)
- Resource classes with two stations may have different durations due to setup differences

**Splitting criteria for high-volume activities:**

The activity `/vgr/pick_up_and_transport` is the highest-volume activity, executed by both `vgr_1` and `vgr_2`. Splitting by resource is warranted only if:
1. The mean duration differs by >10% between `vgr_1` and `vgr_2`
2. The difference is statistically detectable (even with small samples, a large effect size justifies splitting)
3. The sample size per resource is ≥3

If splitting is not justified, pool all `/vgr/pick_up_and_transport` instances into a single group.

**Low-sample pooling rule:**

For activity-resource combinations with **fewer than 5 observations**, pool within the **resource class** (e.g., pool `mm_1` and `mm_2` observations for the same activity). This preserves resource-class-level variation while avoiding unreliable single-resource estimates.

### 2.2 Planned vs. Actual Durations

Extract **two parallel datasets**:
1. **Actual durations**: `operation_end_time` − `time:timestamp` (from the `start` row) — service time only, excludes queueing
2. **Planned durations**: `planned_operation_time` parsed to seconds — used for comparison/validation

Planned durations serve as:
- Sanity checks against actual durations (large deviations may indicate data quality issues)
- Fallback estimates for activities with very few actual observations (<3)
- Reference for process improvement analysis

### 2.3 Cases Included/Excluded

| Category | Count | Action |
|---|---|---|
| Successful completions | 452 | Include all |
| Failed completions | 9 | Include for duration extraction (failure durations are valid service times) |
| WF_102_16 (truncation artifact) | 1 case | **Exclude** — single-event truncation artifact |
| Early exit cases | 24 cases | Include — these are genuine process outcomes, not censoring artifacts |

**Total activity instances for duration extraction: 460** (461 minus 1 from WF_102_16)

### 2.4 Waiting Time Extraction

Extract waiting times separately for validation:
- **Queue time**: `time:timestamp` (start row) − `time:timestamp` (scheduled row)
- Used to validate queue discipline assumptions (hbw priority, vgr FIFO)
- Not used for service time estimation

---

## 3. Inter-Arrival Time Extraction

### 3.1 Methodology

**All 38 cases included** — including the 3 failure-only cases (WF_102, WF_104, WF_1107 early failures). Arrivals represent real system inputs regardless of downstream success/failure.

**Bursty arrival model** (confirmed by topology analysis):

Extract three parameters:
1. **Burst sizes**: Number of cases per burst (14 bursts observed, mean 2.7, range 1–9)
2. **Gap IATs**: Time between bursts (mean 394.7s, median 294.1s)
3. **Burst IATs**: Time between cases within a burst (mean 2.4s, median 1.4s)

**Burst detection algorithm:**
- Use a threshold of 60 seconds to separate bursts from gaps
- Cases arriving within 60s of each other belong to the same burst
- This threshold is conservative given the observed gap IAT median of 294s

### 3.2 Distribution Fitting for Arrivals

Fit distributions to:
- **Burst sizes**: Discrete distribution (Poisson, geometric, or empirical)
- **Gap IATs**: Continuous distribution (exponential, lognormal, gamma)
- **Burst IATs**: Continuous distribution (exponential, uniform, or empirical)

---

## 4. Failure/Rework Parameter Extraction

### 4.1 Failure Probability

Extract **per-activity failure probability** from the 9 observed failures:
- Total failure rate: 9/461 = 1.95%
- Per-activity rates will be sparse (most activities have 0 failures)
- Pool failures at the **resource class** level for more stable estimates

**Observed failure locations:**
- WF_102: 3 failures (at `/hbw/unload`, `/vgr/pick_up_and_transport`, `/hw/human_review`)
- WF_104: 4 failures (at `/hbw/unload`, `/ov/burn`, `/hw/human_review`)
- WF_1107: 1 failure

### 4.2 Retry Delay

Extract **retry delay** as the time between:
- `operation_end_time` of the failed attempt
- `time:timestamp` (start row) of the retry attempt on the same resource

This captures the rework loop duration. With only 9 failures, retry delays will be sparse. Use the following approach:
1. Extract all observed retry delays (expected: 9 values)
2. If <5 retry delays observed, use the mean as a point estimate with a uniform distribution (mean ± 50%)
3. If ≥5 retry delays, fit a distribution (exponential or lognormal)

### 4.3 Failure Modeling in Simulation

Failures are modeled as **retry-on-same-resource with delay**:
1. Activity completes with `lifecycle:state = "failure"`
2. After a stochastic retry delay, the same activity is re-attempted on the same resource
3. The retry follows the same service time distribution as the original attempt

---

## 5. Distribution Fitting Strategy

### 5.1 Candidate Distributions

| Parameter Type | Candidate Distributions | Rationale |
|---|---|---|
| Processing times | Lognormal, Gamma, Weibull, Normal | Manufacturing times are typically right-skewed; lognormal and gamma are standard choices |
| Gap IATs | Exponential, Lognormal, Gamma | Inter-arrival times are non-negative and often right-skewed |
| Burst IATs | Exponential, Uniform | Short intra-burst intervals may be more uniform |
| Burst sizes | Poisson, Geometric, Empirical | Discrete count data; small sample may require empirical distribution |
| Retry delays | Exponential, Lognormal | Non-negative, right-skewed delays |

### 5.2 Fitting Procedure

1. **Fit all candidate distributions** to each parameter group using maximum likelihood estimation
2. **Rank by goodness-of-fit**: Anderson-Darling test (preferred for small samples), Kolmogorov-Smirnov test
3. **Select the best-fitting distribution** that passes the goodness-of-fit test at α = 0.05
4. **Fallback**: If no distribution passes, use the empirical distribution (ECDF)
5. **Minimum sample requirement**: Require ≥5 observations per group for distribution fitting; use empirical or planned durations for smaller groups

### 5.3 Sample Size Considerations

With 460 activity instances across 20 activities and 15 resources, many activity-resource combinations will have <10 observations. The strategy:
- **≥10 observations**: Fit distributions normally
- **5–9 observations**: Fit distributions but flag as low-confidence; consider pooling
- **<5 observations**: Pool within resource class or use planned durations as point estimates

---

## 6. Extraction Summary

| Extraction Task | Agent | Input Data | Output |
|---|---|---|---|
| Processing times (actual) | durations-processing-times-agent | `time:timestamp`, `operation_end_time` per activity instance | Duration distributions per activity-resource group |
| Processing times (planned) | durations-processing-times-agent | `planned_operation_time` per activity | Planned duration reference table |
| Inter-arrival times | inter-arrival-times-agent | Case arrival timestamps (all 38 cases) | Burst size, gap IAT, burst IAT distributions |
| Failure probabilities | durations-processing-times-agent | `lifecycle:state` per activity instance | Per-activity and per-resource-class failure rates |
| Retry delays | durations-processing-times-agent | Timestamps of failed and retry attempts | Retry delay distribution |
| Distribution fitting | distribution-fitting-agent | All extracted parameters | Fitted distribution parameters for simulation |

---

## 7. Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Low sample sizes for many activity-resource combos | High | Medium | Pool within resource class; use planned durations as fallback |
| Sparse failure data (9 failures total) | High | Low | Pool at resource-class level; use point estimates with uncertainty bounds |
| Burst detection threshold sensitivity | Medium | Medium | Validate with alternative thresholds (30s, 90s); check robustness |
| Distribution fitting with small samples | High | Medium | Use Anderson-Darling test; fallback to empirical distributions |
| vgr duration splitting ambiguity | Medium | Low | Test statistical significance; default to pooled if inconclusive |

---

## 8. Next Steps

1. Execute `durations-processing-times-agent` to extract actual and planned durations
2. Execute `inter-arrival-times-agent` to extract bursty arrival parameters
3. Execute `distribution-fitting-agent` to fit distributions to all extracted parameters
4. Validate fitted distributions against the event log using goodness-of-fit metrics
5. Document final distribution parameters in the simulation spec
