# Extraction Plan Report — Fischertechnik Lab A

**Phase:** 3 — Extraction Planning  
**Generated from:** Column mapping report, topology report, spec sections  
**Observation window:** 2021-07-06T15:08:27.914751+00:00 → +3183.2 s (~53 min)  
**Dataset:** 576 event rows, 192 activity instances, 18 cases, 15 resources, 9 variants

---

## 1 Service Time Extraction (durations-processing-times-agent)

**Deploy: YES**

### 1.1 What to Extract

Service times for all 20 observed activities, computed as:

> **service_time** = `operation_end_time` − `time:timestamp` on the `start` row

### 1.2 Grouping Strategy

**Primary grouping: per activity** (not per activity × resource).

Rationale:
- Most activities are executed on a single fixed resource (e.g., `/dm/cylindrical_drill` only on `dm_2`, `/pm/punch_gill` only on `pm_1`, `/hw/human_review` only on `hw_1`).
- Activities shared across resources (`/vgr/pick_up_and_transport`, `/mm/mill`, `/mm/deburr`, `/ov/burn`, `/sm/sort`, `/sm/transport`, `/wt/pick_up_and_transport`) have very few observations per resource instance (often ≤3 per resource). Splitting by resource would yield insufficient samples for reliable distribution fitting.
- The topology report does not indicate resource-specific service time differences.

**Exception — `/vgr/pick_up_and_transport`**: This activity runs on both `vgr_1` and `vgr_2` and represents different transport distances (shop floor 1 vs shop floor 2). If sample sizes permit (≥5 per resource), consider a secondary split by resource. Otherwise, use a single pooled distribution.

### 1.3 Cases to Include / Exclude

| Category | Action | Rationale |
|----------|--------|-----------|
| Successful completions (184 instances) | **Include** | Valid service times |
| Failed completions (8 instances) | **Exclude** | Service was interrupted; duration is censored and not representative of normal processing |
| Right-censored cases (WF_104_21, WF_108_18, WF_109_16) | **Include** (for completed steps only) | Steps that completed successfully within the window have valid service times |
| Retried instances | **Include** (as separate observations) | Retries are new activity instances with their own service times; they reflect the actual process behavior including rework |

### 1.4 Activity-Specific Notes

| Activity | Expected N (success) | Notes |
|----------|---------------------|-------|
| `/vgr/pick_up_and_transport` | ~40+ | Most frequent; shared across vgr_1/vgr_2. Consider resource split. |
| `/hbw/unload` | ~14 | Always on hbw_2 |
| `/hbw/store` | 3 | Only 3 complete cases; very low sample. Use with caution. |
| `/hbw/store_empty_bucket` | ~14 | Always on hbw_2 |
| `/hbw/get_empty_bucket` | ~12 | Always on hbw_1 |
| `/hw/human_review` | ~12 | Always on hw_1 |
| `/ov/burn` | ~14 | Shared ov_1/ov_2 |
| `/ov/temper` | ~6 | Only on ov_1 |
| `/mm/mill` | ~8 | Shared mm_1/mm_2 |
| `/mm/deburr` | ~10 | Shared mm_1/mm_2 |
| `/mm/drill` | ~5 | Shared mm_1/mm_2 |
| `/mm/transport_from_to` | ~1 | Very low sample (WF_1106 only) |
| `/sm/sort` | ~5 | Shared sm_1/sm_2 |
| `/sm/transport` | ~6 | Shared sm_1/sm_2 |
| `/wt/pick_up_and_transport` | ~12 | Shared wt_1/wt_2 |
| `/dm/lower` | ~1 | Very low sample (WF_102 only) |
| `/dm/cylindrical_drill` | ~1 | Very low sample (WF_1106 only) |
| `/pm/punch_gill` | ~1 | Very low sample (WF_104 only) |
| `/pm/punch_recesses` | ~2 | Low sample (WF_103 only) |
| `/pm/punch_ribbing` | ~3 | Low sample (WF_109, WF_1107) |

**Low-sample warning:** Several activities have ≤3 successful observations. Distribution fitting for these will be unreliable. Consider using the `planned_operation_time` as a fallback or fixed duration for activities with N ≤ 2.

### 1.5 Reference: Planned Operation Times

The `planned_operation_time` column provides nominal durations. These should be used as:
1. Sanity checks against extracted empirical distributions
2. Fallback values for activities with insufficient observations (N ≤ 2)

---

## 2 Arrival Process Extraction (inter-arrival-times-agent)

**Deploy: YES**

### 2.1 What to Extract

Case release inter-arrival times, where a "release" is defined as the first observed event (`/hbw/unload` scheduled, or `/vgr/pick_up_and_transport` scheduled for WF_104) for each case.

### 2.2 Expected Pattern

From the topology report:
- **18 releases** over 3183 s
- **Bursty pattern:** 7 bursts, mean burst size 2.57 cases
- **Within-burst IAT:** ~1.6 s (rapid sequential loading)
- **Between-burst gap IAT:** ~377.5 s (long idle periods)
- **No WIP cap** or completion-triggered release detected

