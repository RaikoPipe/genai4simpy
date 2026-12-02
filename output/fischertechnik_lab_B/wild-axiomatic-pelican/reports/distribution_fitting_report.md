# Distribution-Fitting Report — fischertechnik_lab_B (run wild-axiomatic-pelican)

**Scope:** Extraction 4 — review and finalisation of all distributions in spec `activities` (20) and `arrivals` (3).
**Data basis:** 461 activity instances (452 successful fitted; 9 failed excluded as censored), 38 cases, window 2021-06-30 15:24:34 → 17:03:37 UTC (5,943.7 s).

## 1. Gate (enforced by `fit_activity_durations`)

A parametric family is used **only if all** hold: N ≥ 30; theoretical mean within 15 % and std within 25 % of the empirical moments; p99 ≤ 2 × observed max; non-degenerate parameters; and the parametric-bootstrap KS test (Lilliefors-type — parameters re-estimated in every bootstrap sample, B=99) does not reject at 5 %. Otherwise the bounded empirical fallback is used: empirical quantile table (inverse-CDF sampling) for N ≥ 10, triangular(min, median, max) for N < 10. No fallback was replaced by a rejected parametric fit and no distribution was replaced by its mean.

**Result of re-verification:** every distribution in the spec was re-derived by re-running `fit_activity_durations` (group_by = `activity` and `activity_resource`). All spec values match the gate output verbatim. Only 2 of 20 activities passed the parametric gate.

**Phase 4 follow-up (orchestrator-confirmed, applied):** two deliberate overrides of the gate's small-sample defaults, both user-confirmed:
1. **/vgr/pick_up_and_transport** switched from the pooled empirical table to **per-resource** empirical tables (vgr_1 n=84, vgr_2 n=42) — both cells pass n ≥ 10 and the variant step lists pin every /vgr occurrence to a resource.
2. **The 7 triangular-fallback activities (n < 10)** replaced by **empirical quantile tables (ECDF)** despite n < 10, to preserve the observed spread the triangle understates (e.g. /mm/drill std 5.46 s vs 2.42 s under the triangle).

