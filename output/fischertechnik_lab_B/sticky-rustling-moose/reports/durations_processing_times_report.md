# Durations & Processing Times Report (Phase 4 — T1 / T2 / T4)

**Source of all numbers:** `fit_activity_durations` (confirmed log schema, queueing excluded by design); T2/T4 computed directly from the cleaned lifecycle log (`run_python`, `eventlog_cleaned.parquet`).
**Duration definition (T1):** service time = `operation_end_time − time:timestamp` on `start` rows only, i.e. the busy/service portion of each activity instance (queueing time excluded). All distributions below are fitted on **successful instances only** (duration > 0); failed attempts are reported separately and never pooled into the service-time distributions.

---

## 1. Grouping decision (T1) — activity × resource → activity level

Per the extraction plan, an activity on ≥2 resources of the same class is split into per-resource distributions **only if** the resource difference is (a) statistically distinguishable **and** (b) ≥10% in median. Low-sample combos (n < 15) are pooled within the resource class.

**Result: every activity collapses to the activity level — no resource splits.**

- The **only** activity with *both* resource combos at n ≥ 15 is `/vgr/pick_up_and_transport` (vgr_1 n=84, vgr_2 n=42). Its median difference is (43.32 − 41.59) / 41.59 ≈ **4.1% < 10%**, so it **fails the split test** and is pooled to the activity level.
- Every other multi-resource activity has at least one combo with n < 15 and is therefore pooled within class per the low-sample rule:
  - `/wt/pick_up_and_transport`: wt_1 n=23, **wt_2 n=14** (<15) → pooled
  - `/ov/burn`: ov_1 n=21, **ov_2 n=12** (<15) → pooled
  - `/mm/deburr`: mm_1 n=21, **mm_2 n=4** (<15) → pooled
  - `/mm/mill`: mm_1 n=15, **mm_2 n=4** (<15) → pooled
  - `/mm/transport_from_to`: mm_1 n=2, **mm_2 n=1** (<15) → pooled
  - `/sm/sort`, `/sm/transport`: sm_1 / sm_2 both <15 → pooled
  - `/hbw/store_empty_bucket`: **hbw_1 n=1**, hbw_2 n=34 → pooled
- **Single-resource small classes** stay at activity level with a small-sample flag:
  - `pm_1` (n=13 total across 3 activities) — small-sample flag
  - `dm_2` (n=8 total across 2 activities) — small-sample flag; class-level pooled fallback reported in §5.

Because all groups collapse to the activity level, the activity-level fits in §2 **are** the pooled-within-class results.

---

## 2. Service-time distributions (T1) — successful instances only

