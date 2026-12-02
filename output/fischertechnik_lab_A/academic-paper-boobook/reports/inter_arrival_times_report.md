# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Data Summary

| Item | Value |
|---|---|
| Total cases in log | 18 |
| Cases excluded (incomplete) | 4 (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) |
| Cases used for arrival inference | 14 |
| Observation window | 1900.39 s (~31.7 min) |
| Arrival timestamp column | `time:timestamp` (earliest per case) |

## 2. Overall Inter-Arrival Statistics (No Gaps Removed)

| Statistic | Value (seconds) |
|---|---|
| Number of IATs | 13 |
| Mean | 146.18 |
| Std Dev | 271.39 |
| CV | 1.86 |
| Min | 0.51 |
| Median | 1.48 |
| Max | 799.96 |

**High CV (1.86)** indicates a strongly non-Poisson arrival process. The median (1.48 s) is far below the mean (146.18 s), revealing a bimodal distribution: many near-simultaneous arrivals punctuated by long gaps.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure using a threshold of 18.12 s (IQR-based separation).

### 3.1 Intra-Burst IATs (within bursts)

| Statistic | Value (seconds) |
|---|---|
| Count | 9 |
| Mean | 1.11 |
| Std Dev | 0.61 |
| CV | 0.55 |
| Min | 0.51 |
| Median | 0.90 |
| Max | 2.36 |
| Fitted distribution | Triangular(a=0.51, c=0.72, b=2.36) |

Cases within a burst arrive 0.5–2.4 s apart — near-simultaneous releases.

### 3.2 Inter-Burst Gaps (between bursts)

| Statistic | Value (seconds) |
|---|---|
| Count | 4 |
| Mean | 472.61 |
| Std Dev | 299.00 |
| CV | 0.63 |
| Min | 139.11 |
| Median | 475.69 |
| Max | 799.96 |
| Fitted distribution | Triangular(a=139.11, c=410.51, b=800.0) |

Gaps between bursts range from ~2.3 min to ~13.3 min.

### 3.3 Burst-Size Distribution

| Burst Size | Frequency | Probability |
|---|---|---|
| 8 | 1 | 0.20 |
| 2 | 2 | 0.40 |
| 1 | 2 | 0.40 |
| **Mean** | — | **2.80** |

The first burst contains 8 cases (initial loading). The remaining 4 steady-state bursts have sizes [1, 1, 2, 2].

### 3.4 Regime Separation Quality

| Metric | Value |
|---|---|
| Log separation | 0.962 |
| Gap-to-burst ratio | 427.4× |

The very high gap-to-burst ratio (427×) confirms a clear separation between intra-burst and inter-burst timescales.

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **Two-regime decomposition confirmed**: The IAT distribution has CV = 1.86 with a clear bimodal structure. The tool's regime detection found `regime = "two_regime"` with log separation 0.96 and gap-to-burst ratio 427×.

2. **Initial burst of 8**: The first 8 cases arrive within ~8 s of each other (intra-burst IATs ≈ 1 s). This represents the initial system loading phase.

3. **Steady-state bursts**: After the initial burst, 4 more bursts arrive with sizes 1 or 2, separated by gaps of 139–800 s.

4. **Release rule is "open"**: The control policy confirms open (uncontrolled) releases, consistent with an exogenous bursty arrival process rather than WIP-controlled arrivals.

### Model Parameters (in `simulation_spec.json`)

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
    "params": {"c": 0.209, "loc": 0.510, "scale": 1.849},
    "mean": 1.11,
    "n": 9,
    "source": "extract_inter_arrival_times"
  },
  "inter_burst_gap": {
    "family": "triang",
    "params": {"c": 0.509, "loc": 139.11, "scale": 660.85},
    "mean": 472.61,
    "n": 4,
    "source": "extract_inter_arrival_times"
  }
}
```

### Simulation Interpretation

1. At simulation start, generate an initial burst of 8 cases (size drawn from burst_size distribution, which includes 8 as a possible value).
2. Cases within each burst are spaced by `intra_burst_iat` (~1 s).
3. After each burst, wait for `inter_burst_gap` (~473 s mean) before the next burst.
4. Repeat until the desired simulation horizon is reached.

## 5. Caveats

- **Small sample**: Only 14 cases (13 IATs, 5 bursts) were used. The burst-size distribution has only 5 observations; the inter-burst gap has only 4. Parameter estimates have high uncertainty.
- **Triangular fits**: With n=4 for gaps and n=9 for intra-burst IATs, triangular distributions are used as simple parametric approximations. These should be validated against simulation output.
- **Initial burst**: The burst of 8 is a single observation. In repeated simulation runs, the initial burst size may vary. Consider fixing it at 8 for the warm-up period if the simulation requires a specific initial loading pattern.
