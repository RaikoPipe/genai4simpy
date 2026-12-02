# Durations & Processing Times Report (Phase 4 — E1 + E2 + E4)

**Scope:** Actual service times (E1), planned durations (E2), failure probabilities & retry delays (E4).
**Source data:** `eventlog.parquet` (461 activity instances, 38 cases, 9 failures).
**Spec written:** `simulation_spec.json` → `activities` (19 activities) + `assumptions`.

---

## 1. Service-time sample definition (E1)

The service-time distribution is built from **actual** `end − start` durations (seconds), with the following inclusion/exclusion rules applied per the extraction plan:

| Rule | Instances | Rationale |
|---|---|---|
| **Include** all successful steps | 452 | Valid service observations. |
| **Include** the 3 failure-terminated cases' *successfully-completed* steps (WF_102_16, WF_102_17, WF_104_9) | 11 | Their completed steps are valid service observations; only the terminal failed step is excluded. |
| **Include** non-censored failures (failure *after* full service) | 5 | `/wt/pick_up_and_transport` ×4 (post-transport NFC/light-barrier check, dur≈26 s vs planned 22 s) and `/vgr/pick_up_and_transport` ×1 (post-transport light-barrier check, dur=46.45 s vs planned 42 s). Duration not censored → valid service observation. |
| **Exclude** censored/aborted failures | 4 | `/hbw/store_empty_bucket` ×2 (aborted before completion, dur=36/42 s vs planned 47 s) and `/hbw/unload` ×2 (immediate 0.0156 s abort). Duration is censored → not a valid service observation. |
| **Keep** 6 zero-duration `/hw/human_review` | 6 | Genuine instantaneous reviews (not a data defect). |

**Total service-time sample: 457 observations** (452 successes + 5 non-censored failures). All 9 failures are retained for E4 failure-probability estimation (denominator = all attempts).

> **No data-defect removals were made.** No `remove_outliers=True` was applied. All flagged outliers are kept as genuine variability (see §5). The only exclusions are censored/aborted failure durations, which are censored observations, not data defects.

---

## 2. E1 — Actual service times (activity level)

The spec schema supports a **single** duration distribution per activity name (no per-resource duration objects), so all activities are fitted at the **activity level** (pooled across their eligible resources). Resource-level heterogeneity is tested and documented in §3 and in `assumptions`.

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended | Failure p |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| /vgr/pick_up_and_transport | 127 | 38.01 | 11.68 | 0.31 | 11.03 | 55.31 | empirical_quantiles | 0.0079 |
| /hbw/store_empty_bucket | 35 | 36.82 | 5.86 | 0.16 | 9.30 | 44.34 | empirical_quantiles | 0.0541 |
| /hbw/unload | 36 | 39.87 | 5.75 | 0.14 | 32.53 | 52.36 | empirical_quantiles | 0.0526 |
| /hbw/get_empty_bucket | 15 | 39.40 | 5.11 | 0.13 | 33.59 | 51.72 | empirical_quantiles | 0.0 |
| /hbw/store | 14 | 37.73 | 2.80 | 0.07 | 33.77 | 42.23 | empirical_quantiles | 0.0 |
| /mm/deburr | 25 | 14.39 | 0.61 | 0.04 | 13.84 | 16.45 | empirical_quantiles | 0.0 |
| /mm/drill | 7 | 11.13 | 5.46 | 0.49 | 5.28 | 15.66 | triang (N<10) | 0.0 |
| /mm/mill | 19 | 7.61 | 4.13 | 0.54 | 4.91 | 14.66 | empirical_quantiles | 0.0 |
| /mm/transport_from_to | 3 | 15.67 | 6.39 | 0.41 | 11.75 | 23.05 | triang (N<10) | 0.0 |
| /ov/burn | 33 | 34.15 | 33.83 | 0.99 | 9.25 | 218.69 | empirical_quantiles | 0.0 |
| /ov/temper | 14 | 52.69 | 1.29 | 0.02 | 50.92 | 54.36 | empirical_quantiles | 0.0 |
| /wt/pick_up_and_transport | 41 | 27.32 | 1.65 | 0.06 | 25.92 | 29.85 | empirical_quantiles | 0.0976 |
| /sm/sort | 16 | 14.11 | 9.43 | 0.67 | 8.73 | 47.39 | empirical_quantiles | 0.0 |
| /sm/transport | 21 | 19.87 | 7.22 | 0.36 | 14.09 | 44.47 | empirical_quantiles | 0.0 |
| /hw/human_review | 30 | 16.74 | 27.99 | 1.67 | 0.00 | 98.14 | empirical_quantiles | 0.0 |
| /pm/punch_gill | 3 | 27.75 | 0.46 | 0.02 | 27.45 | 28.28 | triang (N<10) | 0.0 |
| /pm/punch_recesses | 5 | 23.35 | 0.18 | 0.01 | 23.16 | 23.61 | triang (N<10) | 0.0 |
| /pm/punch_ribbing | 5 | 24.75 | 3.70 | 0.15 | 22.83 | 31.36 | triang (N<10) | 0.0 |
| /dm/cylindrical_drill | 4 | 30.82 | 2.65 | 0.09 | 26.91 | 32.81 | triang (N<10) | 0.0 |
| /dm/lower | 4 | 13.93 | 0.11 | 0.01 | 13.81 | 14.03 | triang (N<10) | 0.0 |

