# Quantities & Quality Report — Fischertechnik Lab B

## 1. Scope

| Parameter | Value |
|-----------|-------|
| Source | `eventlog_cleaned.parquet` (1,383 rows × 10 columns) |
| Activity instances | 461 (452 success, 9 failure) |
| Cases | 38 (14 complete, 24 early exit) |
| Activities with failures | 4 out of 20 |
| Overall failure rate | 2.0% (9/461) |

## 2. Failure Probabilities

### 2.1 Per-Activity Failure Rates

| Activity | Total Instances | Failures | Failure Rate |
|----------|-----------------|----------|--------------|
| `/wt/pick_up_and_transport` | 41 | 4 | **9.8%** |
| `/hbw/store_empty_bucket` | 37 | 2 | **5.4%** |
| `/hbw/unload` | 38 | 2 | **5.3%** |
| `/vgr/pick_up_and_transport` | 127 | 1 | **0.8%** |
| All other 16 activities | 218 | 0 | 0.0% |
| **Total** | **461** | **9** | **2.0%** |

### 2.2 Per-Activity-Resource Failure Rates

All failures occurred on specific resources within their resource class:

| Activity | Resource | Total | Failures | Failure Rate |
|----------|----------|-------|----------|--------------|
| `/wt/pick_up_and_transport` | `wt_1` | 27 | 4 | **14.8%** |
| `/wt/pick_up_and_transport` | `wt_2` | 14 | 0 | 0.0% |
| `/hbw/store_empty_bucket` | `hbw_2` | 36 | 2 | **5.6%** |
| `/hbw/store_empty_bucket` | `hbw_1` | 1 | 0 | 0.0% |
| `/hbw/unload` | `hbw_2` | 38 | 2 | **5.3%** |
| `/hbw/unload` | `hbw_1` | 0 | 0 | N/A |
| `/vgr/pick_up_and_transport` | `vgr_1` | 85 | 1 | **1.2%** |
| `/vgr/pick_up_and_transport` | `vgr_2` | 42 | 0 | 0.0% |

**Note:** `/hbw/unload` only runs on `hbw_2` (38 instances, 0 on `hbw_1`). `/hbw/store_empty_bucket` runs almost exclusively on `hbw_2` (36 vs 1 on `hbw_1`).

### 2.3 Failure Distribution by Variant

| Variant | Cases | Failures | Failed Cases |
|---------|-------|----------|--------------|
| WF_102 | 5 | 3 | WF_102_15, WF_102_16, WF_102_17 |
| WF_104 | 5 | 4 | WF_104_8 (3 failures), WF_104_9 (1 failure) |
| WF_109 | 4 | 1 | WF_109_6 |
| WF_1107 | 2 | 1 | WF_1107_7 |
| Other variants | 22 | 0 | — |

## 3. Failure Behavior Classification

Failures exhibit three distinct behaviors:

### 3.1 Retry-on-Same-Resource (4 failures)

All 4 `/wt/pick_up_and_transport` failures on `wt_1` were retried on the same resource:

| Fail Instance | Case | Retry Instance | Retry Outcome | Retry Delay (s) |
|---------------|------|----------------|---------------|-----------------|
| `a_14015` | WF_104_8 | `a_14055` | failure | 11.9 |
| `a_14055` | WF_104_8 | `a_14239` | success | 71.8 |
| `a_16539` | WF_109_6 | `a_16822` | success | 15.8 |
| `a_17498` | WF_1107_7 | `a_17555` | success | 21.2 |

Note: WF_104_8 experienced a **failure chain** — two consecutive failures before eventual success. The delay from the first failure to the second attempt was 11.9 s, and from the second failure to the successful retry was 71.8 s.

### 3.2 Non-Blocking Skip (2 failures)

`/hbw/store_empty_bucket` failures on `hbw_2` were **not retried** — the case continued to the next activity without retrying the failed step:

| Fail Instance | Case | Next Activity | Behavior |
|---------------|------|---------------|----------|
| `a_13354` | WF_102_15 | `/mm/drill` (on mm_2) | Step skipped, case continued |
| `a_13611` | WF_104_8 | `/mm/mill` (on mm_2) | Step skipped, case continued |

In both cases, the workpiece proceeded to machining without the empty bucket being stored. The process flow continued normally.

### 3.3 Blocking Termination (3 failures)

Failures at `/hbw/unload` and `/vgr/pick_up_and_transport` caused **case termination** — no subsequent events:

| Fail Instance | Case | Activity | Behavior |
|---------------|------|----------|----------|
| `a_15150` | WF_104_9 | `/hbw/unload` | Case terminated (1 event total) |
| `a_15339` | WF_102_16 | `/vgr/pick_up_and_transport` | Case terminated (truncation artifact) |
| `a_16268` | WF_102_17 | `/hbw/unload` | Case terminated (1 event total) |

