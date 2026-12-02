# Distribution Fitting Report — fischertechnik_lab_A (luminous-cordial-zebra)

**Phase 4, task E5 — distribution review & finalisation.**
Data: `work_files/eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases, 9 variants, 20 activities, 15 resources; window T = 3183.2 s).
Inputs: durations report (E1), inter-arrival report (E2), quantities report (E3), extraction plan (binding strategy).

## 1. Gate (restated)

A parametric family is used **only if all** hold: N ≥ 30; theoretical mean within 15 % and std within 25 % of the empirical moments; p99 ≤ 2 × observed max; and the parametric-bootstrap KS test (Lilliefors-type — parameters re-estimated in every bootstrap sample) does not reject at 5 %. Otherwise the bounded empirical fallback is used: the empirical quantile table (inverse-CDF sampling), or triangular(min, median, max) for N < 10, or constant for N = 1. No distribution is replaced by its mean; variability is preserved.

**Result: no parametric distribution passed the gate for any group.**
- 19 of 20 activity groups have N < 30 → parametric fits not trusted by construction.
- `/vgr/pick_up_and_transport` (N = 50) is the only group where the full gate was evaluated: norm, lognorm and gamma all **failed the bootstrap KS test (p = 0.01)** → empirical quantile table.
- All fallbacks in the spec are therefore the correct gate outcome; no rejected parametric fit was substituted, and no fallback was replaced by a mean.

## 2. Service times — per-activity summary (184 success samples, seconds)

Duration = `operation_end_time − time:timestamp` on the `start` row only; successful attempts only (8 failed attempts excluded, see §5); same-class machine pairs pooled (identical hardware); no cross-activity pooling.

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill ⚠️ | 2 | triang(c=0.5, loc=21.969, scale=4.046) | 23.992 | 23.992 | 2.861 | 0.826 | n/a (n<30) | fallback (n<10) |
| /dm/lower ⚠️ | 2 | triang(c=0.5, loc=13.875, scale=0.266) | 14.008 | 14.008 | 0.188 | 0.054 | n/a (n<30) | fallback (n<10) |
| /hbw/get_empty_bucket | 11 | empirical_quantiles (21-pt table) | 37.062 | 37.062 | 5.038 | 5.038 | n/a (n<30) | fallback (quantiles) |
| /hbw/store ⚠️ | 3 | triang(c=0.30222, loc=34.641, scale=7.703) | 37.985 | 37.985 | 3.951 | 1.613 | n/a (n<30) | fallback (n<10) |
| /hbw/store_empty_bucket | 13 | empirical_quantiles (21-pt table) | 39.429 | 39.429 | 3.852 | 3.852 | n/a (n<30) | fallback (quantiles) |
| /hbw/unload | 16 | empirical_quantiles (21-pt table) | 39.292 | 39.292 | 5.798 | 5.798 | n/a (n<30) | fallback (quantiles) |
| /hw/human_review | 14 | empirical_quantiles (21-pt table) | 13.996 | 13.996 | 19.210 | 19.210 | n/a (n<30) | fallback (quantiles) |
| /mm/deburr ⚠️ | 9 | triang(c=0.35964, loc=14.046, scale=1.001) | 14.463 | 14.500 | 0.361 | 0.207 | n/a (n<30) | fallback (n<10) |
| /mm/drill ⚠️ | 4 | triang(c=0.672512, loc=5.281, scale=15.625) | 14.441 | 13.992 | 6.570 | 3.252 | n/a (n<30) | fallback (n<10) |
| /mm/mill ⚠️ | 6 | triang(c=0.005911, loc=5.047, scale=9.39) | 6.672 | 8.196 | 3.805 | 2.207 | n/a (n<30) | fallback (n<10) |
| /mm/transport_from_to ⚠️ | 2 | triang(c=0.5, loc=12.594, scale=0.547) | 12.868 | 12.867 | 0.387 | 0.112 | n/a (n<30) | fallback (n<10) |
| /ov/burn | 13 | empirical_quantiles (21-pt table) | 30.145 | 30.145 | 6.665 | 6.665 | n/a (n<30) | fallback (quantiles) |
| /ov/temper ⚠️ | 5 | triang(c=0.592357, loc=51.453, scale=0.157) | 51.537 | 51.536 | 0.056 | 0.032 | n/a (n<30) | fallback (n<10) |
| /pm/punch_gill ⚠️ | 1 | constant(27.484) | 27.484 | 27.484 | — | 0.0 | n/a (n=1) | fallback (constant) |
| /pm/punch_recesses ⚠️ | 2 | triang(c=0.5, loc=23.453, scale=0.375) | 23.641 | 23.640 | 0.265 | 0.077 | n/a (n<30) | fallback (n<10) |
| /pm/punch_ribbing ⚠️ | 2 | triang(c=0.5, loc=23.562, scale=7.657) | 27.391 | 27.391 | 5.414 | 1.563 | n/a (n<30) | fallback (n<10) |
| /sm/sort ⚠️ | 6 | triang(c=0.015929, loc=8.36, scale=237.34) | 50.146 | 88.734 | 95.827 | 55.501 | n/a (n<30) | fallback (n<10) |
| /sm/transport ⚠️ | 9 | triang(c=0.537006, loc=14.39, scale=7.188) | 17.523 | 18.073 | 3.011 | 1.469 | n/a (n<30) | fallback (n<10) |
| /vgr/pick_up_and_transport | 50 | empirical_quantiles (21-pt table) | 41.965 | 41.965 | 12.795 | 12.795 | 0.01 (norm/lognorm/gamma) | **gate failed → fallback** |
| /wt/pick_up_and_transport | 14 | empirical_quantiles (21-pt table) | 27.377 | 27.377 | 1.546 | 1.546 | n/a (n<30) | fallback (quantiles) |

⚠️ = low-confidence flag (n ≤ 2 after pooling, or n < 10 with poor moment match).

Notes:
- `empirical_quantiles` reproduces the sample mean, std and range exactly (the table is the sample's own CDF; no in-sample KS test is meaningful).
- `triang` = triangular(min, median, max) bounded fallback. Its theoretical moments are approximate: worst mean deviations are /sm/sort (+77 %, driven by the 245.7 s outlier) and /mm/mill (+22.8 %); std is systematically under-estimated (triangular shape on 2–9 points). The spec `mean` field carries the **empirical** mean in all cases.
- **/sm/sort** (n = 6, CV 1.91): the single 245.7 s sort dominates the spread. Kept (real variability, no data defect). The triangular fallback overstates the mean (88.7 vs 50.1 s) — flagged; if the outlier is ever judged a defect, refit.
- **/ov/temper** (n = 5, CV 0.001): near-constant process; Tukey fence flags are a degenerate-IQR artefact. Triangular fallback is effectively constant.
- **/vgr/pick_up_and_transport**: single pooled distribution across vgr_1 + vgr_2 (identical hardware, per binding rule). **Flagged for revisit at the modeling stage** — transport time may depend on route length (start/end positions); pooling is a deliberate simplification.

### Candidate ranking (parametric, all invalid — shown for transparency)

Best AIC candidates per group (all failed the moment/tail gate or bootstrap KS; none recommended):

| Activity | Best candidate (AIC) | Why invalid |
|---|---|---|
| /hbw/get_empty_bucket | lognorm (55.24) | degenerate params (moment rel. err. ~1e19) |
| /hbw/store_empty_bucket | uniform (69.09) | n<30; std rel. err. 8.4 % but gate requires n≥30 |
| /hbw/unload | weibull_min (86.24) | n<30; std rel. err. 96 % |
| /hw/human_review | gamma (80.24) | n<30 |
| /ov/burn | lognorm (74.90) | degenerate params |
| /wt/pick_up_and_transport | weibull_min (16.18) | n<30; std rel. err. 184 % |
| /vgr/pick_up_and_transport | norm (399.79) | bootstrap KS p = 0.01 (rejected); lognorm 400.18, gamma 400.33 also rejected |

## 3. Arrival process (two-phase, per binding rule E2)

Model: `two_regime_bursts`. The mixed mean IAT (134.249 s, n = 17, CV 1.81) is a mixture of two regimes and is **not** used as a model parameter. All 18 cases retained (incl. the 4 incomplete cases, per binding rule).

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size ⚠️ | 7 | categorical {1: 0.4286, 2: 0.2857, 3: 0.1429, 8: 0.1429} | 2.571 | 2.571 | — | — | n/a (categorical) | empirical (n<30) |
| intra_burst_iat ⚠️ | 11 | empirical_quantiles (21-pt table) | 1.589 | 1.589 | 1.440 | 1.440 | n/a (n<30) | fallback (quantiles) |
| inter_burst_gap ⚠️ | 6 | triang(c=0.291535, loc=93.406, scale=706.550) | 377.458 | 397.584 | 280.866 | 148.344 | n/a (n<30) | fallback (n<10) |

Raw samples (reported alongside fits per binding rule — small-sample flag):
- **Burst sizes** (7 bursts): 8, 1, 1, 2, 2, 3, 1. The single size-8 burst is the initial near-simultaneous burst (Phase 1); it dominates the mean (2.571).
- **Intra-burst IATs** (n = 11, s): 0.510, 0.641, 0.687, 0.813, 0.896, 0.906, 1.485, 1.656, 2.000, 2.359, 5.531.
- **Gap IATs** (n = 6, s): 93.406, 139.110, 280.906, 317.875, 633.497, 799.957.

Two-phase structure: Phase 1 = initial burst of 8 cases (represented by the burst-size distribution, not by replaying observed timestamps — no trace replay). Phase 2 = steady-state burst/gap process: gap IAT (mean 377.46 s) + burst size + intra-burst IAT. Regime separation is strong (gap/burst ratio 237.5, log-separation 0.932).

**Confidence: LOW** (7 bursts / 6 gaps / 11 intra-burst IATs). The gap triangular fit on n = 6 under-estimates std (148 vs 281 s) — indicative only. Recommend longer observation before finalizing arrival parameters.

## 4. Activity parameters (E3 — distribution decisions)

| Parameter | Decision | Evidence |
|---|---|---|
| `burn_workpiece_size` at /ov/burn | **Deterministic per variant** (categorical mapping, no distribution) | 13 burn instances; each of the 9 variants maps to exactly one size (WF_101/105/109 regular, WF_102/1106 middle, WF_103/1107 large, WF_104/108 maxi). 5 variants rest on a single instance — low confidence. |
| `burn_workpiece_size` at drill steps | **Numeric → distribution fit** (low confidence) | /mm/drill: [30, 30, 30, 40] (n=4, mean 32.5, std 5.0) → categorical {30: 0.75, 40: 0.25} (point estimate; n<10, no parametric fit). /dm/cylindrical_drill: [50, 60] (n=2, mean 55.0) → categorical {50: 0.5, 60: 0.5} (point estimate). Not deterministic per variant (WF_1106 shows both 50 and 60). |
| `burn_workpiece_thickness` at /ov/burn | **Deterministic per variant** (paired with size mapping) | 13 instances; nunique = 1 per variant (thin: WF_101/102/103/104/109; thick: WF_105/108/1106/1107). |
| `quantity` (drill/punch) | **Per-activity discrete distribution** (not constant, not per-case constant) | /mm/drill {4: 1, 6: 3} (n=4); /dm/cylindrical_drill {4: 2} (n=2, deterministic 4); /pm/punch_gill {8: 1} (n=1); /pm/punch_recesses {6: 2} (n=2, deterministic 6); /pm/punch_ribbing {6: 1, 10: 1} (n=2). All low-n point estimates. |
| `sorting_machine_ejection_position` | **Uniform over {1,2,3} — CONFIRMED, kept** | 6 instances: 2/2/2 (exactly 1/3 each). Consistent with, not statistically proven by, the data (n=6). |

These parameter-level distributions are recorded here and in the spec `assumptions`; they are variant/step attributes, not service-time distributions.

## 5. Failure / retry rates (E4 — 418 + 401 unified)

8 failed attempts total (7× HTTP 418, 1× HTTP 401), one unified retryable mechanism (retry under a new event_id, eventual success). Failed attempts are **excluded** from service-time samples (censored partial attempts) and feed `failure_probability` = failed / total attempts per activity, with `on_failure: retry`.

| Activity | Failed | Total attempts | Failure rate |
|---|---|---|---|
| /vgr/pick_up_and_transport | 5 (418) | 55 | 0.0909 |
| /hbw/store_empty_bucket | 2 (418) | 15 | 0.1333 |
| /hbw/unload | 1 (401) | 17 | 0.0588 |
| all other 17 activities | 0 | — | 0.0 |

Rates are **indicative only** (8 failures total; per-activity n small). Recorded in spec `activities` as `failure_probability`.

## 6. Low-confidence flags (summary)

1. **Service times, n ≤ 2 after pooling** (no cross-activity pooling permitted): /pm/punch_gill (n=1, constant), /pm/punch_recesses (n=2), /pm/punch_ribbing (n=2), /dm/lower (n=2), /dm/cylindrical_drill (n=2), /mm/transport_from_to (n=2). /ov/temper (n=5) also small.
2. **n < 10 triangular fallbacks with poor moment match**: /sm/sort (fit mean +77 % vs empirical, outlier-driven), /mm/mill (+22.8 %), /mm/drill (std −50 %), /sm/transport (std −51 %).
3. **Arrivals**: 7 bursts / 6 gaps / 11 intra-burst IATs — all three arrival distributions low confidence; raw samples reported in §3.
4. **Failure rates**: 8 failures total — indicative, not statistically robust.
5. **VGR single pooled transport distribution** — deliberate simplification; revisit route-length effects at the modeling stage.
6. **Variant-conditional parameters** (burn size/thickness mapping, drill sizes, quantities): several rest on 1–2 instances.

## 7. Spec changes made in this review

- `activities`: all 20 entries verified **verbatim** against `fit_activity_durations` output and the parquet (durations, n, quantile tables, failure probabilities). Added `fit_statistic` and `confidence` fields to every entry (no numeric values changed).
- `arrivals`: verified verbatim against the E2 report and recomputed from the parquet (18 cases, 7 bursts, 6 gaps, 11 intra-burst IATs — all match). Added `fit_statistic` and `confidence` fields (no numeric values changed).
- No distribution was replaced by a rejected parametric fit or by its mean; all fallbacks are the correct gate outcome.

## 8. QUESTIONS FOR USER

1. **/sm/sort outlier (245.7 s, n=6):** kept as real variability per the outlier policy, but it makes the triangular fallback's mean 88.7 s vs empirical 50.1 s. If this single observation is a data defect, the group should be refit without it — please confirm it is genuine. (Assumption used: genuine, kept.)
2. **Drill `burn_workpiece_size` distributions:** with n=4 and n=2, I recorded empirical categoricals ({30: 0.75, 40: 0.25} and {50: 0.5, 60: 0.5}) rather than parametric fits. If a continuous interpretation (e.g., uniform over the observed range) is preferred, say so. (Assumption used: empirical categorical point estimates.)
3. **Burst-size distribution includes the initial size-8 burst** in the steady-state categorical (per the E2 report's verbatim numbers). If Phase 1 should be fully separated from Phase 2's burst-size distribution (i.e., steady-state sizes {1,1,2,2,3,1} only), the categorical would change to {1: 0.5, 2: 0.333, 3: 0.167}. (Assumption used: keep the E2 report's 7-burst categorical as written in the spec.)
