# Inter-Arrival Times Report — Fischertechnik Lab B

## 1. Overview

- **Cases observed:** 38
- **Observation window:** ~99 minutes (5189.4 s span from first to last arrival)
- **Censored cases excluded:** 0 (initial_state.wip_at_start = 0)
- **Arrival timestamp:** earliest `time:timestamp` per case (first `scheduled` lifecycle event)

## 2. Overall Inter-Arrival Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| N IATs | 37 |
| Mean | 140.25 s |
| Std | 280.42 s |
| CV | 1.999 |
| Median | 3.19 s |
| Min | 0.56 s |
| Max | 1336.65 s |

The very high coefficient of variation (CV ≈ 2.0) and the large gap between median (3.19 s) and mean (140.25 s) indicate a **bimodal arrival process**: short intra-burst intervals mixed with long inter-burst gaps.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** decomposition using a threshold of 17.85 s (log-separation = 0.882, gap-to-burst ratio = 161.5).

### 3.1 Intra-Burst IATs (24 observations)

| Statistic | Value |
|-----------|-------|
| N | 24 |
| Mean | 2.44 s |
| Std | 2.38 s |
| CV | 0.975 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

Cases within a burst arrive seconds apart. The CV ≈ 1.0 is consistent with an approximately exponential spacing, but with only 24 samples an empirical quantile distribution is used.

### 3.2 Inter-Burst Gaps (13 observations)

| Statistic | Value |
|-----------|-------|
| N | 13 |
| Mean | 394.67 s |
| Std | 357.47 s |
| CV | 0.906 |
| Median | 294.14 s |
| Min | 32.27 s |
| Max | 1336.65 s |

Gaps between bursts range from ~30 s to ~22 minutes. The CV ≈ 0.9 is again near-exponential, but the small sample (n=13) warrants an empirical quantile representation.

### 3.3 Burst Size Distribution (14 bursts)

| Burst Size | Probability |
|------------|-------------|
| 1 | 0.5714 |
| 2 | 0.0714 |
| 4 | 0.1429 |
| 5 | 0.0714 |
| 6 | 0.0714 |
| 9 | 0.0714 |

- **Mean burst size:** 2.71 cases
- **Burst sizes observed:** [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]
- **N bursts:** 14

Over half of bursts are single-case arrivals (size = 1). Larger bursts (4–9 cases) account for the remaining half.

## 4. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The regime decomposition clearly separates into two distinct regimes (log-separation = 0.882, gap-to-burst ratio = 161.5).
- The `control_policies.release_rule` is "open (bursty releases)" — no WIP cap or completion-triggered release.
- A single renewal process would poorly represent the bimodal IAT distribution (CV ≈ 2.0, median far below mean).

**Model structure:**
1. **Burst arrival process:** inter-burst gaps drawn from `inter_burst_gap` (empirical quantiles, n=13)
2. **Burst size:** drawn from `burst_size` (categorical over {1, 2, 4, 5, 6, 9}, n=14)
3. **Intra-burst spacing:** inter-arrival times within a burst drawn from `intra_burst_iat` (empirical quantiles, n=24)

All distributions use empirical quantiles to preserve the observed variability without parametric assumptions on small samples.

## 5. Spec Section Written

The `arrivals` section of the simulation spec has been populated with:
- `model`: `two_regime_bursts`
- `burst_size`: categorical distribution (6 values, n=14)
- `intra_burst_iat`: empirical quantiles (21 quantile points, n=24)
- `inter_burst_gap`: empirical quantiles (21 quantile points, n=13)

Source: `extract_inter_arrival_times` tool.
