# Inter-Arrival Times Report — Fischertechnik Lab C

## Overview

| Metric | Value |
|--------|-------|
| Total cases (releases) | 37 |
| Observation window | 4656.44 s (~77.6 min) |
| Overall mean IAT | 129.35 s |
| Overall std IAT | 264.36 s |
| Overall CV | 2.04 |
| Min IAT | 0.51 s |
| Median IAT | 1.64 s |
| Max IAT | 989.28 s |

The high coefficient of variation (CV = 2.04) and the large gap between median (1.64 s) and mean (129.35 s) indicate a **bimodal arrival process**: short intra-burst intervals mixed with long inter-burst gaps.

## Regime Decomposition

The `extract_inter_arrival_times` tool detected a **two-regime** structure using a threshold of 23.26 s (log-separation = 0.888, gap-to-burst ratio = 212.2×).

### Intra-Burst IATs (25 observations)

| Statistic | Value |
|-----------|-------|
| Count | 25 |
| Mean | 1.97 s |
| Std | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

Within bursts, cases are released rapidly (median ~1 s apart). The distribution is captured via empirical quantiles (n=25).

### Inter-Burst Gaps (11 observations)

| Statistic | Value |
|-----------|-------|
| Count | 11 |
| Mean | 418.83 s (~6.98 min) |
| Std | 334.42 s |
| CV | 0.80 |
| Median | 416.82 s |
| Min | 33.30 s |
| Max | 989.28 s (~16.5 min) |

Between bursts, the system is idle for several minutes on average. The distribution is captured via empirical quantiles (n=11).

### Burst Sizes (12 bursts)

| Burst Size | Frequency | Probability |
|------------|-----------|-------------|
| 1 | 4 | 0.333 |
| 2 | 3 | 0.250 |
| 3 | 1 | 0.083 |
| 5 | 3 | 0.250 |
| 9 | 1 | 0.083 |

| Statistic | Value |
|-----------|-------|
| Mean burst size | 3.08 |
| Min burst size | 1 |
| Max burst size | 9 |
| Total bursts | 12 |

Burst sizes follow a categorical distribution over {1, 2, 3, 5, 9}.

## Chosen Model: `two_regime_bursts`

**Rationale:**

1. **CV = 2.04** — far above 1.0, indicating strong heterogeneity in inter-arrival times.
2. **Two-regime detection** — the tool's automated decomposition found a clear separation (log-separation = 0.888, gap-to-burst ratio = 212×).
3. **Burst structure** — 12 distinct bursts of 1–9 cases each, with intra-burst IATs (~2 s) orders of magnitude shorter than inter-burst gaps (~419 s).
4. **Release rule** — `control_policies.release_rule` is "open (bursty releases)", confirming open arrivals (not WIP-controlled).

A single renewal process would fail to capture the bimodal structure and would severely misrepresent both the short-term burst dynamics and the long-term arrival rate.

## Spec Written

The `arrivals` section of the simulation spec has been written with:

- **Model:** `two_regime_bursts`
- **Burst size:** categorical over {1, 2, 3, 5, 9} with probabilities [0.333, 0.250, 0.083, 0.250, 0.083]
- **Intra-burst IAT:** empirical quantiles (21 quantile points, n=25)
- **Inter-burst gap:** empirical quantiles (21 quantile points, n=11)

All parameters are stored as empirical distributions to preserve the observed variability without parametric assumptions, given the small sample sizes (n=11–25).
