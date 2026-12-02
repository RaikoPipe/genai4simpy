# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Data Summary

| Parameter | Value |
|-----------|-------|
| Total cases in log | 18 |
| Excluded (right-censored, minimal activity) | 4 (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) |
| Cases used for IAT extraction | 14 |
| Observation window | 1900.4 s (~31.7 min) |
| Arrival timestamp | Earliest `time:timestamp` per case (first `scheduled` transition) |

## 2. Overall Inter-Arrival Time Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Number of IATs | 13 |
| Mean | 146.18 s |
| Std Dev | 271.39 s |
| CV | 1.86 |
| Min | 0.51 s |
| Median | 1.48 s |
| Max | 799.96 s |

**Note:** The high CV (1.86) and large spread between median (1.48 s) and max (799.96 s) indicate a bimodal arrival process. The overall mean mixes within-burst and between-burst regimes and should not be used directly as a renewal interarrival parameter.

## 3. Regime Decomposition (Two-Regime Burst Model)

The IAT distribution is clearly bimodal, separating into **within-burst** (short gaps) and **between-burst** (long gaps) regimes.

### 3.1 Separation Threshold

| Parameter | Value |
|-----------|-------|
| Threshold | 18.12 s |
| Log separation | 0.96 |
| Gap-to-burst ratio | 427.4 |

### 3.2 Within-Burst IATs (Intra-Burst)

| Statistic | Value |
|-----------|-------|
| Count | 9 |
| Mean | 1.11 s |
| Std Dev | 0.61 s |
| CV | 0.55 |
| Median | 0.90 s |
| Min | 0.51 s |
| Max | 2.36 s |
| Fitted distribution | Triangular (a=0.51, mode=0.72, b=2.36) |

### 3.3 Between-Burst Gaps (Inter-Burst)

| Statistic | Value |
|-----------|-------|
| Count | 4 |
| Mean | 472.61 s |
| Std Dev | 299.00 s |
| CV | 0.63 |
| Median | 475.69 s |
| Min | 139.11 s |
| Max | 799.96 s |
| Fitted distribution | Triangular (a=139.11, mode=452.23, b=800.0) |

### 3.4 Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 5 |
| Mean burst size | 2.8 |
| Burst sizes observed | [8, 1, 1, 2, 2] |
| Fitted distribution | Categorical: P(1)=0.4, P(2)=0.4, P(8)=0.2 |

**Note on the initial burst:** The first burst of 8 cases at t=0 is part of the observed data and is included in the burst size distribution. It is NOT treated as an anomalous warm-up condition.

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Justification

1. **CV = 1.86** — far above the ~1.0 expected for a renewal (exponential) process, indicating strong bimodality.
2. **Two distinct regimes** — within-burst IATs (~1.1 s) are separated from between-burst gaps (~473 s) by a factor of ~427, with a clean threshold at 18.1 s.
3. **Burst structure is consistent** — 5 bursts of sizes [8, 1, 1, 2, 2] with a mean of 2.8 cases per burst.
4. **Open system** — `control_policies.release_rule` = "open (bursty releases)"; arrivals are NOT completion-triggered or WIP-capped.

### Simulation Parameters (written to spec)

```json
{
  "model": "two_regime_bursts",
  "burst_size": {
    "family": "categorical",
    "values": [1, 2, 8],
    "probs": [0.4, 0.4, 0.2],
    "mean": 2.8,
    "n": 5,
    "source": "extract_inter_arrival_times"
  },
  "intra_burst_iat": {
    "family": "triang",
    "params": {"loc": 0.509594, "c": 0.209064, "scale": 1.849395},
    "mean": 1.1058,
    "n": 9,
    "source": "extract_inter_arrival_times"
  },
  "inter_burst_gap": {
    "family": "triang",
    "params": {"loc": 139.109888, "c": 0.50931, "scale": 660.846737},
    "mean": 472.6095,
    "n": 4,
    "source": "extract_inter_arrival_times"
  }
}
```

## 5. WIP Statistics

| Metric | Value |
|--------|-------|
| Max WIP observed | 12 |
| Time-averaged WIP | 6.91 |
| Release rule | Open (bursty releases) |

## 6. Caveats and Recommendations

1. **Small sample for between-burst gaps:** Only 4 gaps observed. The triangular fit is reasonable but should be validated with more data.
2. **Initial burst of 8:** This is the largest burst and dominates the burst size distribution. If the system operates differently in steady state, the burst size distribution may shift.
3. **Observation window:** 1900 s is relatively short compared to the mean gap of 473 s. Longer observation windows would improve gap estimation.
4. **No WIP cap enforcement:** The system is open with bursty releases; the max WIP of 12 is an observed bound, not a control policy.
