# Extraction Plan Report — Phase 3

**Dataset**: `eventlog_cleaned.parquet` | **Cases**: 38 | **Activity instances**: 461 | **Time span**: ~99 min

---

## 1. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| `durations-processing-times-agent` | ✅ Yes | Start/end timestamps available for all 461 instances. Extract actual service durations + planned durations. |
| `inter-arrival-times-agent` | ✅ Yes | 38 case releases observed. Bursty arrival pattern requires gap/burst decomposition. |
| `quantities-quality-agent` | ❌ No | No quantity columns in data. Quality captured via `lifecycle:state` (success/failure) — handled by failure extraction in durations agent. |
| `distribution-fitting-agent` | ✅ Yes | Required for all extracted parameters (durations, inter-arrival times, failure probabilities). |

---

## 2. Service Time Extraction

### 2.1 Grouping Strategy

**Primary level**: Activity × Resource (activity-resource pairs).

**Rationale**: The topology shows resource-specific assignments (e.g., `/ov/burn` on `ov_1` vs `ov_2`, `/mm/mill` on `mm_1` vs `mm_2`). Extract at the finest granularity first, then pool where evidence supports it.

**Pooling rules for low-sample combos**:
- Pool within **resource class** when an activity-resource pair has <5 observations.
- Example: `/mm/deburr` on `mm_2` (WF_108, 1 case) → pool with `/mm/deburr` on `mm_1` if durations are statistically indistinguishable.
- Do NOT pool across resource classes (e.g., `mm` and `sm` are different machines).

**High-volume activities requiring resource split check**:
- `/vgr/pick_up_and_transport`: Appears on both `vgr_1` and `vgr_2` across many variants. Extract separately, then test for difference.
- `/hbw/unload`, `/hbw/store`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`: Split by `hbw_1` vs `hbw_2`.
- `/ov/burn`: Split by `ov_1` vs `ov_2`.
- `/mm/mill`: Split by `mm_1` vs `mm_2`.

### 2.2 Planned vs Actual Durations

Extract **two parallel sets**:
1. **Actual durations**: `operation_end_time − time:timestamp` (from `start` transition row).
2. **Planned durations**: Parse `planned_operation_time` string (format: `"0 days HH:MM:SS"`) to seconds.

**Purpose**: Compare actual vs planned to identify systematic deviations (e.g., oven burn times consistently longer than planned). Report both in output; use actual for simulation parameters.

### 2.3 Concurrent Steps

4 concurrent pairs identified in topology. For these, extract durations independently (each step has its own start/end). No special handling needed — durations are measured from each step's own `start` to `operation_end_time`.

Concurrent pairs:
- `/hbw/store_empty_bucket` || `/ov/burn`
- `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
- `/hbw/get_empty_bucket` || `/vgr/pick_up_and_transport`
- `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket`

---

## 3. Arrival Process Extraction

### 3.1 Scope

**Use all 38 cases** (including 3 failure-only cases that never progressed beyond `/hbw/unload`). Arrivals are real system inputs regardless of downstream outcome.

### 3.2 Extraction Targets

1. **Raw inter-arrival times**: Time between consecutive case releases (first `scheduled` timestamp per case).
2. **Burst decomposition**:
   - Identify bursts (sequences of arrivals with IAT < threshold, e.g., <60s).
   - Extract **burst sizes** (number of cases per burst).
   - Extract **gap times** (time between bursts).
   - Extract **within-burst IATs** (time between consecutive cases within a burst).
3. **Burst detection parameters**: From topology report — mean burst size 2.7, mean within-burst IAT 2.4s, mean gap IAT 394.7s.

### 3.3 Edge Cases

