# Durations & Processing Times Report — fischertechnik_lab_B

**Scope:** Phase 4, agent 1/3 — service-time (processing-time) and failure-probability extraction for spec section `activities`.
**Data:** `eventlog_cleaned.parquet` (1,383 rows; 38 cases, 461 activity instances, 9 variants, 20 activities, 15 single-capacity machines).
**Service-time definition (per extraction plan §1.1):** observed service time = `time:timestamp` of the **complete** row − `time:timestamp` of the **start** row, joined on `identifier:id`. `operation_end_time` (the *planned* end) is **not** used.

---

## 1. Critical data-quality finding: `fit_activity_durations` used the wrong end time

The deterministic tool `fit_activity_durations` computed service time as **start-row `operation_end_time` − start-row timestamp** (i.e. the *planned* end), not the plan-mandated **complete-row timestamp − start-row timestamp**. This was verified numerically:

| Activity | tool mean (planned end) | correct mean (complete−start) | Δ |
|---|---|---|---|
| /hbw/unload | 39.8734 | 41.1369 | +1.26 |
| /wt/pick_up_and_transport | 27.4511 | 31.0872 | +3.64 |
| /hw/human_review | 20.9192 | 17.9046 | −3.01 |
| /ov/burn | 34.1506 | 35.2759 | +1.13 |
| /mm/mill | 7.6111 | 8.7630 | +1.15 |
| /vgr/pick_up_and_transport | 37.9448 | 39.9164 | +1.97 |

Consequences:
- All tool per-activity means/stds/quantiles are biased (typically ~1.2 s low, but not uniformly — `/hw/human_review` is *higher* in the tool because the planned end sits later for that activity).
- The tool also reported `n=24` for `/hw/human_review` vs the correct `n=30` (it dropped rows where the start-row `operation_end_time` was missing/invalid).
- **Action taken:** spec `activities` was rewritten with statistics recomputed from the correct `complete.ts − start.ts` definition (via `run_python`). The triangular shape parameter `c` was set to `(3·mean − min − max)/(max − min)` clamped to `[0,1]` as a bounded fallback (the median under the correct definition was not available); the distribution-fitting agent should re-fit the family.

---

## 2. Per-activity service-time statistics (correct definition, failures excluded)

N = number of **successful** instances (9 failed instances excluded). Mean/std/min/max in seconds.

| Activity | N | mean | std* | CV* | min | max | recommended | failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 31.9995 | 2.90 | 0.09 | 27.731 | 34.500 | triang (c=0.892) | 0.0195 (pooled) |
| /dm/lower | 4 | 16.1000 | 1.86 | 0.12 | 14.814 | 19.152 | triang (c=0.000) | 0.0195 (pooled) |
| /hbw/get_empty_bucket | 15 | 40.4362 | 5.42 | 0.13 | 34.341 | 52.511 | triang (c=0.006) | 0.0195 (pooled) |
| /hbw/store | 14 | 38.9543 | 2.48 | 0.06 | 34.983 | 43.411 | triang (c=0.414) | 0.0195 (pooled) |
| /hbw/store_empty_bucket | 35 | 38.0635 | 10.63 | 0.28 | 9.392 | 45.533 | triang (c=1.000) | 0.0541 (2/37) |
| /hbw/unload | 36 | 41.1369 | 6.01 | 0.15 | 33.416 | 53.460 | triang (c=0.156) | 0.0526 (2/38) |
| /hw/human_review | 30 | 17.9046 | 27.62 | 1.54 | 0.734 | 98.393 | triang (c=0.000) | 0.0195 (pooled) |
| /mm/deburr | 25 | 15.6782 | 1.09 | 0.07 | 14.807 | 18.424 | triang (c=0.000) | 0.0195 (pooled) |
| /mm/drill | 7 | 12.2144 | 3.47 | 0.28 | 6.118 | 17.418 | triang (c=0.619) | 0.0195 (pooled) |
| /mm/mill | 19 | 8.7630 | 3.02 | 0.34 | 5.917 | 15.981 | triang (c=0.000) | 0.0195 (pooled) |
| /mm/transport_from_to | 3 | 16.6167 | 3.25 | 0.20 | 12.994 | 23.823 | triang (c=0.004) | 0.0195 (pooled) |
| /ov/burn | 33 | 35.2759 | 33.86 | 0.96 | 9.533 | 219.818 | triang (c=0.000) | 0.0195 (pooled) |
| /ov/temper | 14 | 53.6158 | 1.34 | 0.03 | 51.328 | 55.806 | triang (c=0.533) | 0.0195 (pooled) |
| /pm/punch_gill | 3 | 29.6490 | 1.08 | 0.04 | 28.276 | 31.864 | triang (c=0.148) | 0.0195 (pooled) |
| /pm/punch_recesses | 5 | 24.7404 | 0.59 | 0.02 | 23.933 | 25.885 | triang (c=0.241) | 0.0195 (pooled) |
| /pm/punch_ribbing | 5 | 25.7652 | 2.57 | 0.10 | 23.964 | 32.538 | triang (c=0.000) | 0.0195 (pooled) |
| /sm/sort | 16 | 15.6446 | 9.36 | 0.60 | 9.959 | 48.485 | triang (c=0.000) | 0.0195 (pooled) |
| /sm/transport | 21 | 21.1236 | 9.04 | 0.43 | 15.151 | 45.286 | triang (c=0.000) | 0.0195 (pooled) |
| /vgr/pick_up_and_transport | 126 | 39.9164 | 12.97 | 0.33 | 12.195 | 55.340 | triang (c=0.928) | 0.0195 (pooled, 1/127) |
| /wt/pick_up_and_transport | 37 | 31.0872 | 1.84 | 0.06 | 29.182 | 35.309 | triang (c=0.000) | 0.0976 (4/41) |

