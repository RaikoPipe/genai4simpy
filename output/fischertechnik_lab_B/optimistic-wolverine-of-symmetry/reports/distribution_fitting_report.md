# Distribution Fitting Report — Fischertechnik Lab B

Phase 4, distribution review (extraction plan §7). Scope: verify and finalise every distribution in the spec sections `activities` (20 per-activity service times + failure/retry) and `arrivals` (burst-size, intra-burst IAT, inter-burst gap, initial burst), plus the 4 retry-delay samples. All numbers below are the verbatim output of the authoritative fitting tools (`fit_activity_durations`, `extract_inter_arrival_times`) and an independent recomputation from `work_files/eventlog.parquet`.

## 1. Data basis & service-time semantics

- **Service time** = service end − start-row `time:timestamp`. The fitting tool (confirmed log schema) uses the complete-row timestamp as service end; on the 452 successful instances the two differ by at most 5.8 s (mean 1.6 s) — small relative to per-activity variability.
- **Excluded from fitting:** all **9 failed instances** (7× HTTP 418, 2× HTTP 401) — a failed operation is not a completed service and `operation_end_time` deviates up to ~33 s on failed rows. **452 successful service times** remain.
- `planned_operation_time` is **nominal** — used only for the sanity check in §6, never as a fit target.
- No right-censored service times (every instance has the full scheduled→start→complete tuple); no left-censored cases (initial WIP = 0).

## 2. Gate (restated, enforced by the tools)

A **parametric** family is used only if **all** hold: N ≥ 30; theoretical mean within 15 % and std within 25 % of the empirical moments; p99 ≤ 2 × observed max; non-degenerate parameters; and the **parametric-bootstrap KS test** (Lilliefors-type — parameters re-estimated in every bootstrap sample, B=99) does not reject at 5 %. Otherwise the **empirical quantile table** (inverse-CDF sampling) is used, or **triangular(min, median, max)** for N < 10. A fallback is never replaced by a rejected parametric fit, and no distribution is replaced by its mean — variability is preserved.

## 3. E1 — Service-time fit summary (20 activities, 452 successful instances)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---:|---|---:|---:|---:|---:|---:|---|
| /dm/cylindrical_drill | 4 ⚠️ | triang (min,med,max) | 32.000 | 31.705 | 2.953 | 1.443 | n/a | N<10 → triang fallback |
| /dm/lower | 4 ⚠️ | triang (min,med,max) | 16.100 | 16.394 | 2.054 | 0.978 | n/a | N<10 → triang fallback |
| /hbw/get_empty_bucket | 15 ⚠️ | empirical_quantiles | 40.436 | 40.436 | 5.232 | 5.232 | n/a | N<30 → empirical |
| /hbw/store | 14 ⚠️ | empirical_quantiles | 38.954 | 38.954 | 2.820 | 2.820 | n/a | N<30 → empirical |
| /hbw/store_empty_bucket | 35 | empirical_quantiles | 38.064 | 38.064 | 6.028 | 6.028 | n/a | no parametric passed → empirical |
| /hbw/unload | 36 | **triang (fitted)** c=0.0, loc=33.416, scale=23.076 | 41.137 | 41.108 | 5.737 | 5.439 | 0.43 | **PASS** (parametric) |
| /hw/human_review | 30 | empirical_quantiles | 17.905 | 17.905 | 28.052 | 28.052 | n/a | no parametric passed → empirical |
| /mm/deburr | 25 ⚠️ | empirical_quantiles | 15.678 | 15.678 | 0.855 | 0.855 | n/a | N<30 → empirical |
| /mm/drill | 7 ⚠️ | triang (min,med,max) | 12.214 | 13.269 | 5.624 | 2.539 | n/a | N<10 → triang fallback |
| /mm/mill | 19 ⚠️ | empirical_quantiles | 8.763 | 8.763 | 4.107 | 4.107 | n/a | N<30 → empirical |
| /mm/transport_from_to | 3 ⚠️ | triang (min,med,max) | 16.617 | 16.617 | 6.241 | 2.548 | n/a | N<10 → triang fallback |
| /ov/burn | 33 | empirical_quantiles | 35.276 | 35.276 | 33.852 | 33.852 | n/a | no parametric passed → empirical |
| /ov/temper | 14 ⚠️ | empirical_quantiles | 53.616 | 53.616 | 1.439 | 1.439 | n/a | N<30 → empirical |
| /pm/punch_gill | 3 ⚠️ | triang (min,med,max) | 29.649 | 29.649 | 1.937 | 0.791 | n/a | N<10 → triang fallback |
| /pm/punch_recesses | 5 ⚠️ | triang (min,med,max) | 24.740 | 24.811 | 0.709 | 0.405 | n/a | N<10 → triang fallback |
| /pm/punch_ribbing | 5 ⚠️ | triang (min,med,max) | 25.765 | 26.853 | 3.788 | 2.010 | n/a | N<10 → triang fallback |
| /sm/sort | 16 ⚠️ | empirical_quantiles | 15.645 | 15.645 | 9.336 | 9.336 | n/a | N<30 → empirical |
| /sm/transport | 21 ⚠️ | empirical_quantiles | 21.124 | 21.124 | 7.104 | 7.104 | n/a | N<30 → empirical |
| /vgr/pick_up_and_transport | 126 | empirical_quantiles | 39.916 | 39.916 | 11.332 | 11.332 | n/a | no parametric passed → empirical |
| /wt/pick_up_and_transport | 37 | **gamma (fitted)** a=0.852, loc=29.182, scale=2.229 | 31.087 | 31.081 | 1.776 | 2.058 | 0.21 | **PASS** (parametric) |

