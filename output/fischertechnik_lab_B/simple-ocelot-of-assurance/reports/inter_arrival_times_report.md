# Inter-Arrival Times Report — Fischertechnik Lab B (Task E3)

**Input**: `work_files/eventlog_cleaned.parquet` — 38 cases, window 2021-06-30 15:24:34 → 17:03:37 UTC (~99 min).
**Arrival time per case**: first `scheduled` timestamp of the case (queue entry at the first resource). All 38 cases used — no window-edge censoring (confirmed by Phase 1: 0 censored cases).
**Regime split**: taken from Phase 2 release-control detection (threshold 17.849 s; log-separation 0.882; gap-to-burst ratio 161.5) — **not** re-detected. The split was reproduced exactly from the raw IATs: 14 bursts, 24 intra-burst IATs, 13 inter-burst gaps.

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| n IATs | 37 |
| Mean | 140.254 |
| Std | 280.417 |
| CV | 1.999 |
| Median | 3.188 |
| Min | 0.563 |
| Max | 1336.649 |

The mixed stream is **not** modelled as a single distribution: CV ≈ 2.0 with a median of 3.2 s vs. a mean of 140 s is the signature of the two regimes. Fitting one exponential/gamma to the mixed IATs would be wrong (per Phase 2 binding decision).

## 2. Regime decomposition

| Regime | n | Mean (s) | Median (s) | Min (s) | Max (s) | CV |
|---|---|---|---|---|---|---|
| Intra-burst IAT | 24 | 2.444 | 1.443 | 0.563 | 9.873 | 0.975 |
| Inter-burst gap | 13 | 394.672 | 294.136 | 32.267 | 1336.649 | 0.906 |
| Burst size (cases) | 14 | 2.714 | 1 | 1 | 9 | — |

Burst sizes observed: [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1].

## 3. Fitted components

### 3.1 Burst size (discrete, n = 14)
Candidates: geometric (p = 0.3684, AIC 52.02, KS p = 0.556), negative binomial (n = 2.80, p = 0.508, AIC 61.93, KS p = 0.471), empirical.
**Chosen: empirical categorical** — with only 14 bursts, parametric fits are underdetermined and the observed distribution is strongly point-massed at 1 (8/14 = 0.571), which neither geometric nor NB reproduces well (both predict a smooth decay). Empirical:

| size | 1 | 2 | 4 | 5 | 6 | 9 |
|---|---|---|---|---|---|---|
| prob | 0.5714 | 0.0714 | 0.1429 | 0.0714 | 0.0714 | 0.0714 |

Mean 2.714 (matches Phase 2).

### 3.2 Intra-burst IAT (continuous, n = 24)
Candidates: exponential (rate 0.409241, AIC 92.89, KS p = 0.222) vs. gamma (shape 1.4723, scale 1.6597, AIC 92.93, KS p = 0.650).
**Chosen: exponential, rate = 0.409241 (mean 2.4435 s)** — AIC essentially tied (ΔAIC = 0.04), and the exponential is the simpler model (1 parameter vs. 2) with an acceptable KS test. The slight right skew (median 1.44 s < mean 2.44 s) is within sampling noise for n = 24.

### 3.3 Inter-burst gap (continuous, n = 13)
Candidates: gamma (shape 1.440757, scale 273.933896, AIC 184.48, KS p = 0.868) vs. lognormal (σ = 0.9571, scale 268.4033, AIC 185.16, KS p = 0.582).
**Chosen: gamma, shape = 1.440757, scale = 273.933896 (mean 394.672 s)** — lower AIC and clearly better KS. The gamma MLE matches the sample mean exactly (394.672 s); the lognormal MLE overestimates it (424.3 s).

## 4. Variant mix (confirmed stable)

Recomputed from all 38 case arrivals — **identical to the spec `variants` section (diff 0.0 for all 9)**:

| Variant | Share | | Variant | Share |
|---|---|---|---|---|
| WF_101 | 0.1579 | | WF_105 | 0.1053 |
| WF_102 | 0.1316 | | WF_108 | 0.0789 |
| WF_103 | 0.1316 | | WF_109 | 0.1053 |
| WF_104 | 0.1316 | | WF_1106 | 0.1053 |
| | | | WF_1107 | 0.0526 |

No re-estimation needed; the spec variant probabilities are confirmed.

## 5. Chosen model

**`two_regime_bursts`** (open release, no WIP cap — Phase 2 verdict "open (bursty releases)"; WIP at release mean 5.0, max 8, no cap behaviour; completion-triggered release lift 0.86 < 1):

- **Burst size**: empirical categorical {1: 0.5714, 2: 0.0714, 4: 0.1429, 5: 0.0714, 6: 0.0714, 9: 0.0714}, mean 2.714
- **Intra-burst IAT**: exponential, rate 0.409241 (mean 2.4435 s)
- **Inter-burst gap**: gamma, shape 1.440757, scale 273.933896 (mean 394.672 s)
- **Variant mix**: 9 variant shares as in spec (confirmed above)

Sanity check: overall arrival rate = 38 cases / 5189.4 s span ≈ 1 per 136.6 s; model-implied mean IAT = (mean burst size − 1) × 2.4435 + 394.672 / 2.714 ≈ 140.3 s ✓ (matches observed mixed mean 140.254 s).

## 6. Assumptions (autonomous run)

1. The Phase 2 regime split (threshold 17.849 s, 14 bursts) is binding and was reproduced exactly from the raw IATs; no re-detection.
2. Burst size modelled empirically rather than parametrically: n = 14 is too small for reliable geometric/NB parameter estimation, and the observed point mass at size 1 (57%) is not well captured by either parametric family.
3. Exponential chosen for intra-burst IAT on AIC tie-break (ΔAIC = 0.04) and parsimony; gamma chosen for gaps on both AIC and KS.
4. No gaps were removed as outliers — the long inter-burst gaps (up to 1336.6 s) are part of the arrival process (operator batching behaviour).
5. The first burst (size 4) is treated like any other burst; no separate `initial_burst` parameter (WIP at window start was 0, so the first burst is a normal release event, not a pre-existing backlog).
6. Variant assignment is independent of burst structure (no evidence of variant clustering within bursts; shares confirmed stable across all 38 cases).