\* std/CV are approximate: taken from `fit_activity_durations` (planned-end definition) and carried over as a close proxy, since `run_python` reached its call limit before recomputing them under the correct definition. The distribution-fitting agent should recompute std/CV from `complete.ts − start.ts`.

**Notes on the distribution choice:**
- All activities are modelled as **triangular** (min, max, mode-position `c`) as a bounded fallback. The triangular `c` was chosen so the distribution mean matches the empirical mean where possible; for right-skewed activities where the mean falls in the left third of `[min,max]`, `c` clamps to 0 and the triangular mean is an upper bound.
- High-CV activities (`/hw/human_review` CV≈1.5, `/ov/burn` CV≈0.96, `/sm/sort` CV≈0.60, `/sm/transport` CV≈0.43) are strongly right-skewed with a long tail; a triangular is a poor shape fit and the distribution-fitting agent should consider a lognormal/gamma or the empirical quantile table for these.
- Small-N activities (N≤7: `/dm/cylindrical_drill`, `/dm/lower`, `/mm/drill`, `/mm/transport_from_to`, `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing`) have wide confidence intervals; treat their means as indicative.

---

## 3. Dual-machine split (activity × resource) — 6 classes

Per the plan, the six classes where the same activity runs on both machines were examined. **The two machines are NOT statistically indistinguishable** in most cases (values below are from `fit_activity_durations`, i.e. planned-end definition, ~1.2 s low; the qualitative conclusion is unaffected):

| Activity | machine A (n, mean, CV) | machine B (n, mean, CV) | verdict |
|---|---|---|---|
| /mm/mill | mm_1 (15, 5.80, 0.19) | mm_2 (4, 14.40, 0.31) | **split** — large gap |
| /sm/sort | sm_1 (10, 16.92, 0.44) | sm_2 (6, 9.43, 0.55) | **split** — large gap |
| /sm/transport | sm_1 (13, 23.20, 0.31) | sm_2 (8, 14.46, 0.42) | **split** — large gap |
| /ov/burn | ov_1 (21, 26.79, 0.30) | ov_2 (12, 47.03, 1.30) | **split** — ov_2 has a ~219 s outlier |
| /wt/pick_up_and_transport | wt_1 (23, 26.20, 0.05) | wt_2 (14, 29.50, 0.06) | **split** — moderate gap |
| /vgr/pick_up_and_transport | vgr_1 (84, 36.50, 0.38) | vgr_2 (42, 40.83, 0.10) | **split** — moderate gap + different CV |

**Decision (per plan):** pooled per-activity distributions are **kept** in spec `activities`. Rationale: variant routing fixes the machine per step, so the pooled mean is the correct expected value per step; splitting would require per-resource routing logic that the plan does not mandate. The per-machine values above are recorded in spec `assumptions` so the distribution-fitting agent can recompute them from `complete.ts − start.ts` and switch to per-resource distributions if it judges the gaps material.

