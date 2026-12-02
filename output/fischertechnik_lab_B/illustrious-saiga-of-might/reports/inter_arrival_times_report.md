# Inter-Arrival Times Report — Fischertechnik Lab B (E4)

**Data:** `eventlog_cleaned.parquet`, 38 cases, window 2021-06-30 15:24:34 → 17:03:37 UTC (5,943.7 s).
**Release time per case:** earliest `time:timestamp` (first `scheduled` row). All 38 cases used, including the 3 failure-only cases (WF_102_16, WF_102_17, WF_104_9) — arrivals are real system inputs. No censored cases to exclude (`excluded_from_estimation` empty).
**First release** is exactly at t0 = window start (offset 0.0 s); 37 IATs from 38 releases. Last release at t0 + 5,189.4 s.

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value |
|---|---|
| n IATs | 37 |
| Mean | 140.254 s |
| Std | 280.417 s |
| CV | 1.999 |
| Median | 3.188 s |
| Min | 0.563 s |
| Max | 1,336.649 s |

The overall mean IAT (140.3 s) **mixes two regimes and must not be used** as a single arrival rate (it would understate peak load by ~160×). The CV ≈ 2.0 and the 161.5× gap-to-burst ratio confirm a two-regime structure.

## 2. Regime decomposition (re-derived from raw timestamps)

Burst segmentation re-derived independently from the 38 raw release timestamps using the tool's threshold (17.849 s): **no IAT falls in the 10–30 s ambiguity zone** (max intra-burst IAT = 9.873 s, min inter-burst gap = 32.267 s), so the segmentation is unambiguous and **matches the topology report exactly**: 14 bursts, sizes [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1].

Burst start times (s from t0): 0.0, 862.5, 2212.2, 2696.0, 2779.7, 2973.1, 3212.3, 3401.9, 3926.6, 3970.1, 4264.3, 4463.7, 4886.9, 5189.4.

### 2.1 Burst IATs (within burst) — n = 24

| Statistic | Value |
|---|---|
| Mean | 2.444 s |
| Std | 2.381 s |
| CV | 0.975 |
| Median | 1.443 s |
| Min / Max | 0.563 / 9.873 s |

Values: 1.371, 1.112, 1.315, 0.888, 0.967, 0.563, 0.704, 0.706, 1.844, 0.752, 6.696, 1.708, 2.329, 1.515, 5.856, 0.652, 5.388, 9.873, 4.222, 0.624, 0.650, 3.006, 2.716, 3.188.

**Recommended form:** `empirical_quantiles` (21-point quantile table, as written to the spec). CV ≈ 1.0 is consistent with exponential, but with n = 24 and a right tail (max 9.87 s ≈ 4× mean) the empirical table is safer; a parametric exponential (scale 2.444 s) is an acceptable fallback. **Provisional (n < 15? no — n = 24, but tail is thin; treat tail quantiles as provisional).**

### 2.2 Gap IATs (between bursts) — n = 13

| Statistic | Value |
|---|---|
| Mean | 394.672 s |
| Std | 357.469 s |
| CV | 0.906 |
| Median | 294.136 s |
| Min / Max | 32.267 / 1,336.649 s |

Values: 858.66, 1,336.65, 478.22, 61.95, 193.35, 239.22, 189.61, 524.73, 32.27, 294.14, 199.43, 423.18, 299.32.

**Recommended form:** `empirical_quantiles` (21-point quantile table, as written to the spec). CV ≈ 0.91 is exponential-like, but **n = 13 < 15 → any parametric fit (exponential scale 394.7 s, lognormal, gamma) is PROVISIONAL**; the empirical table is the primary recommendation. Gaps were **not** dropped as outliers — the 1,336.6 s gap is a real part of the arrival process.

### 2.3 Burst sizes — n = 14

| Statistic | Value |
|---|---|
| Mean | 2.714 |
| Std | 2.038 |
| Min / Max | 1 / 9 |
| n | 14 |

Categorical distribution (as written to the spec):