### 2.3 Modelling Approach

The arrival process should be modelled as a **compound process**:
1. **Burst arrival process:** Inter-arrival times between bursts (fit a distribution to the ~377 s gaps)
2. **Burst size distribution:** Number of cases per burst (fit a discrete distribution)
3. **Within-burst spacing:** Inter-arrival times within a burst (fit a distribution to the ~1.6 s intervals)

This captures the batch-loading behavior observed in the data.

### 2.4 Cases to Include

All 18 cases, including right-censored ones. The release timestamp is the first event of each case, which is always observed (no left censoring).

---

## 3 Quantity/Quality Statistics (quantities-quality-agent)

**Deploy: NO**

### 3.1 Rationale

- No quantity columns (batch sizes, throughput counts) exist in the dataset beyond the case-level granularity already captured.
- Quality outcomes are binary (`lifecycle:state`: success/failure) and already captured in the service time extraction (failed instances are excluded).
- The failure rate (8/192 = 4.2%) and failure codes (418: precondition not met, 401: unauthorized) are process-level diagnostics, not product quality metrics.
- No dedicated quality measurement columns (e.g., defect counts, tolerance deviations) are present.

### 3.2 Failure Rate Note

The 4.2% failure rate should be noted for the simulation design but does not require a separate extraction agent. Failed operations are retried as new activity instances, so the retry behavior is implicitly captured in the service time data.

---

## 4 Distribution Fitting Strategy (distribution-fitting-agent)

**Deploy: YES**

### 4.1 Service Time Distributions

For each activity with sufficient observations (N ≥ 5):
1. Fit candidate distributions: **Exponential, Lognormal, Normal, Gamma, Weibull**
2. Select best fit using **AIC** (Akaike Information Criterion) as primary criterion, with **Kolmogorov-Smirnov test** as secondary validation
3. Report fitted parameters, AIC, and KS p-value

For activities with low observations (3 ≤ N < 5):
1. Attempt fitting but flag as **low-confidence**
2. Compare against `planned_operation_time` as a sanity check
3. Recommend using a fixed duration or the planned time if fitting is unreliable

For activities with very low observations (N ≤ 2):
1. **Do not fit** a distribution
2. Use `planned_operation_time` as the fixed service duration
3. Flag for potential future data collection

### 4.2 Arrival Process Distributions

Fit distributions to:
1. **Between-burst gaps:** Continuous distribution (Exponential, Weibull, Gamma) for the ~377 s inter-burst intervals
2. **Burst sizes:** Discrete distribution (Poisson, Geometric) for burst cardinality
3. **Within-burst spacing:** Continuous distribution for the ~1.6 s intra-burst intervals

### 4.3 Validation

- Compare fitted distributions against empirical CDFs using KS tests
- Flag any distribution with KS p-value < 0.05 as potentially misspecified
- For low-sample activities, prioritize planned_operation_time over fitted distributions

---

## 5 Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| `durations-processing-times-agent` | ✅ YES | Extract service times for all 20 activities from 184 successful completions. Group by activity; consider resource split for `/vgr/pick_up_and_transport` only. Exclude 8 failed instances. |
| `inter-arrival-times-agent` | ✅ YES | Extract case release IATs from 18 releases. Model as compound burst process (burst arrival × burst size × within-burst spacing). |
| `quantities-quality-agent` | ❌ NO | No quantity or quality measurement columns exist. Binary success/failure already handled in service time extraction. |
| `distribution-fitting-agent` | ✅ YES | Fit distributions to service times (per activity) and arrival process components. Use planned_operation_time as fallback for N ≤ 2. |

### 5.1 Execution Order

1. **durations-processing-times-agent** — Extract all service times first (foundational data)
2. **inter-arrival-times-agent** — Extract arrival process independently (no dependency on service times)
3. **distribution-fitting-agent** — Fit distributions to outputs from agents 1 and 2

Agents 1 and 2 can run in parallel. Agent 3 depends on both.

---

## 6 Summary of Extraction Scope

| Parameter | Activities/Cases | Observations | Confidence |
|-----------|-----------------|--------------|------------|
| Service times | 20 activities | 184 successful instances | High for frequent activities; Low for ≤3 observations |
| Arrival process | 18 releases | 17 inter-arrival intervals | Moderate (small N, but clear burst pattern) |
| Failure rate | — | 8/192 = 4.2% | Informational only |

### 6.1 Key Risks

1. **Low sample sizes:** 7 activities have ≤3 successful observations. Distribution fitting will be unreliable for these.
2. **Right-censored cases:** 3 cases (WF_104_21, WF_108_18, WF_109_16) are excluded from routing but their completed steps contribute to service times.
3. **Variant mix uncertainty:** Uniform 1/9 mix based on only 18 cases may not reflect true long-run proportions.
4. **Early exits:** 67% of cases exit before completion. This is a process characteristic, not a data quality issue, but limits the number of complete routing observations.