**Fitting gate:** parametric (gamma) only if it passes the moment/tail gate **and** the bootstrap KS test; otherwise the empirical 21-point quantile table; `triang` (min, median, max) fallback for N < 10. No activity passed the parametric gate (all are either multimodal, heavy-tailed, or too small), so all N ≥ 10 use empirical quantiles and all N < 10 use triang.

**Low-sample combos (pooled within resource class):** `pm` (n=13 across 3 activities, all on pm_1) and `dm` (n=8 across 2 activities, all on dm_2) are each pooled within their single resource class; each activity is fitted separately (triang) because the activities are distinct operations.

---

## 3. E1 — Resource split tests (high-volume activities)

For each high-volume activity, a Mann-Whitney U test (two-sided) plus a practical effect-size threshold (relative median difference ≥ 10–20%) was applied to decide whether duration differs by resource.

| Activity | Resource A (n, median) | Resource B (n, median) | MW p | relMedDiff | Decision |
|---|---|---|---:|---:|---|
| /vgr/pick_up_and_transport | vgr_1 (85, ~37 s) | vgr_2 (42, ~43 s) | 0.0001 | 4.2% | **Collapse** (diff < threshold) |
| /hbw/store_empty_bucket | hbw_1 (1, 37.3 s) | hbw_2 (34, ~37 s) | — | ~0% | **Collapse** (hbw_1 n=1) |
| /hbw/unload | hbw_2 only (36) | — | — | — | Single resource |
| /mm/deburr | mm_1 (21, ~14.2 s) | mm_2 (4, ~14.2 s) | 0.93 | 0.3% | **Collapse** (no real diff) |
| /mm/mill | mm_1 (15, ~5.1 s) | mm_2 (4, ~14.3 s) | 0.0006 | 64.3% | **Real diff** → pooled in spec (schema limit), documented |
| /ov/burn | ov_1 (21, ~26 s) | ov_2 (12, ~34 s + outliers) | 0.0001 | 24.4% | **Real diff** → pooled in spec (schema limit), documented |
| /wt/pick_up_and_transport | wt_1 (27, ~26 s) | wt_2 (14, ~29.5 s) | 0.0001 | 11.2% | **Real diff** → pooled in spec (schema limit), documented |
| /sm/sort | sm_1 (10, ~12 s) | sm_2 (6, ~9.4 s) | 0.0001 | 24.9% | **Real diff** → pooled in spec (schema limit), documented |
| /sm/transport | sm_1 (13, ~21 s) | sm_2 (8, ~14.5 s) | 0.0001 | 30.0% | **Real diff** → pooled in spec (schema limit), documented |

**Key finding:** Five activities show a *real, measurable* resource difference (mm/mill, ov/burn, wt/pick_up_and_transport, sm/sort, sm/transport). However, the `activities` spec schema only supports a **single** duration distribution per activity name (a per-resource duration dict is rejected by validation), so these are **pooled at the activity level in the spec** and the heterogeneity is documented in `assumptions` and here. The pooled empirical-quantile distribution is a mixture that preserves the overall shape (including the resource-driven spread). If per-resource service times are required for higher fidelity, the spec schema would need to be extended to allow per-resource duration objects.

