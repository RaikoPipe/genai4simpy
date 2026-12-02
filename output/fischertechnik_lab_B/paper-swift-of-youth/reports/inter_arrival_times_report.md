# Inter-Arrival Times Report — Fischertechnik Lab B (paper-swift-of-youth)

**Phase 4 — E3: Arrival (release) process extraction**
**Data basis:** 38 cases (all released cases, including the 3 failure-terminated cases WF_102_16, WF_102_17, WF_104_9 — arrivals are real system inputs). Case arrival time = first `scheduled` timestamp of the case. Window: 2021-06-30 15:24:34 → 17:03:37 UTC (T ≈ 5,943.7 s). No gaps removed; no censored cases (initial WIP = 0, no case overlaps the window start).

---

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| Cases / IATs | 38 / 37 |
| Arrival span (first → last arrival) | 5,189.38 |
| Mean | 140.25 (95% CI 46.76 – 233.75) |
| Std | 280.42 |
| CV | 1.999 |
| Min / Median / Max | 0.563 / 3.188 / 1,336.649 |
| Zero IATs | 0 |

The very high CV (≈ 2.0) with a median (3.19 s) far below the mean (140.25 s) is the signature of a bursty arrival process: most IATs are seconds (within a burst), a minority are minutes (between bursts). A single exponential (or any single-regime) model would be wrong here.

## 2. Two-regime decomposition

Regime split at threshold 17.849 s (log-separation 0.882; gap-to-burst ratio 161.5 — regimes are cleanly separated).

### Intra-burst IAT (within a burst)
| Statistic | Value (s) |
|---|---|
| n | 24 |
| Mean | 2.444 (95% CI 1.438 – 3.449) |
| Std | 2.382 (CV 0.975) |
| Min / Median / Max | 0.563 / 1.443 / 9.873 |

### Inter-burst gap (between bursts)
| Statistic | Value (s) |
|---|---|
| n | 13 |
| Mean | 394.67 (95% CI 178.66 – 610.69) |
| Std | 357.47 (CV 0.906) |
| Min / Median / Max | 32.267 / 294.136 / 1,336.649 |

### Burst sizes
| Statistic | Value |
|---|---|
| n bursts | 14 |
| Mean size | 2.714 (95% CI 1.257 – 4.172) |
| Observed sizes | 4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1 |
| Categorical mix | 1: 0.5714, 2: 0.0714, 4: 0.1429, 5: 0.0714, 6: 0.0714, 9: 0.0714 |

### Regime-switch probabilities (empirical, n = 37 IATs)
- P(IAT is intra-burst) = 24/37 = 0.6486
- P(IAT is inter-burst gap) = 13/37 = 0.3514

## 3. Chosen model: `two_regime_bursts`

**Why:** `extract_inter_arrival_times` classified the process as `two_regime` (CV ≈ 2.0, gap/burst ratio ≈ 161.5, log-separation 0.882). The control policy confirms open release with no WIP cap (`release_rule: "open (bursty releases)"`), so `wip_controlled` is excluded, and the regime evidence rules out a plain `renewal` model.

**Model structure (as written to spec `arrivals`):**
1. Draw a burst size k from the categorical distribution above (mean 2.714, n = 14).
2. Release k cases: first case of the burst, then k−1 further cases spaced by `intra_burst_iat` (empirical quantiles, n = 24, mean 2.444 s).
3. Wait `inter_burst_gap` (empirical quantiles, n = 13, mean 394.67 s) before the next burst.

**Distribution choice:** empirical quantiles for both IAT regimes — with n = 24 and n = 13 the samples are too small to reliably identify a parametric family, and the quantile form preserves the observed skew (intra-burst max 9.87 s; gap max 1,336.6 s) without trimming. No outliers were removed (long gaps are part of the arrival process).

**Consistency check:** implied overall mean IAT = (mean burst size − 1)·mean intra + mean gap = 1.714·2.444 + 394.67 ≈ 398.9 s per burst / 2.714 cases ≈ 147.0 s per case, close to the observed 140.25 s (the small difference is the finite-sample mean of the mixed process).

## 4. Caveats
- Small samples: 13 gaps and 14 bursts → wide CIs (gap mean CI spans 179–611 s). The empirical-quantile representation propagates this uncertainty directly into the simulation.
- The 3 failure-terminated cases are included in arrivals (per extraction plan E3) but excluded from routing/variant-mix estimation (Phase 2 scope).
- The first arrival coincides with the window start (15:24:34.013); the initial burst (size 4) is therefore not left-censored — initial WIP is 0.
- The last arrival (16:51:03) precedes the window end (17:03:37); no arrivals are right-censored.
