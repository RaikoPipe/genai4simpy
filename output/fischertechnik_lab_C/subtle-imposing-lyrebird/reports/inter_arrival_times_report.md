# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

This report documents the extraction of inter-arrival times for the case release process.
Arrival times are determined from the earliest timestamp per case, corresponding to the
`/hbw/unload` activity (first activity for every case, lifecycle:transition = `start`).

| Metric | Value |
|---|---|
| Total cases | 37 |
| Observation window | 4656.44 s (~77.6 min) |
| Inter-arrival observations | 36 |
| Censored cases excluded | 0 (initial_state.wip_at_start = 0) |

---

## 2. Overall Inter-Arrival Statistics (No Gaps Removed)

The overall inter-arrival distribution mixes both intra-burst spacing and inter-burst gaps.
These raw statistics are provided for reference but should **not** be used directly as a
model input — the two-regime decomposition below is the correct model.

| Statistic | Value |
|---|---|
| Mean | 129.35 s |
| Std Dev | 264.36 s |
| CV | 2.04 |
| Median | 1.64 s |
| Min | 0.51 s |
| Max | 989.28 s |

The high coefficient of variation (CV = 2.04) and the large gap between median (1.64 s)
and mean (129.35 s) indicate a strongly bimodal distribution — cases arrive in tight
bursts separated by long idle periods.

---

## 3. Regime Decomposition (Two-Regime Burst Model)

The `extract_inter_arrival_times` tool automatically detected a **two-regime** structure
using a data-driven threshold of **23.26 s** (IQR-based). The separation is strong:

| Metric | Value |
|---|---|
| Regime | two_regime |
| Log separation | 0.888 |
| Gap-to-burst ratio | 212.2× |

### 3.1 Intra-Burst Inter-Arrival Times (within bursts)

Spacing between consecutive cases **within** the same burst.

| Statistic | Value |
|---|---|
| Observations (n) | 25 |
| Mean | 1.97 s |
| Std Dev | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

Cases within a burst arrive very quickly, typically within 1–2 seconds of each other.
The maximum intra-burst spacing of 16.25 s is an outlier within this regime.

### 3.2 Inter-Burst Gaps (between bursts)

Time between the last case of one burst and the first case of the next burst.

| Statistic | Value |
|---|---|
| Observations (n) | 11 |
| Mean | 418.83 s (~6.98 min) |
| Std Dev | 334.42 s |
| CV | 0.80 |
| Median | 416.82 s |
| Min | 33.30 s |
| Max | 989.28 s (~16.5 min) |

Gaps between bursts are long and variable, ranging from ~33 s to ~16.5 min.

### 3.3 Burst Size Distribution

Number of cases per burst.

| Statistic | Value |
|---|---|
| Number of bursts | 12 |
| Mean burst size | 3.08 |
| Observed sizes | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |

| Burst Size | Probability |
|---|---|
| 1 | 0.3333 (4/12) |
| 2 | 0.2500 (3/12) |
| 3 | 0.0833 (1/12) |
| 5 | 0.2500 (3/12) |
| 9 | 0.0833 (1/12) |

Burst sizes range from 1 to 9 cases. The most common sizes are 1 and 2 (58% combined),
but larger bursts of 5 cases occur frequently (25%).

---

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **Clear bimodality:** CV = 2.04, median (1.64 s) far below mean (129.35 s), and a
   gap-to-burst ratio of 212× confirm two distinct regimes.
2. **Data-driven threshold:** The tool's IQR-based threshold (23.26 s) cleanly separates
   25 intra-burst IATs from 11 inter-burst gaps with log separation of 0.888.
3. **Consistent with extraction plan:** The extraction plan already identified 12 bursts
   with mean size 3.08, matching the tool's decomposition.
4. **Release rule is "open (bursty releases)":** The control_policies confirm no WIP cap
   governs releases; the bursty pattern is intrinsic to the arrival process.

### Model Components

The simulation will generate arrivals as follows:

1. **Burst size:** Draw from a categorical distribution over {1, 2, 3, 5, 9} with
   probabilities {0.3333, 0.25, 0.0833, 0.25, 0.0833}.
2. **Inter-burst gap:** Draw from empirical quantiles (n=11) with mean 418.83 s.
3. **Intra-burst spacing:** Draw from empirical quantiles (n=25) with mean 1.97 s.

All distributions use empirical quantiles to preserve the observed variability without
imposing parametric assumptions on small samples.

---

## 5. Simulation Spec

The `arrivals` section has been written to the simulation spec with:

- `model`: `two_regime_bursts`
- `burst_size`: categorical distribution (5 values, 12 observations)
- `intra_burst_iat`: empirical quantiles (21 quantile points, 25 observations)
- `inter_burst_gap`: empirical quantiles (21 quantile points, 11 observations)

---

## 6. Limitations and Notes

1. **Small sample for inter-burst gaps:** Only 11 gap observations. The empirical
   quantile representation preserves the data but has limited resolution for tail
   behavior.
2. **Single large burst (size 9):** The first burst contains 9 cases, which is an
   outlier in burst size. This is retained as it reflects the actual release pattern.
3. **No censored cases:** All 37 cases started within the observation window
   (wip_at_start = 0), so no left-censoring corrections were needed.
4. **Empirical distributions:** Parametric fitting is deferred to the
   distribution-fitting-agent. The current spec uses empirical quantiles to avoid
   distributional assumptions on small samples.