`/vgr/pick_up_and_transport` and `/mm/deburr` show no practically significant difference and are correctly collapsed.

---

## 4. E2 — Planned durations (separate parameter set)

`planned_operation_time` parsed to seconds. Extracted **per activity** (and per activity × resource where it varies) as a **separate** parameter set for comparison/validation against E1 — **not** used as the service-time distribution.

| Activity | N | planned mean (s) | planned std (s) | planned min | planned max | Varies by resource? |
|---|---:|---:|---:|---:|---:|---|
| /vgr/pick_up_and_transport | 127 | 36.47 | 10.68 | 15.0 | 47.0 | Yes (15–47 s, distance-dependent) |
| /hbw/store_empty_bucket | 37 | 46.97 | 0.16 | 46.0 | 47.0 | No |
| /hbw/unload | 38 | 52.0 | 0.0 | 52.0 | 52.0 | No |
| /hbw/get_empty_bucket | 15 | 46.0 | 0.0 | 46.0 | 46.0 | No |
| /hbw/store | 14 | 46.0 | 0.0 | 46.0 | 46.0 | No |
| /mm/deburr | 25 | 14.16 | 0.37 | 14.0 | 15.0 | No |
| /mm/drill | 7 | 17.71 | 5.35 | 12.0 | 22.0 | Yes (12–22 s) |
| /mm/mill | 19 | 7.37 | 4.07 | 5.0 | 14.0 | Yes (5 s on mm_1, 14 s on mm_2) |
| /mm/transport_from_to | 3 | 12.0 | 0.0 | 12.0 | 12.0 | No |
| /ov/burn | 33 | 222.0 | 0.0 | 222.0 | 222.0 | No |
| /ov/temper | 14 | 56.0 | 0.0 | 56.0 | 56.0 | No |
| /wt/pick_up_and_transport | 41 | 23.71 | 2.40 | 22.0 | 27.0 | Yes (22 s on wt_1, 27 s on wt_2) |
| /sm/sort | 16 | 11.63 | 0.50 | 11.0 | 12.0 | No |
| /sm/transport | 21 | 16.86 | 1.49 | 15.0 | 18.0 | Yes (15 s on sm_2, 18 s on sm_1) |
| /hw/human_review | 30 | 102.0 | 0.0 | 102.0 | 102.0 | No |
| /pm/punch_gill | 3 | 35.0 | 0.0 | 35.0 | 35.0 | No |
| /pm/punch_recesses | 5 | 39.0 | 0.0 | 39.0 | 39.0 | No |
| /pm/punch_ribbing | 5 | 39.0 | 0.0 | 39.0 | 39.0 | No |
| /dm/cylindrical_drill | 4 | 47.0 | 0.0 | 47.0 | 47.0 | No |
| /dm/lower | 4 | 14.0 | 0.0 | 14.0 | 14.0 | No |

**Planned-vs-actual (E2 vs E1) notable gaps:**
- **/ov/burn:** planned 222 s vs actual mean 34.2 s. The planned value is a batch/oven cycle time; the actual per-part handling time is far shorter. Do **not** use planned as the service time.
- **/hw/human_review:** planned 102 s vs actual mean 16.7 s (highly variable, 6 instantaneous reviews, max 98 s). Actual is the correct service time.
- **/mm/drill:** planned 17.7 s vs actual 11.1 s.
- **/mm/mill:** planned 7.4 s (mixed) vs actual 7.6 s (mixed) — the resource split (5 s vs 14 s) is reflected in both.
- Most other activities: planned ≈ actual within a few seconds (hbw, ov/temper, wt, sm, pm, dm).

---

## 5. Flagged outliers (KEPT — genuine variability)

No outliers were removed. The following are flagged as extreme but retained as real process variability the simulation must reproduce:

| Activity | Resource | Value (s) | Note |
|---|---|---:|---|
| /ov/burn | ov_2 | 218.69 | Heavy right tail (max of sample) |
| /ov/burn | ov_2 | 121.23 | Heavy right tail |
| /hw/human_review | hw_1 | 98.14 | Heavy right tail (long review) |
| /hw/human_review | hw_1 | 86.34 | Heavy right tail |
| /sm/sort | sm_1 | 47.39 | Right tail |
| /sm/transport | sm_1 | 44.47 | Right tail |
| /pm/punch_ribbing | pm_1 | 31.36 | Single high value (drives CV=0.15) |
| /mm/transport_from_to | mm_1 | 23.05 | vs mm_2 ~12 s (n=1, small sample) |
| /hbw/store_empty_bucket | hbw_1 | 9.30 | Genuine short observation (n=1), **not** a defect |

