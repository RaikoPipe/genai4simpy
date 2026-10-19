# Extraction Plan Report — Fischertechnik Lab A

## 1. Overview

This plan specifies which stochastic parameters must be extracted from the event log (`eventlog.parquet`, 576 rows / 192 activity instances / 18 cases) to populate the simulation spec. The topology is already captured (variants, resources, control policies). Two spec sections remain empty: **activities** (service time distributions) and **arrivals** (inter-arrival process).

## 2. Parameters to Extract

| Parameter | Source Columns | Grouping | Cases Used | Cases Excluded |
|---|---|---|---|---|
| **Service times** | `operation_end_time` − `time:timestamp`(start row) | Per activity (see §3) | 15 complete + incomplete interior (15 cases) | 3 right-censored (WF_104_21, WF_108_18, WF_109_16) |
| **Inter-arrival times** | `time:timestamp`(scheduled row) of first activity per case | Burst/gap regimes | All 17 releases (18 cases, 1 starts mid-process) | None (arrival timestamps are observed) |
| **Failure rates** | `lifecycle:state` = `failure` | Per activity | All 192 instances | None |

### 2.1 Service Times

- **Definition**: `service_time = operation_end_time − time:timestamp` on the `start` lifecycle row.
- **Sample size**: 192 instances across 20 distinct activities → average ~10 observations per activity. Small samples require careful distribution fitting.
- **Censoring**: Exclude 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) — their last activity instances may have truncated service times. Include incomplete-interior cases (early exits) — their completed activity instances have valid service times.
- **Failed instances**: Include 8 failed activity instances in service time estimation. Failures represent genuine processing attempts; excluding them would bias durations upward.

### 2.2 Inter-Arrival Times

