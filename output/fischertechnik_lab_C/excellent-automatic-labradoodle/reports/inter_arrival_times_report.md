# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

| Parameter | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` (37 cases, 379 activity instances) |
| Arrival definition | First activity start (`/hbw/unload` `start` timestamp) per case |
| Cases analyzed | 37 (no censored cases excluded) |
| Inter-arrival times computed | 36 |
| Time span | 4,656.44 s (~77.6 min) |
| Arrival model | **Two-regime burst process** |

## 2. Overall Inter-Arrival Time Statistics (No Gaps Removed)

The 36 inter-arrival times span from 0.51 s to 989.28 s, with a highly variable distribution (CV = 2.04).

| Statistic | Value |
|---|---|
| N (IATs) | 36 |
| Mean | 129.35 s |
| Std Dev | 264.36 s |
| CV | 2.04 |
| Median | 1.64 s |
| Min | 0.51 s |
| Max | 989.28 s |
| Zero IATs | 0 |

**Note:** The overall mean IAT (129.35 s) mixes both intra-burst and inter-burst regimes. It should not be used directly for modeling — the two-regime decomposition below is the correct representation.

## 3. Regime Decomposition (Burst Structure)

The arrival process exhibits a clear **two-regime** structure:

- **Regime detection:** Two-regime (confirmed by `extract_inter_arrival_times`)
- **Separation threshold:** 23.26 s
- **Log separation:** 0.888
- **Gap-to-burst ratio:** 212.2× (gaps are ~212× longer than burst IATs)

### 3.1 Intra-Burst IATs (within a burst)

| Statistic | Value |
|---|---|
| N (IATs) | 25 |
| Mean | 1.97 s |
| Std Dev | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

Cases within a burst arrive rapidly, typically within 1-2 seconds of each other.

### 3.2 Inter-Burst Gaps (between bursts)

| Statistic | Value |
|---|---|
| N (gaps) | 11 |
| Mean | 418.83 s (~6.98 min) |
| Std Dev | 334.42 s |
| CV | 0.80 |
| Median | 416.82 s |
| Min | 33.30 s |
| Max | 989.28 s (~16.5 min) |

Bursts are separated by long idle periods, averaging ~7 minutes.

### 3.3 Burst Size Distribution

| Statistic | Value |
|---|---|
| N (bursts) | 12 |
| Mean burst size | 3.08 cases |
| Burst sizes observed | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |

**Burst size distribution (categorical):**

| Burst Size | Probability |
|---|---|
| 1 | 0.3333 |
| 2 | 0.2500 |
| 3 | 0.0833 |
| 5 | 0.2500 |
| 9 | 0.0833 |

## 4. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The CV of 2.04 on the overall IAT distribution indicates extreme variability inconsistent with a simple renewal process.
- The gap-to-burst ratio of 212.2× clearly separates two distinct regimes.
- 12 bursts with an average of 3.08 cases per burst, spaced ~2 s apart within bursts and ~419 s apart between bursts.
- The `control_policies.release_rule` is "open (bursty releases)" — confirming bursty arrivals without WIP control.

**Model parameters (written to spec):**

| Parameter | Family | Key Values |
|---|---|---|
| `burst_size` | categorical | {1: 0.333, 2: 0.250, 3: 0.083, 5: 0.250, 9: 0.083} |
| `intra_burst_iat` | empirical_quantiles | mean=1.97 s, n=25 |
| `inter_burst_gap` | empirical_quantiles | mean=418.83 s, n=11 |

Empirical quantiles are stored for `intra_burst_iat` and `inter_burst_gap` to preserve the full distribution shape. The distribution-fitting-agent will fit parametric distributions to these in a later phase.

## 5. Variant Mix Proportions

9 variants arrive as interleaved draws from a single global arrival stream. Observed proportions:

| Variant | Cases | Proportion |
|---|---|---|
| WF_1106 | 6 | 16.2% |
| WF_102 | 5 | 13.5% |
| WF_103 | 5 | 13.5% |
| WF_101 | 4 | 10.8% |
| WF_105 | 4 | 10.8% |
| WF_1107 | 4 | 10.8% |
| WF_104 | 3 | 8.1% |
| WF_108 | 3 | 8.1% |
| WF_109 | 3 | 8.1% |
| **Total** | **37** | **100%** |

## 6. Simulation Spec Section Written

The `arrivals` section has been written to the simulation spec with:
- `model`: `two_regime_bursts`
- `burst_size`: categorical distribution over {1, 2, 3, 5, 9}
- `intra_burst_iat`: empirical quantiles (25 samples, mean 1.97 s)
- `inter_burst_gap`: empirical quantiles (11 samples, mean 418.83 s)

All parameters sourced from `extract_inter_arrival_times` tool output.
