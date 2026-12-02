# Distribution Fitting Report — Fischertechnik Lab

**Window:** 2021-07-06 15:08:27.914 → 16:01:31.117 UTC (T ≈ 3183.2 s)
**Population:** 192 activity instances (184 successful, 8 failed); 18 cases, 9 variants, 20 activities, 15 machines (9 classes).
**Scope:** review and finalise every distribution in spec `activities` (20 service-time + 20 failure-probability) and `arrivals` (3 components). All numbers re-verified against the raw parquet before finalising.

---

## 1. Fitting gate (restated)

A **parametric** family is used only if **all** hold:
- N ≥ 30;
- theoretical mean within **15 %** and std within **25 %** of the empirical moments;
- p99 ≤ 2 × observed max;
- the parametric-bootstrap KS test (Lilliefors-type: parameters re-estimated in every bootstrap sample) does not reject at 5 %.

Otherwise the **empirical quantile table** (inverse-CDF sampling) is used, or **triangular(min, median, max)** for N < 10. A fallback is **never** replaced by a rejected parametric fit, and **no** distribution is replaced by its mean — variability is preserved.

**Result:** with n ≤ 50 per activity, **no parametric fit passed the gate** for any service time. Every service-time distribution is therefore an empirical quantile table or a bounded triangular fallback. The same applies to the three arrival components (all n ≤ 11).

