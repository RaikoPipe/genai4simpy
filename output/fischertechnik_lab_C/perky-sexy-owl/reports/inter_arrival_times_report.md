# Inter-Arrival Times Report — Fischertechnik Lab

## 1. Overview

This report documents the extraction and analysis of inter-arrival times (IATs) for the 37 workpiece cases released into the Fischertechnik lab manufacturing system during the observation window (2021-07-01 18:48:23 → 20:19:24 UTC, ~91 min).

**Arrival definition:** Case release time = earliest `time:timestamp` per case (first `/hbw/unload` scheduled event).

**Censoring:** No left-censored cases (initial WIP = 0). All 37 cases included.

---

## 2. Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Cases | 37 |
| IAT observations | 36 |
| Time span | 4656.44 s (~77.6 min) |
| Mean IAT | 129.35 s |
| Std dev | 264.36 s |
| CV | 2.04 |
| Min | 0.51 s |
| Median | 1.64 s |
| Max | 989.28 s |

The very high coefficient of variation (CV = 2.04) and the large gap between median (1.64 s) and mean (129.35 s) indicate a **bimodal arrival process**: short intervals within bursts mixed with long gaps between bursts.

---

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool detected a **two-regime** structure (threshold = 23.26 s, log separation = 0.888, gap-to-burst ratio = 212.2).

### 3.1 Intra-Burst IATs (within-burst intervals)

| Statistic | Value |
|-----------|-------|
| Observations (n) | 25 |
| Mean | 1.97 s |
| Std dev | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

Cases arrive in rapid succession within bursts, typically 1–2 seconds apart.

### 3.2 Inter-Burst Gaps (between-burst intervals)

| Statistic | Value |
|-----------|-------|
| Observations (n) | 11 |
| Mean | 418.83 s (~6.98 min) |
| Std dev | 334.42 s |
| CV | 0.80 |
| Median | 416.82 s (~6.95 min) |
| Min | 33.30 s |
| Max | 989.28 s (~16.5 min) |

Bursts are separated by long idle periods averaging ~7 minutes, with substantial variability (CV = 0.80).

### 3.3 Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 12 |
| Mean burst size | 3.08 cases |
| Burst sizes observed | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |

**Categorical distribution:**

| Burst size | Probability |
|------------|-------------|
| 1 | 0.3333 |
| 2 | 0.2500 |
| 3 | 0.0833 |
| 5 | 0.2500 |
| 9 | 0.0833 |

---

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

**Justification:**
- The regime detection algorithm identified a clear two-regime structure (regime = "two_regime").
- The gap-to-burst ratio of 212.2× confirms a strong separation between intra-burst and inter-burst intervals.
- The log separation score of 0.888 indicates well-separated regimes.
- The `control_policies.release_rule` is "open (bursty releases)" — not WIP-capped — confirming an exogenous bursty arrival process.
- A single renewal process would be inappropriate given the bimodal IAT distribution (CV = 2.04).

**Spec written:** `arrivals` section populated with:
- `burst_size`: categorical distribution over {1, 2, 3, 5, 9} with empirical probabilities (n=12).
- `intra_burst_iat`: empirical quantiles from 25 observations (mean = 1.97 s).
- `inter_burst_gap`: empirical quantiles from 11 observations (mean = 418.83 s).

All distributions use `empirical_quantiles` (or `categorical` for burst size) to preserve the observed variability without parametric assumptions on small samples.

---

## 5. Simulation Implementation Notes

To simulate arrivals:
1. Sample a burst size K from the categorical distribution.
2. Generate K arrivals spaced by `intra_burst_iat` samples.
3. Wait for an `inter_burst_gap` sample before the next burst.
4. Repeat.

This reproduces the observed bursty pattern: ~3 cases per burst, ~2 s apart, with ~7 min between bursts.
