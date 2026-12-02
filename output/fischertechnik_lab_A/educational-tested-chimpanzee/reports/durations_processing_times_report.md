# Durations & Processing Times Report

**Run:** fischertechnik_lab_A / educational-tested-chimpanzee
**Data:** `eventlog.parquet` — 192 operation instances (184 successful, 8 failed)
**Method:** Service time = `operation_end_time` (complete row) − `time:timestamp` (start row), rows linked by `identifier:id`. Failed instances (8: 7× HTTP 418, 1× HTTP 401) are excluded from service-time estimation but included in failure-rate denominators. The 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) are **included** in service-time estimation (all their instances are fully observed start→complete); they are excluded only from routing/variant-mix estimation.

---

## 1. Per-Activity Service Times (n = 184 successful instances)

| Activity | n | mean (s) | median (s) | p90 (s) | CV | min (s) | max (s) | recommended | failure p |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| /dm/cylindrical_drill | 2 | 23.99 | 23.99 | — | 0.119 | 21.97 | 26.02 | triang | 0.0 |
| /dm/lower | 2 | 14.01 | 14.01 | — | 0.013 | 13.88 | 14.14 | triang | 0.0 |
| /hbw/get_empty_bucket | 11 | 37.06 | 36.22 | 46.11 | 0.136 | 30.80 | 48.59 | empirical_quantiles | 0.0 |
| /hbw/store | 3 | 37.98 | 36.97 | — | 0.104 | 34.64 | 42.34 | triang | 0.0 |
| /hbw/store_empty_bucket | 13 | 39.43 | 40.66 | 44.35 | 0.098 | 32.64 | 44.87 | empirical_quantiles | 0.1333 |
| /hbw/unload | 16 | 39.29 | 38.43 | 47.62 | 0.148 | 32.74 | 52.25 | empirical_quantiles | 0.0588 |
| /hw/human_review | 14 | 14.00 | 3.75 | 41.53 | 1.373 | 0.44 | 62.25 | empirical_quantiles | 0.0 |
| /mm/deburr | 9 | 14.46 | 14.41 | — | 0.025 | 14.05 | 15.05 | triang | 0.0 |
| /mm/drill | 4 | 14.44 | 15.79 | — | 0.455 | 5.28 | 20.91 | triang | 0.0 |
| /mm/mill | 6 | 6.67 | 5.10 | — | 0.570 | 5.05 | 14.44 | triang | 0.0 |
| /mm/transport_from_to | 2 | 12.87 | 12.87 | — | 0.030 | 12.59 | 13.14 | triang | 0.0 |
| /ov/burn | 13 | 30.14 | 31.56 | 36.86 | 0.221 | 21.42 | 41.78 | empirical_quantiles | 0.0 |
| /ov/temper | 5 | 51.54 | 51.55 | — | 0.001 | 51.45 | 51.61 | triang | 0.0 |
| /pm/punch_gill | 1 | 27.48 | 27.48 | 27.48 | — | 27.48 | 27.48 | constant | 0.0 |
| /pm/punch_recesses | 2 | 23.64 | 23.64 | — | 0.011 | 23.45 | 23.83 | triang | 0.0 |
| /pm/punch_ribbing | 2 | 27.39 | 27.39 | — | 0.198 | 23.56 | 31.22 | triang | 0.0 |
| /sm/sort | 6 | 50.15 | 12.14 | — | 1.911 | 8.36 | 245.70 | triang | 0.0 |
| /sm/transport | 9 | 17.52 | 18.25 | — | 0.172 | 14.39 | 21.58 | triang | 0.0 |
| /vgr/pick_up_and_transport | 50 | 41.97 | 42.79 | 53.13 | 0.305 | 13.11 | 88.38 | empirical_quantiles | 0.0909 |
| /wt/pick_up_and_transport | 14 | 27.38 | 26.36 | 29.21 | 0.057 | 25.91 | 29.24 | empirical_quantiles | 0.0 |
| **Total** | **184** | | | | | | | | |

*p90 is reported from the empirical quantile table (0.9 entry) where the recommended distribution is `empirical_quantiles`; "—" indicates n < 30 with a triang/constant fallback (no quantile table produced). All values in seconds.*

### Sanity check vs `planned_operation_time`

Observed means are broadly consistent with the planned operation times in the log. Notable observations:

- **/sm/sort**: mean 50.15 s is inflated by a single 245.7 s outlier (a_32773 on sm_2); the median (12.14 s) is close to the planned time. The outlier is genuine service time (sm_2 was busy the entire window with no other instance) and is kept.
- **/hw/human_review**: high CV (1.37) reflects inherent variability in human review time (range 0.44–62.25 s); the median (3.75 s) is well below the mean, indicating a right-skewed distribution.
- **/ov/temper**: very low CV (0.001) — essentially deterministic (51.45–51.61 s).
- **/wt/pick_up_and_transport**: low CV (0.057) with a clear bimodal split by machine (see §2).
- All other activities: observed means within ~10–20% of planned means, consistent with expected process variability.

---

## 2. Machine Sensitivity Check (dual-machine activities)

Per-activity × resource sensitivity was run for the 5 activity groups running on two machines. Pooled per-activity estimates are retained in the spec; machine differences are noted below.