**Reviewer rule for the N < 10 triangular fallbacks** (applied uniformly): a triangular fallback is **kept only if its theoretical mean is within 15 % of the empirical mean** (the same mean gate used for parametric fits). If the theoretical mean fails that gate, the fallback is replaced by the empirical quantile table (the gate's preferred fallback over triangular). Triangular std deviations are documented as residual risks but do not trigger replacement — the mean is the primary throughput anchor and N < 10 fallbacks are inherently approximate.

---

## 2. Service-time distributions (spec `activities`)

`Fit mean` / `Fit std` = moments of the distribution actually sampled. For empirical quantile tables these equal the empirical moments by construction (the inverse-CDF table reproduces the sample exactly). For triangular fallbacks these are the theoretical moments `loc + scale·(c+1)/3` and `scale·√((c²−c+1.5)/18)`. `KS p (bootstrap)` = n/a for every row (no parametric fit reached the KS gate).

| Parameter (activity) | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 ⚠️ | empirical_quantiles (dm pool) | 19.000 | 19.000 | 5.997 | 5.997 | n/a | fallback (pool, n<5) |
| /dm/lower | 4 ⚠️ | empirical_quantiles (dm pool) | 19.000 | 19.000 | 5.997 | 5.997 | n/a | fallback (pool, n<5) |
| /hbw/get_empty_bucket | 14 ⚠️ | empirical_quantiles (hbw_1 pool) | 37.260 | 37.260 | 4.699 | 4.699 | n/a | fallback (pool) |
| /hbw/store | 14 ⚠️ | empirical_quantiles (hbw_1 pool) | 37.260 | 37.260 | 4.699 | 4.699 | n/a | fallback (pool) |
| /hbw/store_empty_bucket | 13 ⚠️ | empirical_quantiles | 39.429 | 39.429 | 3.852 | 3.852 | n/a | fallback (emp. quantile) |
| /hbw/unload | 16 ⚠️ | empirical_quantiles | 39.292 | 39.292 | 5.798 | 5.798 | n/a | fallback (emp. quantile) |
| /hw/human_review | 14 ⚠️ | empirical_quantiles | 13.996 | 13.996 | 19.210 | 19.210 | n/a | fallback (emp. quantile) |
| /mm/deburr | 9 ⚠️ | triang | 14.463 | 14.500 | 0.361 | 0.266 | n/a | fallback (triang N<10) |
| /mm/drill | 6 ⚠️ | empirical_quantiles (mm-thin pool) | 13.917 | 13.917 | 5.156 | 5.156 | n/a | fallback (pool) |
| /mm/mill | 6 ⚠️ | empirical_quantiles ¹ | 6.672 | 6.672 | 3.805 | 3.805 | n/a | fallback (emp. quantile) |
| /mm/transport_from_to | 6 ⚠️ | empirical_quantiles (mm-thin pool) | 13.917 | 13.917 | 5.156 | 5.156 | n/a | fallback (pool) |
| /ov/burn | 13 ⚠️ | empirical_quantiles | 30.144 | 30.144 | 6.665 | 6.665 | n/a | fallback (emp. quantile) |
| /ov/temper | 5 ⚠️ | triang | 51.537 | 51.536 | 0.056 | 0.042 | n/a | fallback (triang N<10) |
| /pm/punch_gill | 5 ⚠️ | empirical_quantiles (pm pool) | 25.909 | 25.909 | 3.411 | 3.411 | n/a | fallback (pool) |
| /pm/punch_recesses | 5 ⚠️ | empirical_quantiles (pm pool) | 25.909 | 25.909 | 3.411 | 3.411 | n/a | fallback (pool) |
| /pm/punch_ribbing | 5 ⚠️ | empirical_quantiles (pm pool) | 25.909 | 25.909 | 3.411 | 3.411 | n/a | fallback (pool) |
| /sm/sort | 6 ⚠️ | empirical_quantiles ² | 50.146 | 50.146 | 95.827 | 95.827 | n/a | fallback (emp. quantile) |
| /sm/transport | 9 ⚠️ | triang | 17.523 | 18.073 | 3.011 | 1.895 | n/a | fallback (triang N<10) |
| /vgr/pick_up_and_transport | 50 | empirical_quantiles | 41.965 | 41.965 | 12.795 | 12.795 | n/a | fallback (emp. quantile) |
| /wt/pick_up_and_transport | 14 ⚠️ | empirical_quantiles | 27.377 | 27.377 | 1.546 | 1.546 | n/a | fallback (emp. quantile) |

¹ **Changed this review** — see §4. ² Already an empirical quantile table (durations agent overrode the tool's triang fallback for the same reason).

⚠️ = N < 30 (thin sample; wide uncertainty). Only `/vgr/pick_up_and_transport` (n = 50) reaches the parametric N threshold, and even it failed the bootstrap KS gate (norm/lognorm/gamma all rejected), so it too uses the empirical quantile table.

### Per-distribution verdicts

- **Pooled thin cells (dm, hbw_1, mm-thin, pm):** the pooled quantile tables were recomputed from the raw successful instances and match the spec verbatim (pm n=5, dm n=4, mm-thin n=6, hbw_1 n=14). Pooled means sit between the member means and inside the planned-time anchors. **Keep.**
- **/vgr/pick_up_and_transport (n=50):** largest group; vgr_1 (n=32, mean 42.64 s, max 88.38 s) is more variable than vgr_2 (n=18, mean 40.76 s, max 45.30 s) — consistent with vgr_1 being the contended FIFO machine. Pooled per the plan; no parametric fit passed the bootstrap KS gate. **Keep** the pooled empirical quantile table.
- **/hw/human_review (n=14):** heavy right tail (CV 1.37, 0.44–62.25 s; 8 of 14 ≤ 5.1 s, two at 47.8/62.3 s). No parametric fit passed the gate; the empirical quantile table preserves the observed fast/slow mixture. **Keep.**
- **/sm/sort (n=6):** the 245.7 s instance is a real observed value (no documented data defect) and is **kept**. The tool's triang fallback would imply a mean of 88.7 s vs the observed 50.1 s (77 % off) — a severe mis-representation. The empirical quantile table (mean 50.15 s, p80 13.95 s, p90 129.8 s) preserves both the typical ~12 s behaviour and the rare long event. **Keep** (already correct).
- **/mm/mill (n=6):** the tool's triang fallback (c=0.005911, loc=5.047, scale=9.39) has a theoretical mean of **8.20 s vs the empirical 6.67 s — 22.8 % off**, failing the 15 % mean gate, driven by the single 14.437 s outlier. Per the reviewer rule (and the /sm/sort precedent) it is **replaced by the empirical quantile table**. **Changed** — see §4.
- **/mm/deburr (n=9), /ov/temper (n=5), /sm/transport (n=9):** triangular fallbacks whose theoretical means are within 3.1 % of the empirical means (deburr 14.50 vs 14.46, temper 51.54 vs 51.54, transport 18.07 vs 17.52). Kept per the reviewer rule. Their theoretical stds are 26–37 % below the empirical stds — documented as a residual risk (§6), not a trigger for replacement. **Keep.**

### Cross-check against `planned_operation_time` (anchor only, not observed data)

`planned_operation_time` is constant per activity (24 distinct values) and is used **only** as a sanity anchor. Where planned and observed diverge strongly, the **observed data is kept** — the plan is a schedule estimate, not a measurement.

| Activity | Planned (s) | Observed mean (s) | Verdict |
|---|---|---|---|
| /dm/cylindrical_drill | 47 | 23.99 (pool 19.00) | ⚠ planned ≈ 2× observed; **observed kept** |
| /dm/lower | 14 | 14.01 | ✓ match |
| /hbw/get_empty_bucket | 46 | 37.06 (pool 37.26) | ✓ same order (~20 % below) |
| /hbw/store | 46 | 37.98 (pool 37.26) | ✓ same order |
| /hbw/store_empty_bucket | 47 | 39.43 | ✓ same order |
| /hbw/unload | 52 | 39.29 | ✓ same order |
| /hw/human_review | 102 | 13.996 | ⚠ planned ≈ 7× observed (human step, highly variable); **observed kept** |
| /mm/deburr | 14 | 14.46 | ✓ match |
| /mm/drill | 22 | 14.44 (pool 13.92) | ✓ within planned range |
| /mm/mill | 5 | 6.67 | ✓ within planned range |
| /mm/transport_from_to | 12 | 12.87 (pool 13.92) | ✓ match |
| /ov/burn | 222 | 30.14 | ⚠ planned ≈ 7× observed; **observed kept** |
| /ov/temper | 56 | 51.54 | ✓ close |
| /pm/punch_gill | 35 | 27.48 (pool 25.91) | ✓ same order |
| /pm/punch_recesses | 39 | 23.64 (pool 25.91) | ⚠ planned ~1.6× observed; **observed kept** |
| /pm/punch_ribbing | 39 | 27.39 (pool 25.91) | ✓ same order |
| /sm/sort | 12 | 50.15 (median 12.14) | ⚠ mean inflated by 245.7 s outlier; **median matches planned** |
| /sm/transport | 15 | 17.52 | ✓ within planned range |
| /vgr/pick_up_and_transport | 40 | 41.97 | ✓ within planned range (upper end) |
| /wt/pick_up_and_transport | 27 | 27.38 | ✓ within planned range |

**Documented divergences (data binding, kept):** `/ov/burn` (planned 222 s vs observed 30.1 s), `/hw/human_review` (planned 102 s vs observed 14.0 s), `/dm/cylindrical_drill` (planned 47 s vs observed 24.0 s / pool 19.0 s), `/pm/punch_recesses` (planned 39 s vs observed 23.6 s / pool 25.9 s), and `/sm/sort` (planned 12 s vs observed mean 50.1 s, median 12.1 s — the mean is outlier-driven, the median matches). In every case the observed data is retained.

---

## 3. Failure probabilities (spec `activities`)

Laplace-smoothed `(failures+1)/(n+2)` over **all 192 attempts** is the model input; raw frequencies are reported in the durations report. `on_failure: "retry"` for all 20 (authoritative retry-as-new-instance policy, both 418 and 401).

| Activity | Attempts | Failures | Raw p | Smoothed p (spec) |
|---|---|---|---|---|
| /vgr/pick_up_and_transport | 55 | 5 | 0.0909 | 0.1053 |
| /hbw/store_empty_bucket | 15 | 2 | 0.1333 | 0.1765 |
| /hbw/unload | 17 | 1 | 0.0588 | 0.1053 |
| all other 17 activities | 105 | 0 | 0.0000 | 1/(n+2) each |

All 20 smoothed values in the spec match `(f+1)/(n+2)` exactly. **Keep.** (The 401 on /hbw/unload failed at start with a 0.016 s duration — excluded from duration fitting, counted in the failure probability.)

---

## 4. Arrival distributions (spec `arrivals`, model = `two_regime_bursts`)

All three components are **provisional** (7 bursts / 11 intra-burst IATs / 6 gaps in a 53-min window). Parameters were re-verified against the raw release times (earliest `start` row per case, all 18 cases including the 3 window-cut cases whose release times are fully observed).

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size | 7 ⚠️ | categorical (empirical) | 2.571 | 2.571 | — | — | n/a | fallback (categorical, thin) |
| intra_burst_iat | 11 ⚠️ | empirical_quantiles | 1.589 | 1.589 | 1.440 | 1.440 | n/a | fallback (emp. quantile) |
| inter_burst_gap | 6 ⚠️ | triang | 377.458 | 397.58 | 280.866 | 189.40 | n/a | fallback (triang N<10) |

- **burst_size** — empirical categorical over the 7 observed bursts, sizes (8,1,1,2,2,3,1) → values [1,2,3,8], probs [0.4286, 0.2857, 0.1429, 0.1429], mean 2.571. The size-8 opening burst is a single observation (and possibly a window-start artifact — the window opens mid-burst). **Keep**, provisional.
- **intra_burst_iat** — 11 within-burst intervals (0.51–5.53 s, mean 1.59 s, CV 0.91); empirical quantile table preferred over a parametric fit given n = 11. **Keep**, provisional.
- **inter_burst_gap** — 6 between-burst gaps (93.4–800.0 s, mean 377.5 s, CV 0.74). Triangular fallback (c=0.291535, loc=93.406176, scale=706.550449). Theoretical mean 397.6 s is **5.3 %** above the empirical 377.5 s (within the 15 % mean gate) → **kept** per the reviewer rule. The theoretical std (189.4 s) is 33 % below the empirical (280.9 s) — the single 800 s gap (also the last-observed gap, possibly truncated by the window end) is not fully captured. Documented as the **weakest link** (§6). **Keep**, provisional.

The mixed mean IAT (134.2 s, n=17) is deliberately **not** modelled — it conflates the two regimes (CV 1.81 is a mixture artifact). The two-regime decomposition is unambiguous (gap/burst ratio ≈ 237×, log-separation 0.93).

---

## 5. Changes made to the spec

1. **`activities` → `/mm/mill`:** replaced the `triang` fallback (c=0.005911, loc=5.047, scale=9.39; theoretical mean 8.20 s, 22.8 % above the empirical 6.67 s) with the **empirical quantile table** (21 quantiles, 5.047–14.437 s, mean 6.6722, n=6). Rationale: the triang mis-represents the mean (fails the 15 % mean gate) due to the single 14.437 s outlier — the same treatment the durations agent already applied to `/sm/sort`. `source` updated to document the override.
2. **`assumptions`:** added four unambiguous SimPy sampling conventions so code generation is deterministic:
   - `empirical_quantiles`: `t = np.interp(u, quantile_probs, quantiles)`, `u ~ Uniform(0,1)`; bounded by `[quantiles[0], quantiles[-1]]`; the `mean` field is the empirical anchor and the sampled mean equals it by construction.
   - `triang` (/mm/deburr, /ov/temper, /sm/transport): sample `scipy.stats.triang(c, loc, scale).rvs()`; theoretical mean `loc + scale·(c+1)/3`, std `scale·√((c²−c+1.5)/18)`; for these three the theoretical mean is within 3.1 % of the empirical `mean` field. Notes that /mm/mill was **not** kept as triang (22.8 % off).
   - `categorical` (burst_size): `np.random.choice(values, p=probs)`.
   - `two_regime_bursts` loop: sample `burst_size` → release that many cases (first immediately, each subsequent after a fresh `intra_burst_iat` sample) → wait a fresh `inter_burst_gap` sample before the next burst; open system, no WIP cap, not completion-triggered; all three arrival distributions provisional.

No other spec values were changed — every other distribution, parameter, quantile, n, and failure probability was verified verbatim against the raw data and found correct.

---

## 6. Residual risks

1. **Thin samples everywhere (dominant risk).** 19 of 20 service-time groups have n < 30; 10 have n < 5 (pooled at class level). All carry wide uncertainty. `planned_operation_time` is the fallback anchor for calibration, but where it diverges from observed (see §2) the observed data is binding.
2. **Triangular-fallback std under-representation.** For the three kept triang service times and the inter-burst gap, the theoretical std is 26–37 % below the empirical std. The means are well-represented (≤ 5.3 %), so throughput is protected, but burst-timing and service-time *variance* is understated. If variance-sensitive KPIs (queue lengths, waiting-time tails) are critical, re-fit these four as empirical quantile tables once more data is available.
3. **Inter-burst gap is the weakest arrival link.** n = 6, CV 0.74, range 93–800 s; the 800 s gap is the last-observed gap and may be truncated by the window end. The triang is provisional for any horizon beyond the 53-min window.
4. **Burst structure may be a window artifact.** 7 bursts in 53 min; whether this is real batch-release behaviour or a window artifact is unresolved by the data. Modelled as real (per the autonomous decision) with the fitted 6-gap distribution — flagged provisional.
5. **Burst size 8 is a single observation** (the opening burst, possibly a window-start artifact). Kept at probability 1/7.
6. **Retry-policy discrepancy (carried from the plan).** The authoritative decision mandates retry-as-new-instance on failure, but the observed data shows cases skip the failed step or terminate (no same-activity re-instances after failure). The spec follows the authoritative decision; flagged for confirmation.
7. **No parametric fit passed the gate for any service time** — all are empirical/quantile or bounded-triang fallbacks. This is a data-size limitation, not a modelling defect; it means the service-time distributions are faithful to the observed sample but have limited extrapolation power.

---

## 7. Final state

- **`activities`:** 20 entries, all with `family`/`params`/`quantiles`/`mean`/`n`/`source` and Laplace-smoothed `failure_probability` + `on_failure: "retry"`. 17 empirical quantile tables, 3 triangular fallbacks (deburr, temper, transport). All `eligible_resources` exist in `resources`; all activity names referenced by `variants` and `control_policies` exist here. **No cross-section warnings.**
- **`arrivals`:** `two_regime_bursts` with `burst_size` (categorical), `intra_burst_iat` (empirical quantile), `inter_burst_gap` (triang), all `provisional: true`, plus model notes. **No cross-section warnings.**
- **`assumptions`:** 14 entries (10 original + 4 SimPy sampling conventions).

The spec is complete, self-consistent, and ready for SimPy code generation.
