# Inter-Arrival Times Report — fischertechnik_lab_B (run wild-axiomatic-pelican)

## 1. Sample construction

- **Release time per case** = `scheduled.ts` of the first `/hbw/unload` instance (per extraction plan §3.1). Verified: for all 38 cases the earliest timestamp in the log equals the first `/hbw/unload` scheduled timestamp (0 mismatches).
- **38 release times**, 37 inter-release times (IATs). No censoring (0 right/left-censored cases); early-exit cases are included — release is unaffected by later exit.
- Window of releases: 2021-06-30 15:24:34 → 17:03:37 UTC (span first→last release 5,943.7 s; IAT span 5,189.4 s).

## 2. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| n | 37 |
| Mean | 140.254 |
| Std | 280.417 |
| CV | 1.999 |
| Min | 0.563 |
| Median | 3.188 |
| Max | 1,336.649 |

The high CV (≈ 2.0) and the median (3.2 s) far below the mean (140.3 s) signal a strongly non-exponential, multi-regime arrival process. **The mixed mean IAT (140.3 s) is not used as a model input** — it is a meaningless blend of the two regimes.

## 3. Regime decomposition and threshold verification

Sorted IATs show a **clean empty window between 9.873 s (largest intra-burst IAT) and 32.267 s (smallest gap)** — no IAT falls in (9.873, 32.267). The two regimes are therefore perfectly separable.

- **Threshold chosen: 17.849 s** (geometric midpoint of the empty window, √(9.873 × 32.267)).
- **Verification:** any threshold in the open interval (9.873, 32.267) yields the identical segmentation. Sensitivity check at the plan's suggested 60–120 s range: thresholds of 60/90/120 s would *misclassify* the 32.267 s and 61.95 s IATs as intra-burst, merging two true bursts (13 or 12 bursts instead of 14). The 17.849 s threshold is the only choice consistent with the observed bimodality and with the plan's expected burst structure (14 bursts).

| Regime | n | Mean (s) | Median (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| Intra-burst IAT | 24 | 2.444 | 1.443 | 2.381 | 0.975 | 0.563 | 9.873 |
| Inter-burst gap | 13 | 394.672 | 294.136 | 357.469 | 0.906 | 32.267 | 1,336.649 |

Gap-to-burst mean ratio ≈ 161×.

## 4. Extracted distributions

### 4.1 Burst size (n = 14 bursts, sizes sum to 38)

Observed sizes: [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1] — range 1–9, mean 2.714, variance 6.374.

Empirical (ECDF) distribution — **used in the spec**:

| Size | 1 | 2 | 4 | 5 | 6 | 9 |
|---|---|---|---|---|---|---|
| P | 0.5714 | 0.0714 | 0.1429 | 0.0714 | 0.0714 | 0.0714 |

Fit diagnostics (small sample, n = 14): geometric(p = 0.368) KS = 0.368, p = 0.033 (rejected); Poisson(λ = 2.714) KS = 0.325, p = 0.081 (not rejected, but coarse). Given n = 14, the empirical categorical is preferred over any parametric form.

### 4.2 Intra-burst inter-release time (n = 24)

Mean 2.444 s, median 1.443 s, CV 0.975.

- **Exponential(λ = 0.4092 /s)**: KS = 0.206, p = 0.228 — acceptable.
- Lognormal(σ = 0.842, μ = 0.517): KS = 0.121, p = 0.833 — also acceptable.

The spec stores the empirical quantile table (21 quantiles, 5% spacing) as the primary representation; the exponential fit is a valid simple alternative (CV ≈ 1 supports it).

### 4.3 Inter-burst gap (n = 13)

Mean 394.672 s, median 294.136 s, CV 0.906.

- **Exponential(λ = 0.002534 /s)**: KS = 0.228, p = 0.445 — acceptable.
- Lognormal(σ = 0.957, μ = 5.592): KS = 0.204, p = 0.580 — also acceptable.

The spec stores the empirical quantile table (21 quantiles, 5% spacing) as the primary representation; the exponential fit is a valid simple alternative.

## 5. Chosen model and rationale

**Model: `two_regime_bursts`** (open, bursty release process — no WIP cap, no completion trigger, per control_policies.release_rule = "open (bursty releases)").

Structure:
1. Wait an **inter-burst gap** (empirical quantiles, mean 394.67 s).
2. Release a **burst of k cases** (empirical categorical, mean 2.714).
3. Within the burst, space the k releases by **intra-burst IATs** (empirical quantiles, mean 2.44 s).

Why not the alternatives:
- **Single renewal/exponential on the mixed mean (140.3 s)**: would destroy the burst structure — 65% of releases arrive within ~10 s of a sibling, while 35% arrive after minutes-long gaps. A single exponential cannot represent this (CV 2.0, empty IAT window).
- **WIP-controlled**: no WIP cap or completion trigger exists in the control policies; releases are open.

## 6. Small-sample caveats

- 14 bursts / 13 gaps / 24 intra-burst IATs — all fits are coarse. Empirical (ECDF) representations are used in the spec; parametric fits above are provided as diagnostics and simple alternatives.
- The largest gap (1,336.6 s) and largest burst (9) are single observations; the empirical tables reproduce them exactly, which is the safest choice at this sample size.
- Overall release rate: 38 cases / 5,943.7 s ≈ 0.00639 cases/s (≈ 1 case per 156 s on average), consistent with the two-regime means (E[rate] = E[k]/(E[gap] + (E[k]−1)·E[intra]) ≈ 2.714/(394.67 + 1.714·2.444) ≈ 0.00673 /s).

## 7. Assumptions

1. Release time = first `/hbw/unload` scheduled timestamp (verified equal to earliest log timestamp for all 38 cases).
2. Segmentation threshold 17.849 s = geometric midpoint of the empty IAT window (9.873, 32.267); any threshold in that window gives the identical 14-burst segmentation.
3. The first release (15:24:34) starts the first burst; no pre-window arrivals are assumed (initial_state.wip_at_start = 0).
4. Empirical quantile tables are the primary distribution representation due to small samples; parametric fits (exponential for both IAT regimes, geometric/Poisson for burst size) are diagnostics only.