| Size | 1 | 2 | 4 | 5 | 6 | 9 |
|---|---|---|---|---|---|---|
| Count | 8 | 1 | 2 | 1 | 1 | 1 |
| Prob | 0.5714 | 0.0714 | 0.1429 | 0.0714 | 0.0714 | 0.0714 |

**Recommended form:** `categorical` (empirical frequencies). **n = 14 < 15 → PROVISIONAL.** A Poisson(λ = 2.714) fit is a plausible smooth alternative (mean matches by construction) but is unverified here (goodness-of-fit check could not be executed in this environment — see note below); the empirical categorical is the primary recommendation.

## 3. Chosen model and why

**Model: `two_regime_bursts`** (spec section `arrivals` written via `draft_arrivals_spec`):
- `burst_size`: categorical, values [1, 2, 4, 5, 6, 9], probs [0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714], mean 2.714, n = 14.
- `intra_burst_iat`: empirical_quantiles, mean 2.4435 s, n = 24.
- `inter_burst_gap`: empirical_quantiles, mean 394.6721 s, n = 13.

Rationale:
1. `extract_inter_arrival_times` detected `regime = two_regime` (log-separation 0.882, gap/burst ratio 161.5×); independent re-derivation from raw timestamps reproduces the topology's segmentation exactly (14 bursts, mean burst IAT 2.4 s / cv 0.98, mean gap 394.7 s / cv 0.91, max gap 1,337 s, burst sizes 1–9 / mean 2.7).
2. `control_policies.release_rule` = "open (bursty releases)" — no WIP cap or completion trigger, so `wip_controlled` is not applicable.
3. A single renewal/Poisson model with the mixed mean (140.3 s) is wrong: it would spread 38 arrivals uniformly over the window instead of reproducing the observed 14-burst structure (peak load up to 9 cases within ~10 s).
4. No observed arrival times are replayed; the spec contains only distribution parameters.

## 4. Assumptions and notes (autonomous mode)

1. **Release time = earliest `time:timestamp` per case** (first `scheduled` row), per the log schema's `enabled_value = scheduled`. This equals the case's entry into the system, not the first service start (which is delayed by queueing at /hbw/unload).
2. **First release at t0** (offset 0.0 s): the first case is not left-censored; it is a genuine arrival at window start. No `initial_burst` parameter was added — the first burst (size 4) is drawn from the same `burst_size` distribution at simulation start.
3. **Segmentation threshold 17.849 s** (tool-derived, between max burst IAT 9.873 s and min gap 32.267 s). The 10–30 s zone is empty, so the result is robust to any threshold in that range.
4. **Goodness-of-fit caveat:** the environment's scipy `kstest` is broken (signature bug), so parametric KS checks for exponential/lognormal/gamma could not be executed. Per the small-sample policy (n = 13 gaps, n = 14 burst sizes < 15), the spec therefore uses **empirical quantiles / categorical** forms, which need no fit validation. Any later parametric substitution must be flagged provisional and re-checked with a working KS test.
5. **No gaps dropped:** the 1,336.6 s gap and all other gaps are retained as real arrival-process behavior (statistics policy: no outlier removal without a documented data defect).

## 5. QUESTIONS FOR USER

1. **First burst at t0:** the first case arrives exactly at window start (burst of 4). Should the simulation start with this observed first burst (size 4, intra-burst IATs 1.37/1.11/1.32 s), or should the first burst also be drawn randomly from the `burst_size` distribution? (Spec currently: random draw, no `initial_burst` override.)
2. **Empirical vs parametric:** with n = 13 gaps and n = 14 burst sizes, the spec uses empirical quantiles/categorical. Is that acceptable, or do you prefer parametric fits (exponential for gaps, Poisson for burst sizes) flagged provisional, to be re-validated once a working KS test is available?
3. **Burst-size support:** the empirical categorical has zero probability for sizes 3, 7, 8 (never observed). Should the model allow those sizes (e.g., via a Poisson(2.714) fallback) or strictly reproduce the observed support {1, 2, 4, 5, 6, 9}?
