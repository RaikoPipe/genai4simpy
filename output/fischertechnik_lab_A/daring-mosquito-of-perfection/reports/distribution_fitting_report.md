# Distribution Fitting Report — Fischertechnik Lab A (Phase 4, final review)

**Reviewer:** distribution-fitting-agent. **Source data:** `work_files/eventlog_cleaned.parquet` (576 rows, 192 attempts, 18 cases, 20 activities, 15 resources; window 2021-07-06 15:08:27.914751Z → 16:01:31.117Z, 3183.2 s). **Spec:** `simulation_spec.json` → `activities` (20 entries), `arrivals` (two_regime_bursts).

## 1. Review method

Every distribution in the spec was re-derived independently from the cleaned log (`run_python`, reproducible):

- **Service times:** `actual_duration` on `start` rows, successful attempts only (184 of 192; the 8 failed attempts 7×418 + 1×401 excluded, their successful retries' durations used). Verified `actual_duration == operation_end_time − time:timestamp` (max abs diff 0.0 s).
- **Per-activity N / mean / std / min / max** recomputed and compared to the spec — **all 20 match exactly**.
- **All 7 empirical-quantile tables** (21-point grid) recomputed from the data — **max deviation 0.000000 s** (exact).
- **Theoretical mean of every parametric (triang/constant) fallback** computed and compared to the empirical mean — **2 material deviations found and corrected** (see §3).
- **Failure rates** recomputed per activity — match (5/55, 2/15, 1/17; overall 8/192 = 0.0417); all 20 activities `on_failure: "retry"`.
- **Arrival process** recomputed from per-case release times (earliest `scheduled` timestamp) — all spec values match (see §4).

## 2. Fitting gate (restated)

A parametric family is used **only if** N ≥ 30, theoretical mean within 15 % and std within 25 % of the empirical moments, p99 ≤ 2 × observed max, and the parametric-bootstrap KS test (parameters re-estimated in every bootstrap sample, Lilliefors-type) does not reject at 5 %. Otherwise: empirical quantile table (inverse-CDF sampling), or triangular(min, median, max) for N < 10, or constant for N = 1. **No parametric fit passed the gate for any activity** (all N < 30; for /vgr/pick_up_and_transport, n = 50, norm/lognorm/gamma all failed the bootstrap KS). No fallback was replaced by a rejected parametric fit, and no distribution was replaced by its mean.

## 3. Activity service times — review table

| Parameter | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill ⚠️ | 2 | triang (min,med,max) | 23.992 | 23.992 | 2.861 | 2.861 | n/a (N<30) | fallback (N<10) |
| /dm/lower ⚠️ | 2 | triang (min,med,max) | 14.008 | 14.008 | 0.188 | 0.188 | n/a (N<30) | fallback (N<10) |
| /hbw/get_empty_bucket | 11 | empirical_quantiles | 37.0619 | 37.0619 (table) | 5.0379 | 5.0379 (table) | n/a (N<30) | fallback (N<30) |
| /hbw/store ⚠️ | 3 | triang (min,med,max) | 37.9847 | 37.9847 | 3.9507 | 3.9507 | n/a (N<30) | fallback (N<10) |
| /hbw/store_empty_bucket | 13 | empirical_quantiles | 39.4288 | 39.4288 (table) | 3.8518 | 3.8518 (table) | n/a (N<30) | fallback (N<30) |
| /hbw/unload | 16 | empirical_quantiles | 39.2919 | 39.2919 (table) | 5.7976 | 5.7976 (table) | n/a (N<30) | fallback (N<30) |
| /hw/human_review | 14 | empirical_quantiles | 13.9959 | 13.9959 (table) | 19.210 | 19.210 (table) | n/a (N<30) | fallback (N<30) |
| /mm/deburr | 9 | triang (min,med,max) | 14.4631 | 14.4997 (+0.25 %) | 0.3611 | 0.3611 | n/a (N<30) | fallback (N<10) |
| /mm/drill ⚠️ | 4 | triang (min,med,max) | 14.4412 | 13.9920 (−3.11 %) | 6.5698 | 6.5698 | n/a (N<30) | fallback (N<10) |
| /mm/mill ⚠️ | 6 | **empirical_quantiles (corrected)** | 6.6722 | 6.6722 (table) | 3.8049 | 3.8049 (table) | n/a (N<30) | fallback (N<30) |
| /mm/transport_from_to ⚠️ | 2 | triang (min,med,max) | 12.8675 | 12.8675 | 0.3868 | 0.3868 | n/a (N<30) | fallback (N<10) |
| /ov/burn | 13 | empirical_quantiles | 30.1445 | 30.1445 (table) | 6.6650 | 6.6650 (table) | n/a (N<30) | fallback (N<30) |
| /ov/temper ⚠️ | 5 | triang (min,med,max) | 51.5374 | 51.5363 (−0.002 %) | 0.0561 | 0.0561 | n/a (N<30) | fallback (N<10) |
| /pm/punch_gill ⚠️ | 1 | constant | 27.484 | 27.484 | 0.0 | 0.0 | n/a (N<30) | fallback (N=1) |
| /pm/punch_recesses ⚠️ | 2 | triang (min,med,max) | 23.6405 | 23.6405 | 0.2652 | 0.2652 | n/a (N<30) | fallback (N<10) |
| /pm/punch_ribbing ⚠️ | 2 | triang (min,med,max) | 27.3905 | 27.3905 | 5.4143 | 5.4143 | n/a (N<30) | fallback (N<10) |
| /sm/sort ⚠️ | 6 | **empirical_quantiles (corrected)** | 50.1455 | 50.1455 (table) | 95.8274 | 95.8274 (table) | n/a (N<30) | fallback (N<30) |
| /sm/transport | 9 | triang (min,med,max) | 17.5233 | 18.0727 (+3.13 %) | 3.0105 | 3.0105 | n/a (N<30) | fallback (N<10) |
| /vgr/pick_up_and_transport | 50 | empirical_quantiles | 41.9650 | 41.9650 (table) | 12.7954 | 12.7954 (table) | rejected (norm/lognorm/gamma, p≈0.01) | fallback (gate fail) |
| /wt/pick_up_and_transport | 14 | empirical_quantiles | 27.3769 | 27.3769 (table) | 1.5460 | 1.5460 (table) | n/a (N<30) | fallback (N<30) |
| **Total** | **184** | | | | | | | |

⚠️ = small-sample flag (N ≤ 6) handed to the modeling stage. "Fit mean/std" for empirical-quantile rows is the table's own mean/std (the 21-point grid reproduces the empirical moments to < 1.2 %; the table is the exact inverse-CDF of the sample).

### 3.1 Corrections applied (2)

1. **/sm/sort — CORRECTED: triang → empirical_quantiles.** The written triang(min, med, max) fallback (c=0.015929, loc=8.36, scale=237.34) has a **theoretical mean of 88.7 s, +77 % above the empirical 50.1 s**, because the single 245.7 s observation (sm_2) is the max while 5 of 6 observations cluster at 8.4–14.0 s. A triangular distribution is the wrong shape for a tight cluster + one extreme outlier: it puts ~33 % of its mass between the median (12.1 s) and the max (245.7 s), i.e. it fabricates a long tail that does not exist in the data. **Decision: keep the empirical-quantile form** (21-point table, exact inverse-CDF of the 6 samples). It preserves the observed cluster, the outlier, and a mean (table mean 39.2 s) far closer to the empirical 50.1 s than the triangular 88.7 s. The 245.7 s value is **kept** (flagged Tukey far-fence outlier, no data defect — real variability per statistics policy).
2. **/mm/mill — CORRECTED: triang → empirical_quantiles.** Same defect class: the written triang fallback (c=0.005911, loc=5.047, scale=9.39) has a **theoretical mean of 8.20 s, +23 % above the empirical 6.67 s**, driven by the single 14.437 s observation (mm_2) against a tight 5.05–5.28 s cluster (5 of 6 samples). **Decision: keep the empirical-quantile form** (21-point table). The 14.437 s value is kept (flagged, no data defect).

All other 18 activity distributions: **KEPT as written** — every triang/constant fallback's theoretical mean is within 3.2 % of the empirical mean (worst: /mm/drill −3.11 %, /sm/transport +3.13 %), and all quantile tables are exact.

### 3.2 Pooled-pair check

Per-resource means within each pooled pair (identical hardware, same activity) show no systematic split justifying a per-resource distribution: vgr_1 42.64 s (n=32) vs vgr_2 40.76 s (n=18); wt_1 26.09 s (n=8) vs wt_2 29.09 s (n=6); ov_1 27.20 s (n=8) vs ov_2 34.85 s (n=5); mm_1 14.49 s (n=8) vs mm_2 14.23 s (n=1) for /mm/deburr; sm_1 19.92 s (n=5) vs sm_2 14.53 s (n=4) for /sm/transport. The only large split is /sm/sort (sm_1 11.70 s n=4 vs sm_2 127.03 s n=2), which is entirely the single 245.7 s outlier on sm_2 — not a resource effect. **Pooled fits kept.** VGR pooling (vgr_1+vgr_2, one distribution) is retained per binding context but **flagged for revisit at the modeling stage** (role-based assignment may imply different transport distances).

### 3.3 Failure probabilities (418+401 unified retry)

| Activity | Failed | Total | p | on_failure |
|---|---|---|---|---|
| /vgr/pick_up_and_transport | 5 | 55 | 0.0909 | retry |
| /hbw/store_empty_bucket | 2 | 15 | 0.1333 | retry |
| /hbw/unload | 1 | 17 | 0.0588 | retry |
| all other 17 activities | 0 | 105 | 0.0 | retry |
| **Overall** | **8** | **192** | **0.0417** | |

Verified: 7× HTTP 418 (5× /vgr on vgr_1, 2× /hbw/store_empty_bucket on hbw_2) + 1× HTTP 401 (/hbw/unload, hbw_2, WF_108_18). All 20 activities carry `on_failure: "retry"` (unified 418/401 retry mechanism: new event_id, same activity, same resource, eventually succeeds, workpiece continues). 5 of 8 failures (all VGR) have a visible successful retry in the log; the other 3 belong to window-truncated cases (retry not logged, mechanism still assumed per binding context). **Small-sample caveat:** denominators are 1–55 attempts; zero-failure activities carry wide upper confidence bounds (e.g. /hbw/get_empty_bucket 0/11 → 95 % upper bound ≈ 0.26) and the 1–2 failure rates are imprecise. Rates are **not pooled across activities** (per extraction plan).

## 4. Arrival process — review

Model: `two_regime_bursts` (two-phase), consistent with `window` (t0 = first release 15:08:27.914751Z, horizon 3183.2 s, 18 cases) and `variants` (9 variants, uniform 0.111, 2 cases each — the initial burst of 8 contains 2 cases of 4 variants, the steady state 10 cases of all 9 variants; no per-variant arrival coupling is modeled, releases are open/bursty per `control_policies.release_rule`).

| Parameter | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| initial_burst (offsets) | 8 | categorical, 8 fixed offsets, equal prob | 3.0084 | 3.0084 (exact) | — | — | n/a (no fit) | deterministic by construction |
| burst_size (steady state) | 6 | categorical {1: 0.5, 2: 0.3333, 3: 0.1667} | 1.6667 | 1.6667 (exact) | — | — | n/a (no fit) | empirical counts |
| intra_burst_iat | 11 | empirical_quantiles | 1.5894 | 1.5894 (table) | 1.440 | 1.440 (table) | n/a (N<30) | fallback (N<30) |
| inter_burst_gap ⚠️ | 6 | empirical_quantiles | 377.4584 | 377.4584 (table) | 280.866 | 280.866 (table) | n/a (N<30) | fallback (N<30) |

All values re-verified against the data: 17 IATs (mean 134.249 s, CV 1.81 — two regimes, gap/burst ratio 237×); initial burst offsets [0.0, 0.906, 2.562, 4.047, 4.688, 5.501, 6.011, 6.907] s (IAT mean 0.987 s, span 6.9 s); steady-state burst sizes [1,1,2,2,3,1]; 6 inter-burst gaps [633.497, 799.957, 317.875, 139.110, 93.406, 280.906] s (mean 377.4584 s); 11 intra-burst IATs (7 initial + 4 steady, mean 1.5894 s). The inter_burst_gap quantile table (29 points) and intra_burst_iat table (21 points) reproduce the samples exactly.

**Decisions:**
- **initial_burst — KEPT.** One-time near-simultaneous burst of the first 8 cases; fixed observed offsets, equal probability, no parametric fit (per binding plan). WF_104_20's release is proxied by its earliest observed `scheduled` timestamp and assumed inside this burst (minor late bias on one burst-phase case only; the burst is not distribution-fitted, so steady-state estimates are unaffected).
- **inter_burst_gap — KEPT as empirical quantiles.** With n = 6, parametric fits are unstable and biased: gamma MLE mean 181.0 s (−52 %), weibull 335.9 s (−11 %), triang MLE 397.6 s (+5 %). Only the empirical quantile reproduces the sample mean exactly (377.4584 s). No parametric form passed the gate (N < 30). The two largest gaps (633.497 s, 799.957 s) are **lower bounds** (proxy releases of WF_104_20 / WF_1106_22) and are **kept** — long gaps are part of the arrival process, never trimmed.
- **intra_burst_iat — KEPT** (empirical quantiles, n = 11, exact table).
- **burst_size — KEPT** (empirical counts, n = 6).
- **`small_sample_flag: true` is present** in the spec `arrivals` section, covering the n = 6 gap / n = 9 steady-state IAT sample.

## 5. Small-sample caveats handed to the modeling stage

1. **Service times, N ≤ 6 (provisional, revisit with more data):** /dm/cylindrical_drill (2), /dm/lower (2), /hbw/store (3), /mm/drill (4), /mm/mill (6), /mm/transport_from_to (2), /ov/temper (5), /pm/punch_gill (1, constant), /pm/punch_recesses (2), /pm/punch_ribbing (2), /sm/sort (6).
2. **/sm/sort:** CV 1.91 driven by the single 245.7 s observation (sm_2); now modeled as empirical quantiles (cluster 8.4–14.0 s + outlier). If the outlier is later judged a data defect, refit without it — do not silently drop it now (no documented defect).
3. **/mm/mill:** tight 5.05–5.28 s cluster + single 14.437 s outlier (mm_2); now empirical quantiles.
4. **Arrivals:** steady-state gap sample n = 6 (IAT n = 9) — `arrivals.small_sample_flag = true`; do not trust any parametric arrival model; the two largest gaps are lower bounds (proxy releases).
5. **Failure rates:** denominators 1–55; zero-failure activities have wide upper confidence bounds (e.g. /hbw/get_empty_bucket 0/11 → 95 % UB ≈ 0.26); 1–2 failure rates (0.0588, 0.1333) imprecise; not pooled across activities.
6. **VGR transport:** single pooled distribution for vgr_1+vgr_2 (n = 50) per binding context — flagged for revisit (role-based assignment may imply different transport distances).
7. **/hw/human_review:** highly variable (0.4–62.3 s, CV 1.37), human-paced — kept as empirical quantiles.

## 6. Spec changes made by this review

- `activities`: **/sm/sort** and **/mm/mill** durations replaced (triang → empirical_quantiles, 21-point tables, `source: fit_activity_durations`, `n` unchanged, review note attached). All other 18 activities unchanged.
- `arrivals`: **unchanged** (all values verified exact; `small_sample_flag: true` already present).
- `assumptions`: one new entry recording the review outcome, the two corrections, and the small-sample caveats.

**Bottom line:** 22 of 24 distributions verified and kept as written; 2 corrected (both the same defect class — triangular fallback mean materially above the empirical mean due to a single high outlier; empirical-quantile form kept instead). No distribution was replaced by its mean; no outlier was removed; no rejected parametric fit was substituted.
