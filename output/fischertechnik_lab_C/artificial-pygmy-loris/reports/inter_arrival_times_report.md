# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

| Parameter | Value |
|---|---|
| Cases observed | 37 |
| Observation span | 4,656.4 s (~77.6 min) |
| Global mean IAT | 129.3 s |
| Global std IAT | 264.4 s |
| Global CV | 2.04 |
| Regime detected | **Two-regime (bursty)** |

## 2. Global Inter-Arrival Times (No Gaps Removed)

The raw inter-arrival times between consecutive case arrivals (36 IATs from 37 cases) show extreme variability (CV = 2.04), indicating a non-homogeneous arrival process. The median IAT is only 1.64 s while the maximum reaches 989.3 s — a clear signal of burst structure.

| Statistic | Value (seconds) |
|---|---|
| Count | 36 |
| Mean | 129.3 |
| Std | 264.4 |
| CV | 2.04 |
| Min | 0.51 |
| Median | 1.64 |
| Max | 989.3 |

## 3. Regime Decomposition

A two-regime decomposition was performed using an automated threshold (23.3 s) derived from the log-space separation of IAT clusters. The gap-to-burst ratio of 212× confirms a strong bimodal structure.

### 3.1 Intra-Burst IATs (within burst)

| Statistic | Value (seconds) |
|---|---|
| Count | 25 |
| Mean | 1.97 |
| Std | 3.11 |
| CV | 1.57 |
| Min | 0.51 |
| Median | 1.08 |
| Max | 16.25 |

Cases within a burst arrive rapidly, typically within 1–2 seconds of each other. The distribution is modelled via empirical quantiles (n=25).

### 3.2 Inter-Burst Gaps (between bursts)

| Statistic | Value (seconds) |
|---|---|
| Count | 11 |
| Mean | 418.8 |
| Std | 334.4 |
| CV | 0.80 |
| Min | 33.3 |
| Median | 416.8 |
| Max | 989.3 |

Gaps between bursts average ~419 s (~7 min). The distribution is modelled via empirical quantiles (n=11).

### 3.3 Burst Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 12 |
| Mean burst size | 3.1 cases |
| Observed sizes | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |

The burst size follows a categorical distribution:

| Size | Probability |
|---|---|
| 1 | 0.333 |
| 2 | 0.250 |
| 3 | 0.083 |
| 5 | 0.250 |
| 9 | 0.083 |

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

**Rationale:**
- The CV of global IATs (2.04) far exceeds 1.0, ruling out a simple Poisson/renewal process.
- The automated regime detection identifies two distinct regimes with a log-separation of 0.89 and a gap-to-burst ratio of 212×.
- The control policy confirms `release_rule: "open (bursty releases)"` — no WIP cap governs arrivals.
- The extraction plan report explicitly documents the burst structure with gap IAT ~419 s, burst IAT ~2.0 s, and mean burst size ~3.1.

**Simulation implementation:**
1. Sample a burst size K from the categorical distribution.
2. Generate K cases spaced by intra-burst IATs (empirical quantiles, mean 1.97 s).
3. Wait for an inter-burst gap (empirical quantiles, mean 418.8 s) before the next burst.

## 5. Spec Section Written

The `arrivals` section has been written to the simulation spec with:
- `model`: `two_regime_bursts`
- `burst_size`: categorical over {1, 2, 3, 5, 9} with observed probabilities
- `intra_burst_iat`: empirical quantiles (n=25, mean=1.97 s)
- `inter_burst_gap`: empirical quantiles (n=11, mean=418.8 s)

All parameters sourced from `extract_inter_arrival_times` tool. No trace replay; no observed case IDs or timestamps used as model inputs.