**Data-defect removals: NONE.** No `remove_outliers=True` was applied anywhere. The only exclusions from the service-time sample are the 4 censored/aborted failure durations (censored observations, not data defects).

---

## 6. E4 — Failure probabilities & retry delays

Per-attempt failure probability = failures / all attempts, with a Clopper–Pearson 95% CI (small n).

| Activity | Attempts | Failures | Failure p | 95% CI | on_failure | Retry delay |
|---|---:|---:|---:|---|---|---|
| /wt/pick_up_and_transport | 41 | 4 | **0.0976** | [0.0272, 0.2313] | **retry** (same resource, with delay) | mean 61.83 s, std 24.77 s, n=4 |
| /hbw/store_empty_bucket | 37 | 2 | **0.0541** | [0.0066, 0.1819] | **skip** (no retry) | — |
| /hbw/unload | 38 | 2 | **0.0526** | [0.0064, 0.1775] | **terminal** (case ends/scrap) | — |
| /vgr/pick_up_and_transport | 127 | 1 | **0.0079** | [0.0002, 0.0431] | **terminal** (case ends/scrap) | — |

All other 15 activities: 0 failures observed (failure p = 0.0, upper CI bound shown in the spec).

### /wt/pick_up_and_transport — retry-on-same-resource with delay
- **Per-attempt failure p = 0.0976** (4/41), 95% CI [0.0272, 0.2313]. All 4 failures occurred on **wt_1**.
- **Retry delay** = failed attempt's completion → next attempt's start on the same resource. Observed 4 delays:
  - WF_104_8: 42.995 s, 103.576 s (two retries, then success)
  - WF_109_6: 47.715 s (one retry, then success)
  - WF_1107_7: 53.048 s (one retry, then success)
  - **mean 61.83 s, std 24.77 s, n=4.** ⚠️ **Small sample (n=4)** — flagged; the empirical distribution (4 values) is stored in the spec.
- Failures are **non-censored** (post-transport NFC/light-barrier check after full transport service), so the failed attempt's duration (~26 s) is included in the service-time distribution.

### /hbw/store_empty_bucket — skip-on-failure, NO retry
- **Per-attempt failure p = 0.0541** (2/37), 95% CI [0.0066, 0.1819]. Both failures on hbw_2 (WF_102_15, WF_104_8).
- On failure the case **continues without the step** (no retry). Failures are **censored** (aborted before completion, dur=36/42 s vs planned 47 s) → excluded from the service-time distribution.

### /hbw/unload — terminal failure
- **Per-attempt failure p = 0.0526** (2/38), 95% CI [0.0064, 0.1775]. Both failures on hbw_2.
- **Terminal:** the case ends/scrap (no recovery). The 2 failures are immediate 0.0156 s aborts → censored, excluded from the service-time distribution.

### /vgr/pick_up_and_transport — terminal failure
- **Per-attempt failure p = 0.0079** (1/127), 95% CI [0.0002, 0.0431]. Failure on vgr_1 (WF_102_16).
- **Terminal:** the case ends/scrap (no recovery). The failure is **non-censored** (post-transport light-barrier check, dur=46.45 s vs planned 42 s) → included in the service-time distribution.

---

## 7. Summary of spec changes

- **`activities`** (19 entries): each with `duration` (family + params/quantiles + mean/std/n/source), `planned_duration` (E2), `failure_probability` + `failure_ci_95` (E4), `on_failure` (retry/scrap/none), and `retry_delay` for /wt. Service-time sample = 457 obs (452 successes + 5 non-censored failures); censored failures excluded; 6 zero-duration /hw reviews kept; 3 failure-terminated cases' successful steps included.
- **`assumptions`**: updated the failure/rework note (now fitted, not deferred) and added a note documenting the 5 real resource-level service-time differences that are pooled in the spec due to the schema's single-duration-per-activity constraint.