| Activity | N (succ) | mean (s) | std (s) | CV | min (s) | max (s) | Recommended | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 30.8172 | 2.6529 | 0.0861 | 26.907 | 32.814 | triang (fallback) | 0.0 |
| /dm/lower | 4 | 13.9337 | 0.1061 | 0.0076 | 13.814 | 14.029 | triang (fallback) | 0.0 |
| /hbw/get_empty_bucket | 15 | 39.4026 | 5.1100 | 0.1297 | 33.594 | 51.719 | empirical_quantiles | 0.0 |
| /hbw/store | 14 | 37.7296 | 2.7976 | 0.0741 | 33.768 | 42.229 | empirical_quantiles | 0.0 |
| /hbw/store_empty_bucket | 35 | 36.8164 | 5.8628 | 0.1592 | 9.298 | 44.344 | empirical_quantiles | 0.0541 |
| /hbw/unload | 36 | 39.8734 | 5.7461 | 0.1441 | 32.531 | 52.357 | triang | 0.0526 |
| /hw/human_review | 24 | 20.9192 | 29.9365 | 1.4311 | 0.109 | 98.143 | empirical_quantiles | 0.0 |
| /mm/deburr | 25 | 14.3934 | 0.6101 | 0.0424 | 13.843 | 16.450 | empirical_quantiles | 0.0 |
| /mm/drill | 7 | 11.1264 | 5.4634 | 0.4910 | 5.281 | 15.657 | triang (fallback) | 0.0 |
| /mm/mill | 19 | 7.6111 | 4.1345 | 0.5432 | 4.906 | 14.656 | empirical_quantiles | 0.0 |
| /mm/transport_from_to | 3 | 15.6717 | 6.3906 | 0.4078 | 11.751 | 23.046 | triang (fallback) | 0.0 |
| /ov/burn | 33 | 34.1506 | 33.8311 | 0.9906 | 9.250 | 218.688 | weibull_min | 0.0 |
| /ov/temper | 14 | 52.6866 | 1.2846 | 0.0244 | 50.921 | 54.359 | empirical_quantiles | 0.0 |
| /pm/punch_gill | 3 | 27.7503 | 0.4632 | 0.0167 | 27.453 | 28.284 | triang (fallback) | 0.0 |
| /pm/punch_recesses | 5 | 23.3470 | 0.1832 | 0.0078 | 23.157 | 23.609 | triang (fallback) | 0.0 |
| /pm/punch_ribbing | 5 | 24.7464 | 3.7033 | 0.1496 | 22.828 | 31.360 | triang (fallback) | 0.0 |
| /sm/sort | 16 | 14.1144 | 9.4265 | 0.6679 | 8.728 | 47.391 | empirical_quantiles | 0.0 |
| /sm/transport | 21 | 19.8682 | 7.2148 | 0.3631 | 14.093 | 44.468 | empirical_quantiles | 0.0 |
| /vgr/pick_up_and_transport | 126 | 37.9448 | 11.7012 | 0.3084 | 11.030 | 55.312 | empirical_quantiles | 0.0079 |
| /wt/pick_up_and_transport | 37 | 27.4511 | 1.6864 | 0.0614 | 25.917 | 29.852 | empirical_quantiles | 0.0976 |

**Total successful instances used for fitting: 446.** (30 successful `/hw/human_review` starts exist; 6 of them have zero duration — start timestamp == end timestamp, i.e. the green button was already pressed — and are excluded from the fit set, giving n=24.)

### Distribution-selection notes (fitting gate: moment/tail + bootstrap KS)
- **Parametric (passed the gate):** `/hbw/unload` → `triang` (KS p=0.48, bootstrap B=99); `/ov/burn` → `weibull_min` (KS p=0.48, bootstrap B=99). These are the only two activities where a parametric fit survived the moment/tail gate **and** the bootstrap KS test.
- **Empirical quantile table (fallback):** used where no parametric fit passed the gate (e.g. `/vgr`, `/wt`, `/hbw/store_empty_bucket`, `/hw/human_review`, `/sm/*`, `/mm/deburr`, `/mm/mill`, `/hbw/get_empty_bucket`, `/hbw/store`, `/ov/temper`). The table is the sample's own CDF (inverse-CDF sampling), so it preserves the observed mean, spread and range.
- **Triangular (min, median, max) fallback:** used only for N < 10 where even a quantile table is not trustworthy (`/dm/*`, `/mm/drill`, `/mm/transport_from_to`, `/pm/*`).

### Flagged outliers (KEPT — not removed)
Long service times are real variability the simulation must reproduce; none were removed (no documented data defect). Notable high-variability / tail-heavy activities:
- `/ov/burn`: max 218.688 s vs median 28.377 s (CV 0.99) — large tail, kept.
- `/hw/human_review`: max 98.143 s vs median 5.634 s (CV 1.43) — highly variable human task, kept.
- `/hbw/store_empty_bucket`: min 9.298 s is a low outlier vs median 37.295 s — kept (drives the empirical-quantile fallback).
- `/sm/sort`: max 47.391 s vs median 10.797 s (CV 0.67) — kept.