| Activity | Machine A (n, mean s) | Machine B (n, mean s) | Δ mean | Assessment |
|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 (32, 42.64) | vgr_2 (18, 40.76) | 1.9 s (4.4%) | Small; vgr_1 variance inflated by 88.4 s outlier. Pooled retained. |
| /ov/burn | ov_1 (8, 27.20) | ov_2 (5, 34.85) | 7.6 s (28%) | Clear difference; mirrors planned_operation_time split (ov_1 ~26 s, ov_2 ~34 s). Pooled retained. |
| /mm/deburr | mm_1 (8, 14.49) | mm_2 (1, 14.24) | 0.25 s (1.7%) | Negligible. Pooled retained. |
| /mm/drill | mm_1 (1, 20.91) | mm_2 (3, 12.29) | 8.6 s (70%) | Unreliable (n=1 for mm_1). Pooled retained. |
| /mm/mill | mm_1 (5, 5.12) | mm_2 (1, 14.44) | 9.3 s (182%) | Unreliable (n=1 for mm_2). Pooled retained. |
| /mm/transport_from_to | — | mm_2 (2, 12.87) | — | Single machine only. |
| /sm/sort | sm_1 (4, 11.70) | sm_2 (2, 127.03) | 115 s (983%) | Outlier-driven (245.7 s on sm_2). Pooled retained. |
| /sm/transport | sm_1 (5, 19.92) | sm_2 (4, 14.53) | 5.4 s (36%) | Clear difference (sm_1 consistently slower). Pooled retained. |
| /wt/pick_up_and_transport | wt_1 (8, 26.09) | wt_2 (6, 29.09) | 3.0 s (11%) | Clear, consistent difference (non-overlapping ranges 25.9–26.4 vs 28.9–29.2). Pooled retained. |

**Decision:** No per-machine split is applied in the spec. The pooled empirical-quantile / triang estimates capture the combined spread. The clearest machine differences (/ov/burn, /sm/transport, /wt/pick_up_and_transport) are noted in `assumptions` for potential refinement if the simulation shows machine-specific bottlenecks.

---

## 3. Failure Probabilities

8 failed instances out of 192 total (global rate 8/192 = 0.0417 ≈ 4.2%).

| Activity | attempts | failures | failure p | error codes |
|---|---:|---:|---:|---|
| /vgr/pick_up_and_transport | 55 | 5 | 0.0909 | 5× HTTP 418 |
| /hbw/store_empty_bucket | 15 | 2 | 0.1333 | 2× HTTP 418 |
| /hbw/unload | 17 | 1 | 0.0588 | 1× HTTP 401 |
| All other 17 activities | 105 | 0 | 0.0 | — |
| **Total** | **192** | **8** | **0.0417** | |

Failed operations are modelled as **retry** (`on_failure: "retry"`): a failed attempt is re-executed as a new instance of the same activity. Per-activity failure probabilities are set where n justifies (≥15 attempts); activities with 0 observed failures get `failure_probability: 0.0`.

---

## 4. hbw Pre-Service (Idle-Wait) Delay

The hbw machines (hbw_1, hbw_2) exhibit a significant **extraneous** (idle-wait) component in their scheduled→start gap: **64.3%** of total hbw wait time occurred while the assigned machine was idle (no higher-priority job running or queued) — i.e. not queue contention but an unexplained delay before service begins.

**Sample stats (idle-wait gaps, n = 12):**

| Statistic | Value (s) |
|---|---:|
| n | 12 |
| mean | 143.6 |
| median | 46.3 |
| p90 | 823.0 |
| max | 823.0 |

The sample is dominated by a single 823 s gap (a_33643 on hbw_1, verified: hbw_1 genuinely idle 15:30:50→15:46:11 with no other instance). The remaining 11 gaps are much smaller (median 46.3 s).

**Modelling note:** This idle-wait delay is recorded as a pre-service delay to be drawn from the empirical sample. The contention (18.1%) and priority (17.6%) shares of hbw waiting are **not** included in this delay — they emerge naturally from the priority-queue resource model. Final distribution fitting is delegated to the distribution-fitting-agent.

---

## 5. Outliers (flagged, kept)

No data-defect removals were applied. The following outliers are genuine variability and are retained:

| Activity | Instance | Value (s) | Context |
|---|---|---:|---|
| /sm/sort | a_32773 (sm_2) | 245.7 | sm_2 busy the entire window; no other instance. Genuine long service. |
| /vgr/pick_up_and_transport | (vgr_1) | 88.4 | Upper tail of a right-skewed distribution (median 42.8 s). |
| /hw/human_review | (hw_1) | 62.25 | Human review time is inherently variable (range 0.44–62.25 s). |

---

## 6. Assumptions

1. **hbw pre-service delay:** 64.3% of hbw scheduled→start wait time is extraneous (machine idle). Modelled as a pre-service delay from the empirical idle-gap sample (n=12, mean 143.6 s, median 46.3 s, p90 823.0 s). Contention and priority shares excluded (emerge from resource model). Final fitting delegated to distribution-fitting-agent.
2. **Machine sensitivity:** Pooled per-activity estimates retained for all dual-machine activities. Clear machine differences noted for /ov/burn, /sm/transport, /wt/pick_up_and_transport (see §2). No per-machine split applied.
3. **Censored cases included:** The 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) are included in service-time estimation (all instances fully observed); excluded only from routing/variant-mix estimation.
4. **Failure handling:** Failed operation → retry as new instance. Per-activity failure probabilities set where n ≥ 15; global rate 4.2% noted for context.
5. **Outliers kept:** No data-defect removals. Long service times are real variability that the simulation must reproduce.
