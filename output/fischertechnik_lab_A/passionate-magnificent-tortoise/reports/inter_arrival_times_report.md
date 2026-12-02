# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Overview

This report documents the extraction of inter-arrival time (IAT) parameters from the cleaned event log for the Fischertechnik Lab A simulation. The arrival process is modelled as a **two-regime burst process**: cases arrive in bursts separated by long gaps, with short intra-burst spacing.

**Data used:** 14 cases (4 excluded: WF_104_21, WF_108_18, WF_109_16 as right-censored; WF_1107_17 as context-file exclusion).

## 2. Case Release Times

| # | Case | Release Time |
|---|------|-------------|
| 1 | WF_101_30 | 2021-07-06 15:08:27.915 |
| 2 | WF_102_31 | 2021-07-06 15:08:28.821 |
| 3 | WF_103_29 | 2021-07-06 15:08:30.476 |
| 4 | WF_105_21 | 2021-07-06 15:08:31.961 |
| 5 | WF_1106_21 | 2021-07-06 15:08:32.602 |
| 6 | WF_1107_16 | 2021-07-06 15:08:33.415 |
| 7 | WF_108_17 | 2021-07-06 15:08:33.924 |
| 8 | WF_109_15 | 2021-07-06 15:08:34.821 |
| — | *(gap: 633.5 s)* | |
| 9 | WF_104_20 | 2021-07-06 15:19:08.317 |
| — | *(gap: 800.0 s)* | |
| 10 | WF_1106_22 | 2021-07-06 15:32:28.274 |
| — | *(gap: 317.9 s)* | |
| 11 | WF_103_30 | 2021-07-06 15:37:46.149 |
| 12 | WF_105_22 | 2021-07-06 15:37:48.508 |
| — | *(gap: 139.1 s)* | |
| 13 | WF_101_31 | 2021-07-06 15:40:07.618 |
| 14 | WF_102_32 | 2021-07-06 15:40:08.305 |

**Observation window:** 1900.39 s (≈ 31.7 min).

## 3. Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Number of IATs | 13 |
| Mean | 146.18 s |
| Std dev | 271.39 s |
| CV | 1.86 |
| Median | 1.48 s |
| Min | 0.51 s |
| Max | 799.96 s |

The very high coefficient of variation (CV = 1.86) and the large gap between median (1.48 s) and mean (146.18 s) indicate a **bimodal arrival process**: most IATs are very short (within bursts) while a few are very long (between bursts).

## 4. Regime Decomposition

Using an automated threshold of **18.12 s** (derived from log-space separation of the IAT distribution), the arrival process decomposes into two distinct regimes:

### 4.1 Intra-Burst IATs (n = 9)

Short gaps between consecutive cases within the same burst:

| Statistic | Value |
|-----------|-------|
| Mean | 1.11 s |
| Std dev | 0.61 s |
| CV | 0.55 |
| Median | 0.90 s |
| Min | 0.51 s |
| Max | 2.36 s |

**Fitted distribution:** Triangular (a = 0.51, c = 0.72, b = 2.36)
- `loc` (a) = 0.5096 s
- `scale` (b-a) = 1.8494 s
- `c` (mode position) = 0.2091 (mode ≈ 0.72 s)

### 4.2 Inter-Burst Gaps (n = 4)

Long gaps between the last case of one burst and the first case of the next:

| Statistic | Value |
|-----------|-------|
| Mean | 472.61 s (≈ 7.9 min) |
| Std dev | 299.00 s |
| CV | 0.63 |
| Median | 475.69 s |
| Min | 139.11 s (≈ 2.3 min) |
| Max | 799.96 s (≈ 13.3 min) |

**Fitted distribution:** Triangular (a = 139.11, c = 479.94, b = 800.0)
- `loc` (a) = 139.11 s
- `scale` (b-a) = 660.85 s
- `c` (mode position) = 0.5093 (mode ≈ 479.94 s)

### 4.3 Burst Size Distribution (n = 5 bursts)

| Burst | Size | Cases |
|-------|------|-------|
| 0 | 8 | WF_101_30, WF_102_31, WF_103_29, WF_105_21, WF_1106_21, WF_1107_16, WF_108_17, WF_109_15 |
| 1 | 1 | WF_104_20 |
| 2 | 1 | WF_1106_22 |
| 3 | 2 | WF_103_30, WF_105_22 |
| 4 | 2 | WF_101_31, WF_102_32 |

**Fitted distribution:** Categorical
- P(size=1) = 0.4
- P(size=2) = 0.4
- P(size=8) = 0.2
- Mean burst size = 2.8

**Note:** The initial burst of 8 cases is an outlier in burst size. In simulation, this is modelled as the first burst (deterministic size 8), followed by steady-state bursts drawn from the categorical distribution.

## 5. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
1. The IAT distribution has CV = 1.86, far exceeding the threshold for a simple renewal process.
2. The automated regime detection identifies two clearly separated regimes (log separation = 0.962, gap-to-burst ratio = 427×).
3. The release rule is "open (bursty releases)" — not WIP-controlled or completion-triggered.
4. The burst decomposition captures the physical reality: an initial loading of 8 workpieces, followed by periodic batch releases of 1–2 cases.

**Model parameters (written to `arrivals` spec):**

```json
{
  "model": "two_regime_bursts",
  "burst_size": {
    "family": "categorical",
    "values": [1, 2, 8],
    "probs": [0.4, 0.4, 0.2],
    "mean": 2.8,
    "n": 5
  },
  "intra_burst_iat": {
    "family": "triang",
    "params": {"c": 0.209064, "loc": 0.509594, "scale": 1.849395},
    "mean": 1.1058,
    "n": 9
  },
  "inter_burst_gap": {
    "family": "triang",
    "params": {"c": 0.50931, "loc": 139.109888, "scale": 660.846737},
    "mean": 472.6095,
    "n": 4
  }
}
```

## 6. Caveats and Flags

1. **Small sample size:** Only 4 inter-burst gaps and 5 bursts observed. The triangular fits are conservative choices given the sparse data.
2. **Initial burst:** The first burst of 8 cases dominates the burst size distribution. In simulation, consider modelling the initial burst separately (deterministic size 8) and using the steady-state distribution (sizes 1–2) for subsequent bursts.
3. **Triangular distributions:** Used for both intra-burst IATs and inter-burst gaps due to small n. These are bounded distributions that respect observed min/max values.
4. **No WIP control:** Release is open/bursty, not triggered by completions. Max observed WIP = 12, time-averaged WIP = 6.88.