**No data-defect removals were performed** (`remove_outliers` was never set to True).

---

## 3. Failure / rework (T4)

Failure probability per activity = failures / total attempts (retries count as attempts). Values below are from `fit_activity_durations` (authoritative, confirmed schema).

| Activity | Attempts | Failures | Failure p | on_failure |
|---|---|---|---|---|
| /wt/pick_up_and_transport | 41 | 4 | **0.0976** | retry |
| /hbw/store_empty_bucket | 37 | 2 | **0.0541** | retry |
| /hbw/unload | 38 | 2 | **0.0526** | retry |
| /vgr/pick_up_and_transport | 127 | 1 | **0.0079** | retry |
| all other activities | — | 0 | 0.0 | retry |

**Total failures observed: 9.**

> **⚠ Discrepancy vs. the extraction-plan "observed" counts.** The plan text lists 6× `/wt`, 2× `/hbw/store_empty_bucket`, 1× `/vgr`, 1× `/hbw/unload` (= 10). The authoritative `fit_activity_durations` count (confirmed schema, failure rows on the `complete` transition) is **4× `/wt`, 2× `/hbw/store_empty_bucket`, 2× `/hbw/unload`, 1× `/vgr` (= 9)**. The fit-tool numbers are used in the spec (confirmed decision).

- **`/hbw/store_empty_bucket` (2 failures):** reported as count only (n=2); no separate fitted probability beyond the 0.0541 above.
- **Failed-attempt durations:** the 9 failed attempts are kept in a separate failed-attempt set and are **not** pooled into the success distributions (confirmed decision).

### 3.1 Retry-delay distribution — `/wt/pick_up_and_transport` (T4)

Retry delay = retry `start` timestamp − failure `complete` timestamp, per case + resource. All 4 `/wt` failures occurred on **wt_1** (wt_2 had zero failures), so the per-resource split is trivial: the whole sample is wt_1.

| # | Case | Resource | Failure complete | Retry start | Delay (s) |
|---|---|---|---|---|---|
| 1 | WF_104_8 (attempt 1) | wt_1 | 15:53:17.516 | 15:53:29.433 | **11.917** |
| 2 | WF_104_8 (attempt 2) | wt_1 | 15:54:27.283 | 15:55:39.038 | **71.755** |
| 3 | WF_109_6 | wt_1 | 16:24:15.519 | 16:24:31.341 | **15.822** |
| 4 | WF_1107_7 | wt_1 | 16:37:33.469 | 16:37:54.701 | **21.232** |

Every failure was followed by an immediate retry on the same resource (4/4 retried; the retry chain for WF_104_8 is fail → 11.9 s → fail → 71.8 s → success).

**Statistics (n=4, low confidence):** mean **30.18 s**, median **18.53 s**, min 11.92 s, max 71.76 s, std 27.98 s.

**Recommended model:** triangular (min, median, max) = (11.917, 18.527, 71.755) s — the N<10 fallback, same rule as §2. A parametric fit is not defensible at n=4. The 71.755 s outlier is **kept**: during that gap wt_1 performed no other work (verified in the log), so it is an unexplained resource-side delay (e.g. manual reset / light-barrier re-check), i.e. real variability, not a data defect.

**Spec:** a `retry_delay` parameter (triang, n=4, source documented) was added to the `/wt/pick_up_and_transport` entry in spec `activities`. No other activity has observed retried failures, so no other entry receives a retry-delay parameter (their `on_failure: "retry"` implies an immediate retry with no fitted delay).

---

## 4. Planned durations (T2) — planned-vs-actual comparison

`planned_operation_time` (timedelta string on every `start` row, parsed to seconds) is compared against the actual service time (`operation_end_time − time:timestamp` on `start` rows) per activity, using the **same grouping/pooling rules as T1** (all activities pooled to the activity level, §1) and the **same fit set** (successful instances with duration > 0, so n matches §2). Planned values are nearly constant per activity (planned std = 0 for 13 of 20 activities; the rest vary only over a few seconds), so the "planned spread" is essentially a fixed nominal value.

