# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

Case release times were extracted from the `scheduled` row of the first activity (`/hbw/unload`) for each of the 37 cases. The arrival process exhibits a clear **two-regime bursty pattern**: short intra-burst inter-arrival times (~2 s) separated by long inter-burst gaps (~419 s).

## 2. Global Inter-Arrival Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Cases | 37 |
| Inter-arrival times | 36 |
| Time span | 4656.44 s (~77.6 min) |
| Mean IAT | 129.35 s |
| Std dev | 264.36 s |
| CV | 2.04 |
| Min | 0.51 s |
| Median | 1.64 s |
| Max | 989.28 s |

The high coefficient of variation (CV = 2.04) and the large gap between median (1.64 s) and mean (129.35 s) confirm a bimodal arrival process — not a simple renewal process.

## 3. Two-Regime Decomposition

**Detection threshold:** 23.26 s (automatically computed; well between burst IAT ~2 s and gap IAT ~419 s).

### 3.1 Intra-Burst IATs (within bursts)

| Statistic | Value |
|-----------|-------|
| Observations (n) | 25 |
| Mean | 1.97 s |
| Std dev | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

### 3.2 Inter-Burst Gaps (between bursts)

| Statistic | Value |
|-----------|-------|
| Observations (n) | 11 |
| Mean | 418.83 s (~6.98 min) |
| Std dev | 334.42 s |
| CV | 0.80 |
| Median | 416.82 s |
| Min | 33.30 s |
| Max | 989.28 s (~16.5 min) |

### 3.3 Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 12 |
| Mean burst size | 3.08 |
| Observed sizes | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |

**Categorical distribution (empirical):**

| Burst size | Probability |
|------------|-------------|
| 1 | 0.3333 (4/12) |
| 2 | 0.2500 (3/12) |
| 3 | 0.0833 (1/12) |
| 5 | 0.2500 (3/12) |
| 9 | 0.0833 (1/12) |

### 3.4 Regime Separation Quality

- **Gap-to-burst ratio:** 212.2× (gap IAT / burst IAT)
- **Log separation:** 0.888
- **Regime classification:** `two_regime` — strong separation confirmed

## 4. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The CV of 2.04 and the 212× gap-to-burst ratio clearly indicate two distinct arrival regimes.
- A single renewal distribution would poorly capture the bimodal structure (median 1.64 s vs. mean 129.35 s).
- The `control_policies.release_rule` is "open (bursty releases)" — no WIP cap governs arrivals.
- All 37 cases (including early-exit cases) were used; no censoring exclusions were needed (`initial_state.wip_at_start = 0`).

**Parameters stored in spec (`arrivals` section):**

1. **Burst size:** Categorical distribution over {1, 2, 3, 5, 9} with empirical probabilities from 12 observed bursts.
2. **Intra-burst IAT:** Empirical quantile distribution (25 observations, mean 1.97 s).
3. **Inter-burst gap:** Empirical quantile distribution (11 observations, mean 418.83 s).

All distributions use `empirical_quantiles` (or `categorical` for burst size) to preserve the observed variability without parametric assumptions, given the modest sample sizes.

## 5. Simulation Generation Logic

To generate arrivals in simulation:

1. Sample a **gap** from `inter_burst_gap` (time since last burst's final case).
2. Sample a **burst size k** from `burst_size`.
3. Emit k cases, spacing consecutive cases within the burst by sampling from `intra_burst_iat`.
4. Repeat from step 1.

This reproduces the observed bursty release pattern without replaying observed timestamps.
