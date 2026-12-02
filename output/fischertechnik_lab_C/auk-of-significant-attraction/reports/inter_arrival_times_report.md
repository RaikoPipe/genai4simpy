# Inter-Arrival Times Report

## Overview

This report documents the extraction of case arrival (release) times from the Fischertechnik Lab C event log. Case arrival is defined as the `time:timestamp` of the first `scheduled` event per case.

- **Total cases:** 37
- **Observation window:** 4,656.4 s (~77.6 min)
- **Censored cases excluded:** 0 (all cases have their first event within the window)

## Global Inter-Arrival Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| N (IATs) | 36 |
| Mean | 129.3 s |
| Std Dev | 264.4 s |
| CV | 2.04 |
| Median | 1.64 s |
| Min | 0.51 s |
| Max | 989.3 s |

The high coefficient of variation (CV = 2.04) and the large gap between median (1.64 s) and mean (129.3 s) indicate a strongly bimodal arrival process: cases arrive in tight bursts separated by long idle periods.

## Regime Decomposition

The arrival process was decomposed into two regimes using an automatic threshold (23.3 s, derived from log-space separation of the IAT distribution).

### Intra-Burst IATs (within bursts)

| Statistic | Value |
|-----------|-------|
| N | 25 |
| Mean | 1.97 s |
| Std Dev | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

Cases within a burst arrive rapidly, typically within 1–2 seconds of each other.

### Inter-Burst Gaps (between bursts)

| Statistic | Value |
|-----------|-------|
| N | 11 |
| Mean | 418.8 s |
| Std Dev | 334.4 s |
| CV | 0.80 |
| Median | 416.8 s |
| Min | 33.3 s |
| Max | 989.3 s |

Gaps between bursts average ~7 minutes, with moderate variability (CV = 0.80).

### Burst Sizes

| Statistic | Value |
|-----------|-------|
| N (bursts) | 12 |
| Mean | 3.08 |
| Distribution | Categorical |

Burst size distribution:

| Size | Probability | Count |
|------|-------------|-------|
| 1 | 0.333 | 4 |
| 2 | 0.250 | 3 |
| 3 | 0.083 | 1 |
| 5 | 0.250 | 3 |
| 9 | 0.083 | 1 |

Observed burst sizes: [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3]

### Regime Separation Quality

- **Log-space separation:** 0.888 (well-separated)
- **Gap-to-burst ratio:** 212.2× (gaps are ~212× longer than burst IATs)
- **Regime classification:** `two_regime`

## Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
1. The CV of the overall IAT distribution (2.04) far exceeds 1.0, indicating non-Poisson arrivals.
2. The automatic decomposition identifies two clearly separated regimes (gap-to-burst ratio = 212×).
3. The control policy confirms `release_rule: "open (bursty releases)"` — no WIP cap governs arrivals.
4. The burst pattern is consistent with manual batch loading: an operator loads multiple cases at once, then pauses before the next batch.

**Simulation parameters (written to spec `arrivals` section):**

- **Burst size:** Categorical over {1, 2, 3, 5, 9} with probabilities {0.333, 0.250, 0.083, 0.250, 0.083}
- **Intra-burst IAT:** Empirical quantiles (n=25, mean=1.97 s)
- **Inter-burst gap:** Empirical quantiles (n=11, mean=418.8 s)

All distributions use empirical quantiles to preserve the observed variability without parametric assumptions, given the small sample sizes (n=11 for gaps, n=25 for burst IATs, n=12 for burst sizes).
