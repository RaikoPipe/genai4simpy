# Extraction Plan Report — Fischertechnik Lab B

**Generated from**: Phase 1 (Column Mapping) and Phase 2 (Topology) reports
**Data**: `eventlog_cleaned.parquet` (1,383 rows, 461 activity instances, 38 cases)
**Observation window**: 2021-06-30 15:24:34 → 17:03:18 (~5,944 s ≈ 99 min)

---

## 1 Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | ✅ **YES** | Service times computable from `time:timestamp` (start) → `operation_end_time` (complete). Planned durations available in `planned_operation_time` for validation. |
| `inter-arrival-times-agent` | ✅ **YES** | 38 cases with full arrival timestamps. Bursty release pattern requires two-regime extraction (gap + burst). |
| `quantities-quality-agent` | ❌ **NO** | No quantity or quality columns in the dataset. All columns related to batch size, defect counts, or quality metrics are absent. |
| `distribution-fitting-agent` | ✅ **YES** | Required for all extracted parameters: service times, inter-arrival gaps, burst sizes, failure retry delays. |

---

## 2 Processing Time Extraction

### 2.1 Service Time Computation

Service time for each activity instance:

```
service_time = operation_end_time(complete row) − time:timestamp(start row)
```

This excludes queueing delay. Waiting time (queue delay) is separately computable as:

```
waiting_time = time:timestamp(start row) − time:timestamp(scheduled row)
```

### 2.2 Aggregation Strategy

**Primary level**: Activity × Resource (e.g., `/mm/mill` on `mm_1`)

**Rationale**: The topology shows deterministic resource assignment per activity in most variants (e.g., `/mm/mill` always on `mm_1`, `/mm/drill` always on `mm_2`). However, some activities use multiple resources within a class:

- `/vgr/pick_up_and_transport`: uses both `vgr_1` and `vgr_2` (different roles — entry vs. internal transport)
- `/hbw/unload`, `/hbw/store_empty_bucket`: always `hbw_2`
- `/hbw/get_empty_bucket`, `/hbw/store`: always `hbw_1`
- `/ov/burn`: uses both `ov_1` and `ov_2` (variant-dependent)
- `/wt/pick_up_and_transport`: uses both `wt_1` and `wt_2` (variant-dependent)
- `/sm/sort`, `/sm/transport`: uses both `sm_1` and `sm_2` (variant-dependent)
- `/mm/mill`, `/mm/deburr`, `/mm/drill`: uses both `mm_1` and `mm_2` (variant-dependent)

**Splitting rule**: Extract at activity × resource level. Then check whether durations differ measurably between resources within the same class for the same activity. Split only where the difference is real (statistically distinguishable means or distributions).

**Pooling rule for low-sample combos**: When an activity × resource combination has fewer than **5 observations**, pool within the resource class (i.e., aggregate all instances of that activity across all resources in the class). This applies to:
- Rare variant activities (e.g., `/dm/cylindrical_drill` on `dm_2` — only 2 instances)
- Activities in low-frequency variants (WF_1107 has only 2 cases)

### 2.3 Cases to Exclude from Duration Estimation

| Exclusion | Reason |
|---|---|
| Failed activity instances (9 total) | Service times for failed instances may be truncated or anomalous. Exclude from duration estimation but retain for failure probability estimation. |
| `WF_102_16` single event | Truncation artifact identified in topology report. |

### 2.4 Planned vs. Actual Durations

Extract `planned_operation_time` as a separate parameter set for each activity instance. This enables:
- Validation of actual vs. planned processing times
- Identification of systematic deviations (e.g., planned times are consistently shorter/longer)
- Potential use of planned times as priors for distribution fitting

**Output**: Two parallel datasets — actual service times and planned durations — grouped by activity × resource.

---

## 3 Arrival Process Extraction

### 3.1 Scope

Use **all 38 cases** (including the 3 failure-only cases that never progressed beyond `/hbw/unload`). Arrivals represent real system inputs regardless of downstream outcomes.

### 3.2 Two-Regime Extraction

The topology report identifies a **bursty release pattern**:

| Regime | Description | Metric |
|---|---|---|
| **Gap process** | Time between bursts | Mean gap IAT ≈ 395 s |
| **Burst process** | Cases within a burst | Mean burst size ≈ 2.7, mean burst IAT ≈ 2.4 s |

**Extraction steps**:

1. **Identify bursts**: Group case arrivals where consecutive inter-arrival times are below a threshold (e.g., < 60 s). This separates burst-internal arrivals from inter-burst gaps.

2. **Extract gap distribution**: Fit a distribution to inter-burst arrival times (time from last case of one burst to first case of next burst).

3. **Extract burst size distribution**: Count cases per burst and fit a discrete distribution (e.g., Poisson, geometric).

4. **Extract intra-burst IAT distribution**: Fit a distribution to inter-arrival times within bursts.

### 3.3 Variant Mix

Extract the empirical variant mix from the 38 cases:

| Variant | Count | Probability |
|---|---|---|
| WF_101 | 6 | 0.158 |
| WF_102 | 5 | 0.132 |
| WF_103 | 5 | 0.132 |
| WF_104 | 5 | 0.132 |
| WF_105 | 4 | 0.105 |
| WF_108 | 3 | 0.079 |
| WF_109 | 4 | 0.105 |
| WF_1106 | 4 | 0.105 |
| WF_1107 | 2 | 0.053 |

This mix is used for variant assignment at arrival time.

---

## 4 Failure / Rework Parameter Extraction