**Note:** WF_102_16 is a known truncation artifact (9 events before failure). WF_104_9 and WF_102_17 each had only 1 event (the failed `/hbw/unload`).

## 4. Retry Delay Distribution

### 4.1 Observed Retry Delays

Only `/wt/pick_up_and_transport` on `wt_1` has observed retry delays (n=4):

| Delay (s) | Context |
|-----------|---------|
| 11.9 | Failure → failure (WF_104_8, 2nd attempt) |
| 71.8 | Failure → success (WF_104_8, 3rd attempt) |
| 15.8 | Failure → success (WF_109_6) |
| 21.2 | Failure → success (WF_1107_7) |

**Summary statistics:**
- Mean: 30.2 s
- Std: 28.0 s
- Min: 11.9 s
- Max: 71.8 s
- Median: 18.5 s

### 4.2 Distribution Fitting (Proposed)

With only 4 observations, distribution fitting is uncertain. The data suggests an exponential distribution:

- **Exponential(λ = 1/30.2)**: rate parameter λ ≈ 0.0331 s⁻¹, mean = 30.2 s
- Alternative: **Uniform(10, 72)**: bounded by observed range

**Recommendation:** Use `exponential(scale=30.2)` for retry delays at `/wt/pick_up_and_transport`. The high variance (std ≈ mean) is consistent with exponential behavior.

### 4.3 No Retry Delays for Other Activities

- `/hbw/store_empty_bucket`: No retries observed (step skipped)
- `/hbw/unload`: No retries observed (case terminated)
- `/vgr/pick_up_and_transport`: No retries observed (case terminated)

## 5. Modelling Approach

### 5.1 Failure as Bernoulli Trial

Each activity is modeled as a Bernoulli trial with activity-specific failure probability:

| Activity | Failure Probability (p) | Sample Size (n) | 95% CI (Wilson) |
|----------|------------------------|-----------------|-----------------|
| `/wt/pick_up_and_transport` | 0.098 | 41 | [0.029, 0.240] |
| `/hbw/store_empty_bucket` | 0.054 | 37 | [0.007, 0.174] |
| `/hbw/unload` | 0.053 | 38 | [0.007, 0.170] |
| `/vgr/pick_up_and_transport` | 0.008 | 127 | [0.000, 0.044] |
| All other activities | 0.000 | 218 | [0.000, 0.016] |

**Note:** Confidence intervals are wide due to small sample sizes. The observed rates should be treated as point estimates with high uncertainty.

### 5.2 Failure Consequences

| Activity | On Failure | Model Behavior |
|----------|-----------|----------------|
| `/wt/pick_up_and_transport` | Retry after delay | Bernoulli(p=0.098); on failure, wait `exponential(30.2)` then retry |
| `/hbw/store_empty_bucket` | Skip step | Bernoulli(p=0.054); on failure, skip to next activity |
| `/hbw/unload` | Case terminates | Bernoulli(p=0.053); on failure, case ends (scrap) |
| `/vgr/pick_up_and_transport` | Case terminates | Bernoulli(p=0.008); on failure, case ends (scrap) |

### 5.3 Case Termination Rate

3 of 38 cases (7.9%) terminated due to failure:
- WF_104_9: terminated at `/hbw/unload` (first event)
- WF_102_16: terminated at `/vgr/pick_up_and_transport` (truncation artifact)
- WF_102_17: terminated at `/hbw/unload` (first event)

Excluding the truncation artifact (WF_102_16), the case termination rate is 2/37 = 5.4%.

## 6. Quality Metrics Summary

| Metric | Value |
|--------|-------|
| Overall failure rate | 2.0% (9/461) |
| Cases with at least one failure | 6/38 = 15.8% |
| Cases terminated by failure | 3/38 = 7.9% (2/37 = 5.4% excluding truncation) |
| Cases with non-blocking failure | 2/38 = 5.3% |
| Cases with retry | 3/38 = 7.9% |
| Mean retry delay | 30.2 s (n=4) |
| Activities with zero failures | 16/20 = 80% |

## 7. Limitations

1. **Small sample size:** Only 9 failures across 461 instances. Per-activity failure rates have wide confidence intervals.
2. **Resource-specific failures:** All failures occurred on specific resources (wt_1, hbw_2, vgr_1). It is unclear whether failures are resource-specific or random.
3. **No retry data for most activities:** Only `/wt/pick_up_and_transport` has observed retry delays. Other activities either skip or terminate.
4. **WF_102_16 truncation:** This case is a known artifact; its failure may not represent real system behavior.
5. **No yield/scrap columns:** The dataset does not contain explicit quality measurements (dimensions, tolerances). Failure is inferred from lifecycle state only.