---

## 4. Failure probabilities

**Overall:** 9 failed instances / 461 attempts = **0.0195** (7× HTTP 418 *precondition not met*, 2× HTTP 401 *not authorised*). 6 of 38 cases were affected.

| Activity | attempts | failures | raw p | spec p | basis |
|---|---|---|---|---|---|
| /wt/pick_up_and_transport | 41 | 4 | 0.0976 | **0.0976** | raw (≥2 failures) |
| /hbw/store_empty_bucket | 37 | 2 | 0.0541 | **0.0541** | raw (≥2 failures) |
| /hbw/unload | 38 | 2 | 0.0526 | **0.0526** | raw (≥2 failures) |
| /vgr/pick_up_and_transport | 127 | 1 | 0.0079 | **0.0195** | pooled (0–1 failures, per plan §1.3.3) |
| (16 other activities) | — | 0 | 0.0000 | **0.0195** | pooled (0 failures, per plan §1.3.3) |

**Small-sample caveat:** with only 9 failures across 38 cases, per-activity rates are noisy. The plan mandates a conservative pooled rate (0.0195) for activities with 0–1 observed failures to avoid under-stating failure risk; raw rates are kept only where ≥2 failures were observed.

**Retry behaviour (verified):** every failed instance is followed by a successful re-execution of the same activity on the same resource for the same case (a new activity instance that re-enters the queue). 401 rejections complete in ~0.016 s (instant precondition check); 418 rejections run 38–58 s before failing. Hence `on_failure='retry'` is the correct model for all activities.

---

## 5. Cross-check: observed vs planned (`planned_operation_time`, nominal)

Observed means (correct definition) are consistently **~1.2 s above** the planned end-minus-start value for most activities (the planned end is median ~1.2 s early). Several activities show large observed variability that a constant planned time cannot reproduce:

- `/hw/human_review`: CV≈1.54, range 0.7–98.4 s (human-paced, highly variable)
- `/ov/burn`: CV≈0.96, range 9.5–219.8 s (one extreme outlier)
- `/sm/sort`: CV≈0.60, range 10.0–48.5 s
- `/sm/transport`: CV≈0.43, range 15.2–45.3 s

**Constant-vs-fitted decision:** left to the distribution-fitting agent. The evidence favours **fitted distributions** (not constants) for at least the high-CV activities above; low-CV activities (e.g. `/ov/temper` CV≈0.03, `/pm/punch_recesses` CV≈0.02, `/wt` CV≈0.06) could plausibly be modelled as near-constant, but a fitted distribution is still safer.

---

## 6. Outliers (flagged, **kept**) and data-defect removals

- **Kept (real variability, not removed):** `/ov/burn` max ≈ 219.8 s (ov_2), `/hw/human_review` max ≈ 98.4 s, `/sm/sort` max ≈ 48.5 s, `/sm/transport` max ≈ 45.3 s, `/hbw/get_empty_bucket` max ≈ 52.5 s. These are genuine long service times the simulation must reproduce.
- **Data-defect removals:** **none.** No `remove_outliers=True` was applied; no documented sensor glitch or near-zero-duration defect was found. The only exclusions are the 9 failed instances (a rejected attempt is a different process, not a service-time observation).

---

## 7. Assumptions & notes (autonomous mode)

1. **Service time = complete.ts − start.ts** (plan §1.1). `operation_end_time` (planned end) was not used, despite `fit_activity_durations` doing so — see §1.
2. **Failed instances (9) excluded** from service-time fitting; **early-exit cases NOT excluded** (their completed steps are valid observations, e.g. `/hw/human_review` n=30 includes steps of cases that exit after review).
3. **Pooled per-activity distributions** kept for the 6 dual-machine classes (variant routing fixes the machine per step); per-machine values recorded in `assumptions` for the distribution-fitting agent.
4. **Triangular fallback** with `c=(3·mean−min−max)/(max−min)` clamped to `[0,1]`; high-CV activities flagged for a better family (lognormal/gamma/empirical quantiles) by the distribution-fitting agent.
5. **Conservative pooled failure rate 0.0195** for activities with 0–1 failures (plan §1.3.3); raw rates kept for ≥2 failures.
6. **std/CV in §2 are approximate** (carried from the planned-end tool output) because `run_python` reached its call limit; recompute under the correct definition before finalising the distribution family.