- **Initial WIP = 0**: First case arrival marks the start of the observation window. No warm-up period needed.
- **Burst/gap threshold**: Use 60s as the gap threshold (consistent with topology report's two-regime finding).

---

## 4. Failure / Rework Extraction

### 4.1 Failure Probability

Extract **failure probability per activity** from the 9 observed failures across 461 instances.

**Method**: For each activity, compute `failure_count / total_instances`. Report as empirical probability with confidence intervals (binomial).

### 4.2 Failure Consequences

From topology evidence:
- Failures at `/hbw/unload` and `/vgr/pick_up_and_transport` → case termination (no recovery).
- No retry-on-same-resource pattern observed.
- Model failures as **early exits** with probability `p_failure` at the failing activity.

### 4.3 Retry Delay

**Not applicable**: No retries observed in data. Do not extract retry-delay parameters.

---

## 5. Cases to Exclude / Include

| Case Type | Count | Action | Reason |
|-----------|-------|--------|--------|
| Complete cases (14/38) | 14 | Include for all extractions | Full lifecycle data |
| Early-exit cases (24/38) | 24 | Include for durations, arrivals | Genuine process terminations; durations for completed steps are valid |
| Failure-only cases (3 cases) | 3 | Include for arrivals only | Arrivals are real; durations limited to failed step only |
| WF_103, WF_109 (100% early exit) | 9 cases | Include for durations of observed steps | No complete cases, but partial durations are valid |

**No cases are excluded from duration extraction.** All completed activity instances (success or failure) provide valid service time data.

---

## 6. Distribution Fitting Plan

### 6.1 Parameters to Fit

| Parameter | Data Source | Sample Size (est.) | Notes |
|-----------|-------------|-------------------|-------|
| Service durations (per activity-resource) | Actual durations | 5–100+ per combo | Fit to common distributions (exponential, lognormal, gamma, Weibull) |
| Planned durations (per activity) | Parsed `planned_operation_time` | Same as above | For comparison only; may be deterministic |
| Inter-arrival times (gaps) | Between-burst gaps | ~5–10 gaps | Likely exponential or deterministic |
| Inter-arrival times (within-burst) | Within-burst IATs | ~20–30 | Likely exponential or uniform |
| Burst sizes | Count per burst | ~5–10 bursts | Discrete distribution (Poisson, geometric) |
| Failure probabilities (per activity) | Success/failure counts | 5–100+ per activity | Binomial proportion; no distribution fitting needed |

### 6.2 Fitting Methodology

1. **Goodness-of-fit**: Use Kolmogorov-Smirnov (continuous) or Chi-square (discrete) tests.
2. **Distribution candidates**: Exponential, lognormal, gamma, Weibull for durations. Exponential/uniform for IATs. Poisson/geometric for burst sizes.
3. **Low-sample handling**: For combos with <10 observations, use the resource-class pooled distribution or fall back to the activity-level distribution.
4. **Report**: Best-fit distribution, parameters, p-value, AIC/BIC for top 3 candidates.

---

## 7. Extraction Output Structure

```
extraction_results/
├── durations/
│   ├── actual_durations.csv          # Per activity-resource: mean, std, min, max, n
│   ├── planned_durations.csv         # Per activity: planned value, n
│   ├── duration_comparison.csv       # Actual vs planned: ratio, deviation
│   └── distribution_fits/            # One file per activity-resource combo
│       ├── vgr_pick_up_and_transport_vgr_1.json
│       ├── vgr_pick_up_and_transport_vgr_2.json
│       ├── ...
├── arrivals/
│   ├── raw_iats.csv                  # All 37 inter-arrival times
│   ├── burst_analysis.csv            # Burst IDs, sizes, gap times
│   ├── gap_distribution.json         # Fitted distribution for gaps
│   ├── within_burst_distribution.json # Fitted distribution for within-burst IATs
│   └── burst_size_distribution.json  # Fitted distribution for burst sizes
├── failures/
│   ├── failure_probabilities.csv     # Per activity: failure_count, total, p_failure
│   └── failure_summary.json          # Overall failure rate, activities with failures
└── metadata.json                     # Extraction timestamps, version, notes
```

---

## 8. Risk Register

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Low sample sizes for rare activity-resource combos | High | Medium | Pool within resource class; use activity-level fallback |
| Burst/gap threshold sensitivity | Medium | Low | Test multiple thresholds (30s, 60s, 120s); report sensitivity |
| Planned duration parsing errors | Low | Low | Validate parsed values against actual durations; flag outliers |
| Concurrent step duration contamination | Low | Low | Verify concurrent steps have independent start/end timestamps |
| WF_103/WF_109 durations biased (no complete cases) | Medium | Low | Report separately; note that these are partial-path durations only |

---

## 9. Execution Order

1. **durations-processing-times-agent**: Extract actual and planned durations for all 461 instances. Group by activity-resource.
2. **inter-arrival-times-agent**: Extract arrival timestamps, decompose into bursts/gaps, fit distributions.
3. **distribution-fitting-agent**: Fit distributions to all extracted parameters. Handle low-sample pooling.
4. **Integration**: Combine results into final parameter set for simulation model.

---

**Decision log**:
- All 38 cases used for arrivals (per user instruction).
- Activity-resource level extraction with resource-class pooling for low samples.
- Planned durations extracted separately for validation.
- Failure probabilities extracted per activity; no retry-delay (no retries observed).
- No quantities-quality extraction (no relevant columns).