| Activity | N | Planned mean (s) | Planned median (s) | Actual mean (s) | Actual median (s) | Ratio mean | Ratio median | Bias (s) | Bias % |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 47.000 | 47.000 | 30.8172 | 31.7740 | 0.6557 | 0.6760 | −16.1828 | −34.43% |
| /dm/lower | 4 | 14.000 | 14.000 | 13.9338 | 13.9460 | 0.9953 | 0.9961 | −0.0663 | −0.47% |
| /hbw/get_empty_bucket | 15 | 46.000 | 46.000 | 39.4026 | 37.2500 | 0.8566 | 0.8098 | −6.5974 | −14.34% |
| /hbw/store | 14 | 46.000 | 46.000 | 37.7296 | 37.2040 | 0.8202 | 0.8088 | −8.2704 | −17.98% |
| /hbw/store_empty_bucket | 35 | 46.973 | 47.000 | 36.8164 | 37.2950 | 0.7838 | 0.7935 | −10.1566 | −21.62% |
| /hbw/unload | 36 | 52.000 | 52.000 | 39.8734 | 38.3820 | 0.7668 | 0.7381 | −12.1266 | −23.32% |
| /hw/human_review | 24 | 102.000 | 102.000 | 20.9192 | 5.6335 | 0.2051 | 0.0552 | −81.0808 | −79.49% |
| /mm/deburr | 25 | 14.160 | 14.000 | 14.3934 | 14.2330 | 1.0165 | 1.0166 | +0.2334 | +1.65% |
| /mm/drill | 7 | 17.714 | 22.000 | 11.1264 | 15.4330 | 0.6281 | 0.7015 | −6.5879 | −37.19% |
| /mm/mill | 19 | 7.368 | 5.000 | 7.6111 | 5.2820 | 1.0329 | 1.0564 | +0.2426 | +3.29% |
| /mm/transport_from_to | 3 | 12.000 | 12.000 | 15.6717 | 12.2180 | 1.3060 | 1.0182 | +3.6717 | +30.60% |
| /ov/burn | 33 | 222.000 | 222.000 | 34.1506 | 28.3770 | 0.1538 | 0.1278 | −187.8494 | −84.62% |
| /ov/temper | 14 | 56.000 | 56.000 | 52.6866 | 52.4065 | 0.9408 | 0.9358 | −3.3134 | −5.92% |
| /pm/punch_gill | 3 | 35.000 | 35.000 | 27.7503 | 27.5140 | 0.7929 | 0.7861 | −7.2497 | −20.71% |
| /pm/punch_recesses | 5 | 39.000 | 39.000 | 23.3470 | 23.3750 | 0.5986 | 0.5994 | −15.6530 | −40.14% |
| /pm/punch_ribbing | 5 | 39.000 | 39.000 | 24.7464 | 23.1860 | 0.6345 | 0.5945 | −14.2536 | −36.55% |
| /sm/sort | 16 | 11.625 | 12.000 | 14.1144 | 10.7970 | 1.2141 | 0.8998 | +2.4894 | +21.41% |
| /sm/transport | 21 | 16.857 | 18.000 | 19.8682 | 18.9060 | 1.1786 | 1.0503 | +3.0110 | +17.86% |
| /vgr/pick_up_and_transport | 126 | 36.472 | 40.000 | 37.9448 | 42.9770 | 1.0404 | 1.0744 | +1.4723 | +4.04% |
| /wt/pick_up_and_transport | 37 | 23.707 | 22.000 | 27.4511 | 26.1420 | 1.1579 | 1.1883 | +3.7438 | +15.79% |