### 4.1 Failure Probability

Extract per-activity failure probability from the 9 failed instances out of 461 total:

```
failure_probability(activity) = count(failed instances of activity) / count(total instances of activity)
```

**Activities with observed failures** (from topology report):
- `/hbw/unload`: failures in WF_102 and WF_104 cases
- `/vgr/pick_up_and_transport`: failures in WF_102 case
- Other activities: failures may exist but are not explicitly attributed in the topology

For activities with zero observed failures, set failure probability to 0 (or use a Bayesian prior with small pseudo-counts).

### 4.2 Retry Delay

For cases that retry after failure (rework on same resource), extract the **retry delay**:

```
retry_delay = time:timestamp(start of retry) − operation_end_time(failure)
```

This captures the time between a failed attempt and the subsequent retry on the same resource.

**Extraction scope**: Identify activity instances where the same case has multiple attempts at the same activity (failure followed by success on the same resource). Extract the delay between the failure completion and the retry start.

### 4.3 Failure-Induced Early Exits

Cases that terminate immediately after failure (no retry) are:
- **Excluded** from duration estimation (truncated service times)
- **Included** in failure probability estimation
- **Included** in arrival process (they are real arrivals)
- Modeled as early exits with variant-specific probabilities (already captured in topology)

---

## 5 Distribution Fitting Plan

### 5.1 Parameters Requiring Distribution Fitting

| Parameter | Data Source | Sample Size (est.) | Notes |
|---|---|---|---|
| Service times (per activity × resource) | `operation_end_time` − `time:timestamp(start)` | 5–50 per combo | Pool low-sample combos within resource class |
| Inter-burst gaps | Case arrival timestamps | ~14 gaps | Two-regime arrival process |
| Burst sizes | Case arrival timestamps | ~14 bursts | Discrete distribution |
| Intra-burst IATs | Case arrival timestamps | ~38 − 14 = ~24 | Short times (~2.4 s mean) |
| Failure retry delays | Failed → retried instances | ≤ 9 | Very small sample; may use fixed delay |
| Waiting times (for validation) | `time:timestamp(start)` − `time:timestamp(scheduled)` | 461 | For model validation, not extraction |

### 5.2 Candidate Distributions

| Parameter | Candidates | Selection Criteria |
|---|---|---|
| Service times | Exponential, Lognormal, Gamma, Weibull | AIC/BIC, KS test, physical plausibility (right-skewed) |
| Inter-burst gaps | Exponential, Lognormal, Gamma | Right-skewed, long tails |
| Burst sizes | Poisson, Geometric, Negative Binomial | Discrete, small integers |
| Intra-burst IATs | Exponential, Uniform | Short, relatively uniform |
| Retry delays | Exponential, Fixed | Very small sample; may default to fixed |

### 5.3 Small Sample Handling

For activity × resource combinations with **fewer than 5 observations**:
1. Pool within resource class (aggregate across all resources performing that activity)
2. If pooled sample is still < 5, use the planned duration as a point estimate with a coefficient of variation (CV) borrowed from similar activities
3. Flag these parameters as "low confidence" in the output

---

## 6 Extraction Output Structure

The extraction will produce the following parameter sets:

### 6.1 Service Times

```
service_times:
  - activity: str
  - resource: str (or resource_class if pooled)
  - n_observations: int
  - distribution: str (e.g., "lognormal")
  - parameters: dict (e.g., {"mu": 45.2, "sigma": 0.35})
  - mean: float
  - std: float
  - cv: float
  - planned_mean: float (from planned_operation_time)
  - pooled: bool (true if low-sample pooling was applied)
```

### 6.2 Arrival Process

```
arrival_process:
  - gap_distribution: str
  - gap_parameters: dict
  - burst_size_distribution: str
  - burst_size_parameters: dict
  - intra_burst_iat_distribution: str
  - intra_burst_iat_parameters: dict
  - variant_mix: dict (variant → probability)
```

### 6.3 Failure / Rework

```
failure_parameters:
  - activity: str
  - failure_probability: float
  - retry_delay_distribution: str (or "fixed")
  - retry_delay_parameters: dict (or {"value": float})
  - n_failures: int
  - n_total: int
```

---

## 7 Summary of Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Aggregation level | Activity × Resource (with pooling) | Deterministic resource assignment in most cases; pooling for low-sample combos |
| Failed instances | Excluded from durations, included in failure probs | Truncated/anomalous service times; valid for failure estimation |
| All 38 cases for arrivals | Yes | Arrivals are real system inputs regardless of outcome |
| Planned durations | Extracted separately | Validation and comparison with actual times |
| Failure/rework | Explicit extraction | Per context instructions — do not defer to manual modeling |
| Low-sample threshold | n < 5 → pool within resource class | Balances specificity with statistical reliability |
| Distribution fitting | AIC/BIC + KS test + physical plausibility | Standard statistical selection with domain constraints |

---

## 8 Assumptions

1. **Service times are independent of variant**: Within the same activity × resource, service times do not vary by product variant. If evidence suggests otherwise during extraction, split by variant.

2. **Stationarity**: Processing times and arrival patterns are stationary within the ~99-minute observation window.

3. **Failure retry behavior**: Retries occur on the same resource with a delay. The delay distribution is extracted from observed retry patterns.

4. **Burst threshold**: A 60-second threshold separates burst-internal arrivals from inter-burst gaps. This may be refined during extraction based on the empirical IAT distribution.

5. **No right/left censoring**: Confirmed by topology report — all cases start and end within the observation window (or exit early by design).
