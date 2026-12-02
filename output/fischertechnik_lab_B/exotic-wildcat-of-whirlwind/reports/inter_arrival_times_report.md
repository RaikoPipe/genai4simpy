# Inter-Arrival Times Report — Fischertechnik Lab B

## 1. Overview

| Metric | Value |
|---|---|
| Total cases | 38 |
| Observation span | 5189.4 s (~86.5 min) |
| Overall mean IAT | 140.3 s |
| Overall std IAT | 280.4 s |
| Overall CV | 2.00 |
| Min IAT | 0.56 s |
| Median IAT | 3.19 s |
| Max IAT | 1336.6 s |

The coefficient of variation (CV ≈ 2.0) is far above 1.0, indicating a highly variable arrival process. The median (3.19 s) is much lower than the mean (140.3 s), revealing a strongly right-skewed distribution with long gaps between arrival bursts.

## 2. Regime Decomposition

The arrival process is **two-regime (bursty)**: cases arrive in clusters (bursts) separated by long idle gaps.

**Classification threshold:** 17.85 s (data-driven, via log-space separation). IATs below this threshold are intra-burst; IATs at or above are inter-burst gaps.

### 2.1 Intra-Burst IATs (within a burst)

| Statistic | Value |
|---|---|
| Count | 24 |
| Mean | 2.44 s |
| Std | 2.38 s |
| CV | 0.98 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

Within bursts, cases arrive rapidly — typically every 1–3 seconds. The CV ≈ 1.0 is consistent with an approximately exponential distribution.

### 2.2 Inter-Burst Gaps (between bursts)

| Statistic | Value |
|---|---|
| Count | 13 |
| Mean | 394.67 s (~6.6 min) |
| Std | 357.47 s |
| CV | 0.91 |
| Median | 294.14 s (~4.9 min) |
| Min | 32.27 s |
| Max | 1336.65 s (~22.3 min) |

Gaps between bursts average ~6.6 minutes but range from 32 s to 22 min. The CV ≈ 0.9 is near-exponential.

### 2.3 Burst Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 14 |
| Mean burst size | 2.71 cases |
| Min burst size | 1 |
| Max burst size | 9 |

**Burst size distribution (categorical):**

| Size | Probability |
|---|---|
| 1 | 0.571 |
| 2 | 0.071 |
| 4 | 0.143 |
| 5 | 0.071 |
| 6 | 0.071 |
| 9 | 0.071 |

The most common burst size is 1 (57%), followed by 4 (14%). Larger bursts of 5–9 cases each occur with 7% probability.

**Burst sizes observed (in order):** 4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1

### 2.4 Regime Separation Quality

- **Gap-to-burst ratio:** 161.5× (gap mean / burst mean)
- **Log-space separation:** 0.88

The large gap-to-burst ratio confirms a clear bimodal structure. The two regimes are well-separated and should be modelled independently.

## 3. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- CV = 2.00 (far above 1.0, inconsistent with a simple renewal/exponential process)
- Clear bimodal IAT distribution with 161× gap-to-burst ratio
- `extract_inter_arrival_times` regime detection: `two_regime`
- `control_policies.release_rule`: "open (bursty releases)" — no WIP cap
- 38 cases across 14 bursts over ~86 minutes

**Model components:**

1. **Burst size** — categorical distribution over {1, 2, 4, 5, 6, 9} with probabilities [0.571, 0.071, 0.143, 0.071, 0.071, 0.071]
2. **Intra-burst IAT** — empirical quantiles (n=24, mean=2.44 s)
3. **Inter-burst gap** — empirical quantiles (n=13, mean=394.67 s)

## 4. Spec Written

The `arrivals` section of the simulation spec has been written with:
- `model`: `two_regime_bursts`
- `burst_size`: categorical (6 values, 14 observations)
- `intra_burst_iat`: empirical_quantiles (21 quantile points, 24 observations)
- `inter_burst_gap`: empirical_quantiles (21 quantile points, 13 observations)

All parameters sourced from `extract_inter_arrival_times` tool; no observed case IDs or timestamps were used as model inputs.