Notes:
- **Only two activities** earned a gate-passing parametric fit: `/wt/pick_up_and_transport` (gamma; mean_rel_err 0.02 %, std_rel_err 15.9 %, tail_ratio 1.10, bootstrap-KS p=0.21) and `/hbw/unload` (triang with mode at the minimum; mean_rel_err 0.07 %, std_rel_err 5.2 %, tail_ratio 1.01, p=0.43). Every other activity correctly falls back to the empirical quantile table (N<30, or N≥30 but no parametric cleared the moment/tail/bootstrap-KS gate) or to triangular for N<10.
- For the empirical-quantile rows, "Fit mean/std" equal the empirical values by construction (the table is the sample's own CDF; inverse-CDF sampling reproduces the moments). No in-sample KS test is reported for those — it would be trivially passed.
- **⚠️** marks N < 30 (small-sample fallback). Nine activities are N < 15 and are additionally flagged in the spec `assumptions`.

### Particular-attention activities

- **/hw/human_review** (human-paced, high variance): mean 17.9 s vs median 3.5 s, CV 1.57, max 98.4 s — heavy right tail. No parametric cleared the gate (gamma mean_rel_err 32.5 %, weibull 328 %, lognorm 115 %). **Empirical quantiles** preserve the tail; correct choice.
- **/vgr/pick_up_and_transport** (highest volume, two machines): n=126, CV 0.28. No parametric passed (triang p=0.01, norm p=0.01, weibull std_rel_err 223 %). **Empirical quantiles** on the pooled sample; correct choice.
- **/ov/burn**: max 219.8 s is a real long burn (a 222 s planned value exists in the log) — **kept**, not a data defect. Empirical quantiles preserve it.

## 4. E1 resource-split diagnostic (six dual-resource classes)

`fit_activity_durations(group_by="activity_resource")` was run to test whether any machine pair needs a per-resource split. **Decision: keep the pooled per-activity distribution for all 20 activities** (no split).

| Activity | Resource means (s) | Verdict |
|---|---|---|
| /wt/pick_up_and_transport | wt_1 29.84 (n=23) vs wt_2 33.14 (n=14) — non-overlapping, ≈3.3 s offset | **Pooled.** Routing is deterministic per variant (wt_1 for WF_101/103/105/109/1107, wt_2 for WF_102/104/108/1106); the offset is absorbed by variant-pinned routing and a split would fragment an already small n=37. |
| /vgr/pick_up_and_transport | vgr_1 38.82 (n=84) vs vgr_2 42.11 (n=42) — overlapping ranges | **Pooled.** Largest sample; vgr_2 has lower variance but ranges overlap. |
| /ov/burn | ov_1 27.98 (n=21) vs ov_2 48.04 (n=12) | **Pooled.** Difference dominated by the single 219.8 s outlier on ov_2 (medians 26.9 vs 35.5 s); outlier kept. |
| /mm/mill | mm_1 6.96 (n=15) vs mm_2 15.54 (n=4) | **Pooled.** mm_2 n=4 and routing is variant-pinned. |
| /sm/sort | sm_1 18.34 (n=10) vs sm_2 11.15 (n=6) | **Pooled.** Machine offset with variant-pinned routing. |
| /sm/transport | sm_1 24.43 (n=13) vs sm_2 15.76 (n=8) | **Pooled.** Machine offset with variant-pinned routing. |
| /mm/deburr | mm_1 15.72 (n=21) vs mm_2 15.47 (n=4) | **Pooled.** No material difference. |
| /hbw/store_empty_bucket | hbw_2 38.04 (n=34) vs hbw_1 38.74 (n=1) | **Pooled.** Single hbw_1 instance (WF_102_14) is routing noise per user decision. |

Because routing is deterministic per (variant, activity, step), a per-resource split would not improve the model and would only fragment small samples. The pooled distributions in the spec are therefore correct.

## 5. E4 — Arrival-process fit summary (38 releases, 14 bursts)

Model: **`two_regime_bursts`** (open system, no WIP cap). The two regimes are strongly separated (gap-to-burst mean ratio 161.5, log separation 0.882); the tool-derived threshold 17.849 s reproduces the confirmed 14-burst structure exactly (a 60 s threshold would mis-segment the 32.27 s gap and yield 13 bursts).

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---:|---|---:|---:|---:|---:|---:|---|
| burst_size | 14 ⚠️ | categorical (empirical) values [1,2,4,5,6,9], probs [0.5714,0.0714,0.1429,0.0714,0.0714,0.0714] | 2.714 | 2.714 | — | — | n/a | N<30 → empirical categorical |
| intra_burst_iat | 24 ⚠️ | empirical_quantiles (21-pt) | 2.444 | 2.444 | 2.381 | 2.381 | n/a | N<30 → empirical |
| inter_burst_gap | 13 ⚠️ | empirical_quantiles (21-pt) | 394.672 | 394.672 | 357.469 | 357.469 | n/a | N<30 → empirical |
| initial_burst | 1 | deterministic size 4 | 4.0 | 4.0 | 0 | 0 | n/a | first observed burst at t0 |

Notes:
- **Burst sizes** (14 bursts): [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1], sum 38. Geometric (p=0.378, KS p=0.114) and Poisson (λ=2.643, KS p=0.104) are both not rejected, but with n=14 neither is well identified (the geometric cannot produce the observed 9; the Poisson mean 2.643 ≠ sample mean 2.714). **Empirical categorical** chosen — least committal. Small-sample caveat: 8 of 14 probabilities rest on a single observation.
- **Intra-burst IAT** (n=24): exponential not rejected (CV 0.975 ≈ 1) but the lognormal fits better and n=24 < 30 → **empirical quantiles** per the gate (preserves the 9.87 s tail).
- **Inter-burst gap IAT** (n=13): exponential not rejected (CV 0.906 ≈ 1); the fitted lognormal is **rejected** (p=0.006, shape 10.2 is a tiny-sample artifact). n=13 < 30 → **empirical quantiles** per the gate. The 95th percentile (1049.9 s) and max (1336.6 s) are single observations — the empirical table is the least-committal choice. (An exponential with mean 394.67 s is an acceptable simpler alternative if the simulator prefers parametric forms, but the gate mandates empirical for n<30.)
- **initial_burst**: deterministic size 4 (first observed burst at window start t0, 4 cases within 3.8 s); initial WIP = 0 preserved, burst released at simulation time 0.
- The overall IAT mean (140.25 s over 37 IATs) mixes the two regimes and is **not** used as a single renewal rate.
- Std values above use the sample convention (ddof=1), matching the inter-arrival report; the spec stores the quantile tables and means, which match the tool output exactly.

## 6. E3 — Retry behaviour (/wt/pick_up_and_transport, 418)

Only /wt 418 failures are retried — **4 retries across 3 cases**, all on the **same resource (wt_1)** (same-resource routing confirmed).

| Case | Failed → retry | Retry delay (s) | Outcome |
|---|---|---:|---|
| WF_104_8 | a_14015 → a_14055 | 6.03 | failure (418) |
| WF_104_8 | a_14055 → a_14239 | 66.10 | success |
| WF_109_6 | a_16539 → a_16822 | 11.02 | success |
| WF_1107_7 | a_17498 → a_17555 | 16.06 | success |

- **Retry delay** = scheduled time of retry instance − complete time of failed instance: {6.03, 11.02, 16.06, 66.10} s. **n=4 → empirical values** (uniform draw over the 4 samples), explicit small-sample caveat, no parametric fit (N<10).
- **Max retries per case = 2** (WF_104_8: fail → fail → success).
- The plan quoted gaps of 11.9–71.8 s; the exact recomputation (retry scheduled − failed complete) gives 6.03–66.10 s. The spec uses the exact values.

## 7. Sanity check — fitted service-time means vs `planned_operation_time` (nominal)

`planned_operation_time` is nominal (22 distinct values spanning ≈5 s to 222 s). Deviations are **data-quality signals only — not refit targets** (per plan §2/§6, the nominal is never a fit target).

| Activity | Fit mean (s) | Planned mean (s) | Planned median (s) | n (planned) | Deviation | Flag |
|---|---:|---:|---:|---:|---:|---|
| /dm/cylindrical_drill | 32.00 | 47.00 | 47.00 | 4 | −31.9 % | ⚠️ |
| /dm/lower | 16.10 | 14.00 | 14.00 | 4 | +15.0 % | |
| /hbw/get_empty_bucket | 40.44 | 46.00 | 46.00 | 15 | −12.1 % | |
| /hbw/store | 38.95 | 46.00 | 46.00 | 14 | −15.3 % | |
| /hbw/store_empty_bucket | 38.06 | 46.97 | 47.00 | 37 | −19.0 % | |
| /hbw/unload | 41.14 | 52.00 | 52.00 | 38 | −20.9 % | |
| /hw/human_review | 17.90 | 102.00 | 102.00 | 30 | −82.4 % | ⚠️ expected |
| /mm/deburr | 15.68 | 14.16 | 14.00 | 25 | +10.7 % | |
| /mm/drill | 12.21 | 17.71 | 22.00 | 7 | −31.0 % | ⚠️ |
| /mm/mill | 8.76 | 7.37 | 5.00 | 19 | +18.9 % | |
| /mm/transport_from_to | 16.62 | 12.00 | 12.00 | 3 | +38.5 % | ⚠️ |
| /ov/burn | 35.28 | 222.00 | 222.00 | 33 | −84.1 % | ⚠️ expected |
| /ov/temper | 53.62 | 56.00 | 56.00 | 14 | −4.3 % | |
| /pm/punch_gill | 29.65 | 35.00 | 35.00 | 3 | −15.3 % | |
| /pm/punch_recesses | 24.74 | 39.00 | 39.00 | 5 | −36.6 % | ⚠️ |
| /pm/punch_ribbing | 25.77 | 39.00 | 39.00 | 5 | −33.9 % | ⚠️ |
| /sm/sort | 15.64 | 11.62 | 12.00 | 16 | +34.6 % | ⚠️ |
| /sm/transport | 21.12 | 16.86 | 18.00 | 21 | +25.3 % | ⚠️ |
| /vgr/pick_up_and_transport | 39.92 | 36.47 | 40.00 | 127 | +9.4 % | |
| /wt/pick_up_and_transport | 31.09 | 23.71 | 22.00 | 41 | +31.1 % | ⚠️ |

Interpretation:
- **8 activities deviate >25 %** from nominal. This is the expected planning-vs-actual gap: `planned_operation_time` is a scheduling allowance, not a measured duration. No deviation indicates a data defect (no negative or implausible service times; all outliers are real variability and were kept).
- **/ov/burn (−84 %)** and **/hw/human_review (−82 %)** are the largest and both **expected**: the 222 s nominal for /ov/burn is a worst-case allowance (typical burns ≈35 s, with one real 219.8 s long burn matching the 222 s nominal); /hw/human_review is human-paced (nominal 102 s allowance vs actual median 3.5 s).
- **No values were removed** and **no distribution was refit to the nominal** — per the statistics policy, real variability is preserved.

## 8. Corrections made

**None.** Every distribution in the spec `activities` and `arrivals` sections was verified verbatim against the authoritative tool output:
- All 20 service-time distributions (family, parameters, quantile tables, means, n, `source`) match `fit_activity_durations` exactly.
- All arrival components (burst-size categorical, intra-burst and inter-burst empirical quantile tables, initial burst) match `extract_inter_arrival_times` exactly.
- The 4 retry-delay values match the exact recomputation.
- All distributions carry `source` and `n`; all families are valid; every recommended mean is consistent with the empirical mean (parametric fits within the 15 % moment gate; empirical/triangular fallbacks reproduce the empirical mean by construction or within the small-sample tolerance).
- The resource-split diagnostic confirms the pooled per-activity distributions are correct (no split warranted).

The spec sections are therefore **finalised as-is** (no in-place edits required).

## 9. Readiness statement for Phase 5

The spec `activities` and `arrivals` sections are **internally consistent and ready for SimPy code generation**:
- 20 per-activity service-time distributions (2 gate-passing parametric — /wt gamma, /hbw/unload triang — and 18 empirical-quantile/triangular fallbacks), each with `eligible_resources`, `failure_probability`, `on_failure`, and (where applicable) `failure_status_codes` and `retry_policy`.
- A `two_regime_bursts` arrival model with empirical burst-size, intra-burst IAT, and inter-burst gap distributions plus a deterministic initial burst of 4.
- All numbers trace to the authoritative tools; no observed case ids or timestamps are used as model inputs (no trace replay).

**Validation hooks for Phase 5** (from the extraction plan §9): simulated per-activity service-time means/medians vs the 452 observed samples; simulated hbw priority queue behaviour vs the observed dispatch order; simulated release pattern (14 bursts, size/gap statistics) vs the observed 5944 s window; simulated failure/retry counts vs the observed 9 failures / 4 retries.

**Caveats to carry into Phase 5:** (1) nine activities have N<15 and use small-sample fallbacks — treat their simulated means as approximate; (2) the burst-size and gap-IAT empirical tables rest partly on single observations; (3) the 8 nominal-deviation flags in §7 are planning-vs-actual signals, not defects.