**Findings (planned set is for validation only — the spec uses the actual-duration fits from §2):**
- **Well calibrated (|bias| ≤ ~6%):** `/dm/lower` (−0.5%), `/mm/deburr` (+1.7%), `/mm/mill` (+3.3%), `/vgr/pick_up_and_transport` (+4.0%), `/ov/temper` (−5.9%).
- **Plan systematically optimistic (actual > planned, +15…+31%):** `/wt/pick_up_and_transport` (+15.8%), `/sm/transport` (+17.9%), `/sm/sort` (+21.4%), `/mm/transport_from_to` (+30.6%, n=3).
- **Plan systematically pessimistic (actual < planned, −14…−40%):** `/hbw/get_empty_bucket` (−14.3%), `/hbw/store` (−18.0%), `/pm/punch_gill` (−20.7%), `/hbw/store_empty_bucket` (−21.6%), `/hbw/unload` (−23.3%), `/dm/cylindrical_drill` (−34.4%), `/pm/punch_ribbing` (−36.6%), `/mm/drill` (−37.2%), `/pm/punch_recesses` (−40.1%).
- **Plan grossly off (nominal/upper-bound values, not expected durations):** `/ov/burn` (planned 222 s vs actual mean 34.2 s, −84.6%) and `/hw/human_review` (planned 102 s vs actual mean 20.9 s / median 5.6 s, −79.5%). These two planned values should not be used as duration estimates; the fitted distributions in §2 are the correct model inputs.
- **Spread:** where the plan has any variability at all (e.g. `/vgr` planned 15–47 s, `/wt` 22–27 s), the actual spread is of similar magnitude (actual/planned std ratio ≈ 0.7–1.1 for `/wt`, `/vgr`, `/mm/deburr`, `/mm/mill`); for the constant-plan activities the actual CVs in §2 are the only spread information.

---

## 5. Small-sample classes & dm class-level pooled fallback

- **`pm_1` (n=13):** 3 activities, each n=3–5. Kept at activity level with a small-sample flag; each uses a triangular (min, median, max) fallback.
- **`dm_2` (n=8):** 2 activities, each n=4. Kept at activity level with a small-sample flag.
  - **Class-level pooled fallback (dm, n=8):** combining `/dm/cylindrical_drill` (4, mean 30.82 s) and `/dm/lower` (4, mean 13.93 s) gives a pooled mean ≈ **22.38 s**. **This pooled estimate is NOT recommended for use** — the two dm activities have very different service times (drill ≈ 31 s vs lower ≈ 14 s), so pooling produces a bimodal, non-physical distribution. It is reported only as the requested fallback; the per-activity triangular distributions in §2 should be used.

---

## 6. Limitations / follow-ups

1. **Retry-delay fit is low-confidence (n=4):** all 4 `/wt` failures are on wt_1; the triangular (11.917, 18.527, 71.755) s is a fallback, not a validated parametric fit. More failure observations would be needed to fit a proper distribution.
2. **Failed-attempt duration set:** the 9 failed attempts are kept separate from the success distributions (confirmed decision) and are not tabulated here; their durations were never pooled into any fit.
3. **T2 planned values are nominal:** 13 of 20 activities have a single constant planned time; the planned set validates the actual fits but is not itself a model input.

---

## 7. Spec written

The `activities` spec section (20 activities) was written via `draft_activities_spec`: one entry per activity with eligible resources, the gated service-time distribution (parametric only where it passed moment/tail + bootstrap KS, else empirical quantiles, else triangular for N<10), the failure probability, and `on_failure: "retry"`. Censored cases (`initial_state.excluded_from_estimation`) are excluded. All numbers are copied verbatim from `fit_activity_durations` with `source` and `n` set on every distribution.

**Follow-up patch (this update):** a `retry_delay` parameter (triang (11.917, 18.527, 71.755) s, mean 30.1816 s, n=4, source documented) was added to the `/wt/pick_up_and_transport` entry via `write_spec_section(merge=True)`. No other activity has observed retried failures.