- **Definition**: Time between consecutive case releases (first `scheduled` event of each case's first activity `/hbw/unload`).
- **Pattern**: Bursty — 6 bursts, burst IAT mean 1.59 s, gap IAT mean 453.0 s, burst size 1–8 (mean 2.83).
- **Extraction**: Two separate distributions:
  1. **Burst IAT**: Inter-arrival times within bursts (6 observations, mean ~1.6 s)
  2. **Gap IAT**: Inter-arrival times between bursts (5 observations, mean ~453 s)
  3. **Burst size**: Distribution of cases per burst (6 observations, range 1–8)
- **Note**: WF_104_20 starts mid-process (not at `/hbw/unload`); its release time is not observable. Exclude from arrival estimation.

### 2.3 Failure Rates

- 8 failures out of 192 instances (4.2% overall).
- Extract per-activity failure rate where sample size permits.
- Used to model early exits and rework in simulation.

## 3. Grouping Strategy for Service Times

### 3.1 Default: Per Activity

Group service times by `concept:name` (activity name). This is the default because:
- Most activities are served by a single resource (e.g., `/ov/burn` → ov_1 or ov_2 depending on variant, but the activity name captures the operation).
- The variant routing already specifies which resource handles each step.
- Pooling by activity maximizes sample size for distribution fitting.

### 3.2 Exception: Resource-Specific Grouping

Split by resource only where the topology shows the same activity name is performed by different resources with potentially different durations:

| Activity | Resources | Split? | Reason |
|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | **Yes** | Different robots in different zones; transport distances likely differ |
| `/mm/mill` | mm_1, mm_2 | **Yes** | Different milling machines; may have different speeds |
| `/mm/deburr` | mm_1, mm_2 | **Yes** | Same rationale as mill |
| `/sm/sort` | sm_1, sm_2 | **No** | Only 2–3 observations per resource; pool |
| `/sm/transport` | sm_1, sm_2 | **No** | Only 2–3 observations per resource; pool |
| `/ov/burn` | ov_1, ov_2 | **No** | Same operation type; pool for sample size |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | **No** | Only 2–3 observations per resource; pool |
| `/hbw/store` | hbw_1 | — | Single resource |
| `/hbw/unload` | hbw_2 | — | Single resource |

### 3.3 Variant-Specific Grouping

Do **not** split by variant. With only 18 cases and 9 variants, per-variant sample sizes would be too small (1–3 observations per activity per variant). The activity-level grouping is sufficient; variant differences in routing are already captured in the spec.

## 4. Agent Deployment Table

| Sub-Agent | Deploy? | Reason | Input | Output |
|---|---|---|---|---|
| **durations-processing-times-agent** | ✅ Yes | Service times derivable from `operation_end_time` − start timestamp. 192 instances across 20 activities. | Filtered event log (exclude 3 right-censored cases) | Per-activity service time samples, grouped per §3 |
| **inter-arrival-times-agent** | ✅ Yes | Bursty arrival pattern confirmed. Need burst IAT, gap IAT, and burst size distributions. | Case release timestamps (first `scheduled` of `/hbw/unload`) | Burst IAT samples, gap IAT samples, burst size samples |
| **quantities-quality-agent** | ❌ No | No batch/quantity columns in the data. Quality is binary (success/failure) and already captured in routing via early exits. No measurement columns for quality attributes. | — | — |
| **distribution-fitting-agent** | ✅ Yes | Required to fit parametric distributions to all extracted samples (service times, IATs, burst sizes). Small sample sizes require careful model selection. | Raw samples from durations and IAT agents | Fitted distributions (type, parameters, goodness-of-fit) for spec |

## 5. Extraction Details

### 5.1 durations-processing-times-agent

**Task**: Extract service times for all 20 activities, with resource-level splits for `/vgr/pick_up_and_transport`, `/mm/mill`, and `/mm/deburr`.

**Method**:
1. Join `scheduled` and `start` lifecycle rows by `identifier:id` to get service start time.
2. Compute `service_time = operation_end_time − time:timestamp(start row)`.
3. Group by `concept:name` (and `org:resource` where specified in §3.2).
4. Exclude activity instances belonging to right-censored cases (WF_104_21, WF_108_18, WF_109_16).
5. Include failed instances (8 total) — they represent valid processing attempts.

**Expected output**: 22 service time distributions (20 activities + 2 resource splits for vgr and mm activities that need splitting).

**Caveats**:
- Small sample sizes (average ~10 per activity, ~5 per resource split).
- Some activities may have as few as 2–3 observations.
- Extraneous waiting (100% at most resources) is excluded by using `operation_end_time − start` rather than `complete − scheduled`.

### 5.2 inter-arrival-times-agent

**Task**: Extract burst/gap arrival parameters.

**Method**:
1. Identify case release times: `time:timestamp` of the `scheduled` row for the first activity (`/hbw/unload`) of each case.
2. Exclude WF_104_20 (starts mid-process, no observable release).
3. Sort release times and compute inter-arrival times.
4. Classify each IAT as "burst" (within a burst, IAT < threshold) or "gap" (between bursts).
5. Use the topology agent's burst detection: 6 bursts, threshold ~30 s between burst and gap.
6. Extract burst sizes (number of cases per burst).

**Expected output**:
- Burst IAT: ~6 samples (mean ~1.6 s)
- Gap IAT: ~5 samples (mean ~453 s)
- Burst sizes: 6 samples (range 1–8)

**Caveats**:
- Very small sample sizes (5–6 observations per distribution).
- The 53-minute observation window captures only 6 bursts; the true burst frequency may differ.
- Consider using empirical distributions or simple parametric fits (exponential for burst IAT, lognormal for gap IAT).

### 5.3 distribution-fitting-agent

**Task**: Fit parametric distributions to all extracted samples.

**Method**:
1. For each service time sample set, fit candidate distributions (exponential, lognormal, gamma, Weibull).
2. Select the best fit using AIC/BIC and Kolmogorov-Smirnov test, with a minimum p-value threshold (e.g., 0.05).
3. For very small samples (<5), use the empirical distribution or a simple parametric default (exponential with matched mean).
4. For burst IAT: fit exponential (short, memoryless arrivals within bursts).
5. For gap IAT: fit lognormal or gamma (long-tailed gaps between bursts).
6. For burst sizes: fit discrete distribution (Poisson or geometric).

**Expected output**: For each distribution, report:
- Distribution type and parameters
- Goodness-of-fit statistics (KS p-value, AIC)
- Sample size and descriptive statistics (mean, std, min, max)
- Recommendation: use parametric or empirical

## 6. Execution Order

1. **durations-processing-times-agent** → Extract service time samples
2. **inter-arrival-times-agent** → Extract arrival process samples
3. **distribution-fitting-agent** → Fit distributions to all samples from steps 1 and 2

Steps 1 and 2 are independent and can run in parallel. Step 3 depends on both.

## 7. Integration with Simulation Spec

The fitted distributions will populate two spec sections:

### 7.1 `activities` section

```json
{
  "activity_name": {
    "service_time": {
      "distribution": "lognormal",
      "parameters": {"mu": 2.5, "sigma": 0.3},
      "unit": "seconds",
      "sample_size": 12,
      "goodness_of_fit": {"ks_p_value": 0.15, "aic": 45.2}
    },
    "failure_rate": 0.04,
    "resource_specific": {
      "resource_name": {
        "service_time": { ... }
      }
    }
  }
}
```

### 7.2 `arrivals` section

```json
{
  "type": "bursty",
  "burst_iat": {
    "distribution": "exponential",
    "parameters": {"rate": 0.63},
    "unit": "seconds"
  },
  "gap_iat": {
    "distribution": "lognormal",
    "parameters": {"mu": 6.1, "sigma": 0.5},
    "unit": "seconds"
  },
  "burst_size": {
    "distribution": "geometric",
    "parameters": {"p": 0.35},
    "mean": 2.83
  }
}
```

## 8. Risk Assessment

| Risk | Impact | Mitigation |
|---|---|---|
| Very small sample sizes (5–10 per activity) | Distribution fits may be unreliable | Use empirical distributions as fallback; report confidence intervals |
| Only 3 complete cases | Routing validation is weak | Accept topology as-is; focus extraction on service times which don't require complete cases |
| 53-minute observation window | May not capture full arrival pattern variability | Document the limitation; use burst/gap parameters with caution |
| 8 failed instances (4.2%) | May skew service time distributions | Include failures but flag activities with high failure rates for review |
| Right-censored cases excluded | Reduces sample size further | Acceptable trade-off; including censored observations would bias durations downward |