## 2. Activity service-time distributions (final)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | 126 (pooled) | **per-resource empirical_quantiles** (see below) | 37.9448 | 37.9448 (pooled) | 11.7012 | 11.7012 (pooled) | — | ⚠️ fallback (all parametric rejected) → per-resource split (user-confirmed) |
| /vgr/pick_up_and_transport @ vgr_1 | 84 | empirical_quantiles (21 pts) | 36.5033 | 36.5033 | 13.8229 | 13.8229 | — | ⚠️ fallback (all parametric rejected; bimodal) |
| /vgr/pick_up_and_transport @ vgr_2 | 42 | empirical_quantiles (21 pts) | 40.8278 | 40.8278 | 4.2253 | 4.2253 | — | ⚠️ fallback (all parametric rejected) |
| /wt/pick_up_and_transport | 37 | empirical_quantiles | 27.4511 | 27.4511 | 1.6864 | 1.6864 | — | ⚠️ fallback (all parametric rejected) |
| /hbw/unload | 36 | triang (c=1e-06, loc=32.531, scale=22.095) | 39.8734 | 39.8959 | 5.7461 | 5.2078 | 0.48 | ✅ parametric pass |
| /hbw/store_empty_bucket | 35 | empirical_quantiles | 36.8164 | 36.8164 | 5.8628 | 5.8628 | — | ⚠️ fallback (all parametric rejected) |
| /ov/burn | 33 | weibull_min (c=0.5546, loc=20.781, scale=9.5294) | 34.1506 | 36.7987 | 33.8311 | 31.1334 | 0.48 | ✅ parametric pass |
| /mm/deburr | 25 | empirical_quantiles | 14.3934 | 14.3934 | 0.6101 | 0.6101 | — | ⚠️ fallback (N<30) |
| /sm/transport | 21 | empirical_quantiles | 19.8682 | 19.8682 | 7.2148 | 7.2148 | — | ⚠️ fallback (N<30) |
| /mm/mill | 19 | empirical_quantiles | 7.6111 | 7.6111 | 4.1345 | 4.1345 | — | ⚠️ fallback (N<30) |
| /sm/sort | 16 | empirical_quantiles | 14.1144 | 14.1144 | 9.4265 | 9.4265 | — | ⚠️ fallback (N<30) |
| /hbw/get_empty_bucket | 15 | empirical_quantiles | 39.4026 | 39.4026 | 5.1100 | 5.1100 | — | ⚠️ fallback (N<30) |
| /ov/temper | 14 | empirical_quantiles | 52.6866 | 52.6866 | 1.2846 | 1.2846 | — | ⚠️ fallback (N<30) |
| /hbw/store | 14 | empirical_quantiles | 37.7296 | 37.7296 | 2.7976 | 2.7976 | — | ⚠️ fallback (N<30) |
| /hw/human_review (event-driven) | 24 (nonzero) | empirical_quantiles | 20.9192 | 20.9192 | 29.9365 | 29.9365 | — | ⚠️ fallback (N<30; 20% zero-time fraction) |
| /mm/drill | 7 | **empirical_quantiles (ECDF)** | 11.1264 | 11.1264 | 5.4634 | 5.4634 | — | ⚠️ n<10 — ECDF instead of triangle (user-confirmed) |
| /pm/punch_ribbing | 5 | **empirical_quantiles (ECDF)** | 24.7464 | 24.7464 | 3.7033 | 3.7033 | — | ⚠️ n<10 — ECDF instead of triangle (user-confirmed) |
| /pm/punch_recesses | 5 | **empirical_quantiles (ECDF)** | 23.3470 | 23.3470 | 0.1832 | 0.1832 | — | ⚠️ n<10 — ECDF instead of triangle (user-confirmed) |
| /dm/cylindrical_drill | 4 | **empirical_quantiles (ECDF)** | 30.8172 | 30.8172 | 2.6529 | 2.6529 | — | ⚠️ n<10 — ECDF instead of triangle (user-confirmed) |
| /dm/lower | 4 | **empirical_quantiles (ECDF)** | 13.9337 | 13.9337 | 0.1061 | 0.1061 | — | ⚠️ n<10 — ECDF instead of triangle (user-confirmed) |
| /mm/transport_from_to | 3 | **empirical_quantiles (ECDF)** | 15.6717 | 15.6717 | 6.3906 | 6.3906 | — | ⚠️ n<10 — ECDF instead of triangle (user-confirmed) |
| /pm/punch_gill | 3 | **empirical_quantiles (ECDF)** | 27.7503 | 27.7503 | 0.4632 | 0.4632 | — | ⚠️ n<10 — ECDF instead of triangle (user-confirmed) |

