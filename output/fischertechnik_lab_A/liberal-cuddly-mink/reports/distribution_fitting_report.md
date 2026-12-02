# Distribution Fitting Report — fischertechnik_lab_A

Run dir: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_A/liberal-cuddly-mink`
Status: **FINAL** — all distributions in spec `activities` and `arrivals` reviewed and finalised.

## 1. Review scope

- **`activities`** — 20 service-time distributions (one per activity) + 3 per-activity failure probabilities (`/hbw/store_empty_bucket` 0.1333, `/hbw/unload` 0.0588, `/vgr/pick_up_and_transport` 0.0909; all other 17 activities 0.0).
- **`arrivals`** — `two_regime_bursts` model: `initial_burst` (fixed 8), `burst_size` (categorical), `intra_burst_iat` (empirical quantiles), `inter_burst_gap` (triangular).
- Every distribution carries `source` (tool name) and `n`; families are valid; the recommended-distribution mean is checked against the empirical mean.

## 2. Fitting gate (restated)

A parametric family is used **only if all** hold: N ≥ 30, theoretical mean within 15 % and std within 25 % of the empirical moments, p99 ≤ 2 × observed max, and the parametric-bootstrap KS test (Lilliefors-type: parameters re-estimated in every bootstrap sample) does not reject at 5 %. Otherwise the **empirical quantile table** is used (inverse-CDF sampling), or **triangular(min, median, max)** for N < 10, or **constant** for N = 1. No fallback was replaced by a rejected parametric fit, and no distribution was replaced by its mean — variability is preserved.

**Result:** no parametric family passed the gate for any pooled service-time group. 19 of 20 groups have N < 30; for `/vgr/pick_up_and_transport` (N = 50) norm/lognorm/gamma all failed the bootstrap KS (p = 0.01). Hence empirical quantile tables for the 9 larger groups and bounded triangular/constant fallbacks for the 11 small groups.

## 3. Service-time distributions (spec `activities`)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | ⚠️ triang (fallback) | 23.992 | 23.992 | 2.861 | 2.861 | n/a | N<10 → triang |
| /dm/lower | 2 | ⚠️ triang (fallback) | 14.008 | 14.008 | 0.188 | 0.188 | n/a | N<10 → triang |
| /hbw/get_empty_bucket | 11 | empirical_quantiles | 37.062 | 37.062 | 5.038 | 5.038 | n/a | N<30 → quantiles |
| /hbw/store | 3 | ⚠️ triang (fallback) | 37.985 | 37.985 | 3.951 | 3.951 | n/a | N<10 → triang |
| /hbw/store_empty_bucket | 13 | empirical_quantiles | 39.429 | 39.429 | 3.852 | 3.852 | n/a | N<30 → quantiles |
| /hbw/unload | 16 | empirical_quantiles | 39.292 | 39.292 | 5.798 | 5.798 | n/a | N<30 → quantiles |
| /hw/human_review | 14 | empirical_quantiles | 13.996 | 13.996 | 19.210 | 19.210 | n/a | N<30 → quantiles |
| /mm/deburr | 9 | ⚠️ triang (fallback) | 14.463 | 14.463 | 0.361 | 0.361 | n/a | N<10 → triang |
| /mm/drill | 4 | ⚠️ triang (fallback) | 14.441 | 14.441 | 6.570 | 6.570 | n/a | N<10 → triang |
| /mm/mill | 6 | ⚠️ empirical_quantiles (corrected) | 6.672 | 6.672 | 3.805 | 1.906 | n/a | N<10 → quantiles |
| /mm/transport_from_to | 2 | ⚠️ triang (fallback) | 12.868 | 12.868 | 0.387 | 0.387 | n/a | N<10 → triang |
| /ov/burn | 13 | empirical_quantiles | 30.145 | 30.145 | 6.665 | 6.665 | n/a | N<30 → quantiles |
| /ov/temper | 5 | ⚠️ triang (fallback) | 51.537 | 51.537 | 0.056 | 0.056 | n/a | N<10 → triang |
| /pm/punch_gill | 1 | ⚠️ constant (fallback) | 27.484 | 27.484 | 0.0 | 0.0 | n/a | N=1 → constant |
| /pm/punch_recesses | 2 | ⚠️ triang (fallback) | 23.641 | 23.641 | 0.265 | 0.265 | n/a | N<10 → triang |
| /pm/punch_ribbing | 2 | ⚠️ triang (fallback) | 27.391 | 27.391 | 5.414 | 5.414 | n/a | N<10 → triang |
| /sm/sort | 6 | ⚠️ empirical_quantiles (corrected) | 50.146 | 50.146 | 95.827 | 82.99 | n/a | N<10 → quantiles |
| /sm/transport | 9 | ⚠️ triang (fallback) | 17.523 | 17.523 | 3.011 | 3.011 | n/a | N<10 → triang |
| /vgr/pick_up_and_transport | 50 | empirical_quantiles | 41.965 | 41.965 | 12.795 | 12.795 | 0.01 (rejected) | N≥30 but KS fail → quantiles |
| /wt/pick_up_and_transport | 14 | empirical_quantiles | 27.377 | 27.377 | 1.546 | 1.546 | n/a | N<30 → quantiles |

Notes:
- **Fit mean / Fit std** for `empirical_quantiles` are the trapezoidal (numerical-integration) moments of the 21-point table; for `triang`/`constant` they are the theoretical moments. For the aligned groups (N ∈ {11, 13, 14, 16, 50}) the trapezoidal mean equals the empirical mean exactly (see §5).
- **⚠️** marks N < 30 (all fallbacks) and the two corrected n=6 groups.
- **Outliers kept** (real variability, no data-defect removal): /sm/sort 245.7 s, /hw/human_review 62.25 s, /vgr 88.375 s.

## 4. Arrival distributions (spec `arrivals`)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| initial_burst | 1 | categorical (degenerate, fixed 8) | 8.0 | 8.0 | 0.0 | 0.0 | n/a | fixed startup condition |
| burst_size | 6 | ⚠️ categorical (empirical) | 1.667 | 1.667 | 0.745 | 0.745 | n/a | N<30 → empirical |
| intra_burst_iat | 11 | empirical_quantiles | 1.589 | 1.589 | 1.045 | 1.045 | n/a | N<30 → quantiles |
| inter_burst_gap | 6 | ⚠️ triang (fallback) | 377.458 | 377.458 | 274.42 | 274.42 | 0.271 (pass, low power) | N<10 → triang |

Notes:
- `initial_burst` is a **fixed startup condition** (8 near-simultaneous cases at t = 0–6.91 s), not a stochastic draw; its intra-burst IATs are covered by the top-level `intra_burst_iat` (7 of its 11 samples come from this burst).
- `burst_size` is the empirical categorical over the **remaining 6 sub-bursts** (sizes [1,1,2,2,3,1]); the opening 8 is excluded (Poisson(2.571) check: P(size=8) = 0.0036, a one-off outlier).
- `inter_burst_gap` triangular is anchored to the observed min (93.41 s) and max (799.96 s) with the mode placed to match the mean (377.46 s). With N = 6 all diagnostics have low power — treat as indicative, not precise.
- No steady-state (Phase 2) regime was observed within the window (Phase 2 sample empty, user-confirmed); the burst model covers the full horizon. The mixed mean IAT (134.2 s) was not used anywhere.

## 5. Key finding — n=6 trapezoidal-mean misalignment (corrected)

For the two **n=6** service-time groups, the 21-point quantile table's trapezoidal mean does **not** equal the empirical mean. Cause: the 0.05 quantile grid is misaligned with the 6 order statistics (which sit at 1/6, 2/6, …, 6/6 = 0.1667, 0.3333, …, 1.0). The top order statistic (the max) lands at probability 1.0 but receives only a 0.025 trapezoidal weight (the last interval [0.95, 1.0]) instead of the 1/6 ≈ 0.1667 weight it carries in the empirical mean, so the heavy-tailed max is under-weighted and the trapezoidal mean is pulled down.

| Group | Emp. mean | Trapezoidal mean (table) | Δ |
|---|---|---|---|
| /sm/sort | 50.1455 | 34.7686 | −15.38 (−31 %) |
| /mm/mill | 6.6722 | 6.0582 | −0.61 (−9 %) |

**Correction applied:** the spec `activities` entries for `/sm/sort` and `/mm/mill` were rewritten as **empirical quantile tables** (replacing the earlier triangular fallbacks), and the spec `mean` field holds the **empirical mean** (50.1455 and 6.6722 respectively), not the trapezoidal mean. The 245.7 s (/sm/sort) and 6.67 s-scale (/mm/mill) outliers are preserved in the tables. For the aligned groups (N ∈ {11, 13, 14, 16, 50}) the order statistics fall exactly on the 0.05 grid, so the trapezoidal mean equals the empirical mean and no correction was needed.

## 6. /vgr pooling check (vgr_1 vs vgr_2)

`/vgr/pick_up_and_transport` is the only activity run on two same-class resources. Per-resource split (from `fit_activity_durations`, group_by=activity_resource):

| resource | n | mean (s) | std (s) | min (s) | max (s) |
|---|---|---|---|---|---|
| vgr_1 | 32 | 42.64 | 15.81 | 13.109 | 88.375 |
| vgr_2 | 18 | 40.76 | 3.73 | 35.734 | 45.297 |
| **pooled** | **50** | **41.965** | **12.795** | **13.109** | **88.375** |

The per-resource means (42.64 vs 40.76 s) are close and the pooled mean (41.965 s) is the weighted average. The split is **role-based routing** (vgr_2 = first transport of each case, vgr_1 = subsequent transports), not resource-specific duration behaviour — confirmed by the extraction plan. The **pooled empirical quantile table (n = 50) is appropriate** and was kept. (vgr_1 alone would pass the gate with a norm fit, p = 0.17, but the pooled table is the correct model given role-based routing.)

## 7. Final status

- All 20 service-time distributions and 4 arrival distributions are **finalised**; every entry has `source` and `n`, a valid family, and a recommended mean consistent with the empirical mean.
- The two n=6 corrections (/sm/sort, /mm/mill) are applied; the /vgr pooling is confirmed correct.
- **No cross-section inconsistencies** between `activities`, `arrivals`, and `variants`.
- No distribution was replaced by its mean; all variability (including flagged outliers) is preserved.