Notes:
- Empirical-quantile rows: fit mean/std equal the empirical moments by construction (the table is the sample's own CDF); no in-sample KS test is meaningful, hence "—".
- **Per-resource /vgr tables** (in the spec's `resource_durations` field, keyed by resource): vgr_1 quantiles [11.03, 11.66055, 19.375, 19.47315, 19.572, 20.7385, 21.3395, 26.67215, 38.1382, 40.7619, 41.5865, 42.5579, 46.0334, 46.46685, 48.0782, 48.3015, 48.5578, 49.9943, 50.3097, 51.6855, 55.312] (n=84, mean 36.5033, std 13.8229 — bimodal: short ~11–21 s bucket moves + long ~38–55 s transports); vgr_2 quantiles [31.332, 34.11345, 35.7325, 36.2004, 36.7174, 36.769, 36.9834, 37.2038, 43.1282, 43.2263, 43.3105, 43.5422, 43.6456, 43.68895, 43.724, 43.926, 44.1782, 44.45975, 44.5129, 44.7262, 46.188] (n=42, mean 40.8278, std 4.2253 — tight). Both cells pass n ≥ 10; neither passes the parametric gate (all families rejected by the bootstrap KS / moment gates), so both are empirical. The pooled table (n=126) is retained in `duration` as fallback for any unpinned dispatch.
- **ECDF tables for the 7 n<10 activities** use the same 21-point grid (0, 0.05, …, 1.0) as the other tables and were verified against the fitting tool's empirical stats (mean/std/min/max match exactly). They preserve the observed spread the triangle understated: /mm/drill std 5.46 s (triangle: 2.42), /mm/transport_from_to 6.39 s (triangle: 2.61), /pm/punch_ribbing 3.70 s (triangle: 1.97), /dm/cylindrical_drill 2.65 s (triangle: 1.29), /pm/punch_gill 0.46 s (triangle: 0.19), /dm/lower 0.11 s (triangle: 0.04), /pm/punch_recesses 0.18 s (triangle: 0.09). Means are unchanged.
- **/ov/burn** fit mean 36.80 vs empirical 34.15 (7.8 % error, within 15 %); p99 = 170.4 s ≤ 2 × 218.69 s. The 218.69 s outlier (WF_108_9, ov_2) is kept as real variability per the binding decision.
- **/hbw/unload** triang is effectively a bounded distribution on [32.53, 54.63] s (c≈0); gamma (p=0.40) and lognorm (p=0.36) also passed — triang kept as best AIC.

## 3. Activity × resource review (n ≥ 10 gate)

Re-ran `fit_activity_durations` with group_by = `activity_resource`. Cells with n ≥ 10: /vgr (vgr_1 n=84, vgr_2 n=42), /wt (wt_1 n=23, wt_2 n=14), /ov/burn (ov_1 n=21, ov_2 n=12), /mm/deburr (mm_1 n=21), /mm/mill (mm_1 n=15), /sm/sort (sm_1 n=10), /sm/transport (sm_1 n=13), /hbw/store_empty_bucket (hbw_2 n=34).

Findings:
- **/vgr/pick_up_and_transport** is the clearest resource-specific case: vgr_1 is bimodal (short ~11–21 s bucket moves + long ~38–55 s transports; mean 36.50, std 13.82) while vgr_2 is tight (31.3–46.2 s; mean 40.83, std 4.23). Neither cell passes the parametric gate (both → empirical quantiles). **Decision (orchestrator-confirmed, applied): per-resource empirical distributions** — the variant step lists pin every /vgr occurrence to a specific resource, so the simulator samples from the pinned resource's table. The pooled table is retained as fallback.
- **/mm/mill** differs strongly by resource (mm_1 ≈ 5.80 s vs mm_2 ≈ 14.40 s) but mm_2 has n=4 (< 10 gate) → pooled table kept (binding decision: mm_2 pooled into /mm/mill).
- **/ov/burn** ov_2 mean (47.03 s) is inflated by the single 218.69 s outlier; ov_1 is tight (26.79 s, std 5.27). Pooled weibull kept (outlier is real variability).
- **/wt** wt_1 (26.20 s) vs wt_2 (29.50 s): a ~3.3 s offset, both tight. **Pooled empirical table kept** (orchestrator-confirmed) — the offset is small relative to the process mean and the variant step lists already assign resources.
- All other cells are below the n ≥ 10 gate or single-resource; pooled per-activity estimates stand.

## 4. Arrival / release process (final, unchanged)

**Model: `two_regime_bursts`** — open, bursty release process (no WIP cap, no completion trigger).

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size | 14 | categorical {1:0.5714, 2:0.0714, 4:0.1429, 5:0.0714, 6:0.0714, 9:0.0714} | 2.714 | 2.714 | 2.525 | 2.525 | — (Poisson(2.714) fallback p=0.081; geometric rejected p=0.033) | ⚠️ empirical (N<30) |
| intra_burst_iat | 24 | empirical_quantiles (21 pts) | 2.4435 | 2.4435 | 2.381 | 2.381 | — (Exp(λ=0.4092/s) fallback p=0.228) | ⚠️ empirical (N<30) |
| inter_burst_gap | 13 | empirical_quantiles (21 pts) | 394.6721 | 394.6721 | 357.469 | 357.469 | — (Exp(λ=0.002534/s) fallback p=0.445) | ⚠️ empirical (N<30) |

**Segmentation (re-verified from raw log):** 38 releases → 37 IATs; empty window (9.873, 32.267) s; threshold 17.849 s (geometric midpoint) → 14 bursts / 24 intra-burst IATs / 13 gaps; burst sizes [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1], sum 38. Any threshold inside the empty window gives the identical segmentation.

**Simulator-readiness:**
- Cycle: release `initial_burst` at t0 → wait `inter_burst_gap` → release `burst_size` cases spaced by `intra_burst_iat` → repeat.
- **`initial_burst` in the spec** (same categorical as `burst_size`): the observed process starts with a burst at t0 (first release 15:24:34, no leading gap), so the simulator must not wait a gap before the first burst.
- Rate consistency: empirical 38 / 5,943.7 s = 0.00639 /s; model E[k]/(E[gap] + (E[k]−1)·E[intra]) = 2.714 / (394.67 + 1.714·2.444) = 0.00680 /s (6 % higher — expected, since E[1/X] ≠ 1/E[X] for the gap; acceptable).
- The mixed mean IAT (140.3 s) is **not** used anywhere as a model input.
- Longest gap (1,336.6 s) and largest burst (9) are single observations; the empirical tables reproduce them exactly — the safest choice at this sample size.

## 5. Failure probabilities (final, unchanged)

Laplace-smoothed point estimates p = (k+1)/(n+2) in the spec; 95 % upper bounds (rule of three for k=0, Clopper–Pearson for k>0). 9 failures over 461 instances (7× HTTP 418, 2× HTTP 401).

| Activity | n | k | Laplace (spec) | 95 % UB |
|---|---|---|---|---|
| /wt/pick_up_and_transport | 41 | 4 | 0.1163 | ≈0.167 |
| /hbw/store_empty_bucket | 37 | 2 | 0.0769 | ≈0.16 |
| /hbw/unload | 38 | 2 | 0.075 | ≈0.117 |
| /vgr/pick_up_and_transport | 127 | 1 | 0.0155 | ≈0.023 |
| /ov/burn | 33 | 0 | 0.0286 | 0.091 |
| /hw/human_review | 30 | 0 | 0.0313 | 0.10 |
| /mm/deburr | 25 | 0 | 0.037 | 0.12 |
| /sm/transport | 21 | 0 | 0.0435 | 0.143 |
| /mm/mill | 19 | 0 | 0.0476 | 0.158 |
| /sm/sort | 16 | 0 | 0.0556 | 0.188 |
| /hbw/get_empty_bucket | 15 | 0 | 0.0588 | 0.20 |
| /hbw/store | 14 | 0 | 0.0625 | 0.214 |
| /ov/temper | 14 | 0 | 0.0625 | 0.214 |
| /mm/drill | 7 | 0 | 0.1111 | 0.429 |
| /pm/punch_recesses | 5 | 0 | 0.1429 | 0.60 |
| /pm/punch_ribbing | 5 | 0 | 0.1429 | 0.60 |
| /dm/cylindrical_drill | 4 | 0 | 0.1667 | 0.75 |
| /dm/lower | 4 | 0 | 0.1667 | 0.75 |
| /mm/transport_from_to | 3 | 0 | 0.2 | 1.0 |
| /pm/punch_gill | 3 | 0 | 0.2 | 1.0 |

`on_failure='retry'` for all activities; `abandonment_probability=0.5` (Laplace 4/8; raw 3/7) on /hbw/unload, /vgr/pick_up_and_transport, /wt/pick_up_and_transport — the three activities with observed failures that can lead to case abandonment.

## 6. Near-zero / zero-duration clusters

Re-scanned all 461 instances for sub-second durations:
- **/hw/human_review:** 6 zero + 0.109 / 0.55 / 0.986 s — event-driven green-button step, already handled (kept with its n=24 nonzero quantile table; 20 % zero-time fraction documented).
- **/hbw/unload:** two 0.016 s rows (WF_102_17, WF_104_9) — these are the failed 401 attempts, excluded with the 9 failed instances (censored), not data defects.
- **No other near-zero clusters exist.** No data-defect removals were performed.

## 7. Planned vs observed sanity check

Observed means vs `planned_operation_time` (nominal constant per activity):

| Activity | Observed mean | Planned | Ratio | Comment |
|---|---|---|---|---|
| /ov/temper | 52.69 | 56 | 0.94 | close |
| /mm/deburr | 14.39 | 14 | 1.03 | close |
| /dm/lower | 13.93 | 14 | 1.00 | close |
| /vgr/pick_up_and_transport | 37.94 | 40 | 0.95 | close |
| /hbw/get_empty_bucket | 39.40 | 46 | 0.86 | ok |
| /hbw/store | 37.73 | 46 | 0.82 | ok |
| /hbw/store_empty_bucket | 36.82 | 47 | 0.79 | ok |
| /pm/punch_gill | 27.75 | 35 | 0.79 | ok |
| /hbw/unload | 39.87 | 52 | 0.77 | ok |
| /dm/cylindrical_drill | 30.82 | 47 | 0.66 | low |
| /pm/punch_ribbing | 24.75 | 39 | 0.63 | low |
| /pm/punch_recesses | 23.35 | 39 | 0.60 | low |
| /mm/drill | 11.13 | 22 | 0.51 | low (n=7) |
| /ov/burn | 34.15 | 222 | 0.15 | planned is nominal worst-case; 218.69 s outlier is the only near-planned value |
| /wt/pick_up_and_transport | 27.45 | 22 | 1.24 | high |
| /sm/transport | 19.87 | 15 | 1.33 | high |
| /mm/transport_from_to | 15.67 | 12 | 1.31 | high (n=3) |
| /sm/sort | 14.11 | 12 | 1.18 | high |
| /mm/mill | 7.61 | 5 | 1.52 | high — bimodal by resource (mm_1 ≈ 5.8 s, mm_2 ≈ 14.4 s) |

No fitted mean is inconsistent with the planned time in a way that indicates a data error; deviations are systematic (planned times are nominal, not measured) and the observed distributions are the deliverable.

## 8. Changes made in this review

1. **`arrivals`:** added `initial_burst` (categorical, same values/probs as `burst_size`, n=14) — the observed process starts with a burst at t0; without it the simulator would wait a full inter-burst gap before the first release. All other arrival fields unchanged (empirical quantile tables primary; exponential/Poisson documented as fallbacks).
2. **`activities` (initial review):** no changes — all 20 distributions verified verbatim against the fitting gate.
3. **`assumptions`:** appended entries documenting the review outcome (re-verification, near-zero scan, planned-vs-observed, arrival initial-burst semantics).

### Phase 4 follow-up (orchestrator-confirmed, applied in this run)

4. **`activities` — /vgr/pick_up_and_transport:** switched from the pooled empirical table to **per-resource empirical distributions** in a new `resource_durations` field: vgr_1 (n=84, mean 36.5033 s, std 13.8229 s, bimodal) and vgr_2 (n=42, mean 40.8278 s, std 4.2253 s, tight). Both cells pass n ≥ 10 and the variant step lists pin each /vgr occurrence to a resource, so the simulator samples the pinned resource's table. The pooled table (n=126) is retained in `duration` as fallback for unpinned dispatch.
5. **`activities` — 7 triangular-fallback activities (n<10):** /mm/drill (7), /pm/punch_ribbing (5), /pm/punch_recesses (5), /dm/cylindrical_drill (4), /dm/lower (4), /mm/transport_from_to (3), /pm/punch_gill (3) — replaced the triangular(min, median, max) fallbacks with **empirical quantile tables (ECDF, 21-point grid)** to preserve the observed spread (e.g. /mm/drill std 5.46 s vs 2.42 s under the triangle). ECDF tables verified against the fitting tool's empirical stats (mean/std/min/max match exactly); means unchanged. Deliberate, user-confirmed override of the gate's N<10 default.
6. **`assumptions`:** appended 2 entries documenting the follow-up decisions.

**Explicitly NOT changed (per orchestrator):** /wt stays pooled; /ov/burn keeps its weibull_min fit with the 218.69 s outlier; /hbw/unload keeps triang; arrivals keep the two-regime burst/gap process with initial_burst.

## 9. QUESTIONS FOR USER — RESOLVED

1. **/vgr resource split:** ✅ **Resolved — per-resource distributions applied** (vgr_1 empirical n=84, vgr_2 empirical n=42) in `resource_durations`; pooled table retained as fallback.
2. **/wt offset:** ✅ **Resolved — keep pooled** (wt_1/wt_2 ~3.3 s offset accepted; variant step lists assign resources).
3. **Triangular fallbacks (n<10):** ✅ **Resolved — replaced with empirical ECDF tables** despite n<10, to preserve observed spread.
4. **/ov/burn planned time:** treated as nominal worst-case (no change requested; the 218.69 s outlier is the only near-planned observation and is kept).
