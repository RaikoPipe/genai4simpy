# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Data Summary

| Property | Value |
|---|---|
| Source column | `time:timestamp` (earliest per case) |
| Total cases in log | 18 |
| Cases excluded (censored) | 4: WF_104_21, WF_108_18, WF_109_16, WF_1107_17 |
| Cases used for estimation | 14 |
| Inter-arrival intervals | 13 |
| Observation span | 1900.39 s (~31.7 min) |

## 2. Overall IAT Statistics (No Gaps Removed)

The overall IAT distribution mixes two distinct regimes (intra-burst and inter-burst). These statistics describe the raw arrival process without removing any gaps.

| Statistic | Value |
|---|---|
| Mean | 146.18 s |
| Std | 271.39 s |
| CV | 1.86 |
| Min | 0.51 s |
| Median | 1.48 s |
| Max | 799.96 s |

The high coefficient of variation (CV = 1.86) and the large gap between median (1.48 s) and mean (146.18 s) indicate a strongly bimodal arrival process — cases arrive in tight bursts separated by long idle periods.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool detected a **two-regime** structure using a threshold of 18.12 s (derived from log-space separation of the IAT distribution).

### 3.1 Intra-Burst IATs (within bursts)

| Statistic | Value |
|---|---|
| Count | 9 intervals |
| Mean | 1.11 s |
| Std | 0.61 s |
| CV | 0.55 |
| Min | 0.51 s |
| Median | 0.90 s |
| Max | 2.36 s |

Cases within a burst arrive within ~1 s of each other, consistent with near-simultaneous releases.

### 3.2 Inter-Burst Gaps (between bursts)

| Statistic | Value |
|---|---|
| Count | 4 gaps |
| Mean | 472.61 s (~7.9 min) |
| Std | 299.00 s |
| CV | 0.63 |
| Min | 139.11 s (~2.3 min) |
| Median | 475.69 s (~7.9 min) |
| Max | 799.96 s (~13.3 min) |

Gaps between bursts range from ~2.3 to ~13.3 minutes.

### 3.3 Burst-Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 5 |
| Burst sizes | [8, 1, 1, 2, 2] |
| Mean burst size | 2.8 |
| Categorical distribution | P(1) = 0.4, P(2) = 0.4, P(8) = 0.2 |

The first burst (8 cases) is the initial loading of the system. Subsequent bursts are smaller (1–2 cases each).

### 3.4 Regime Separation Quality

| Metric | Value |
|---|---|
| Threshold | 18.12 s |
| Log-space separation | 0.96 |
| Gap-to-burst ratio | 427.4× |

The very high gap-to-burst ratio (427×) confirms a clear separation between the two regimes.

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **Two-regime detection**: The tool's regime analysis (`regime: "two_regime"`) confirms a clear bimodal structure with log-space separation of 0.96 and a 427× gap-to-burst ratio.
2. **Open release rule**: The `control_policies.release_rule` is `"open (bursty releases)"` — not WIP-capped — ruling out the `wip_controlled` model.
3. **High CV**: The overall CV of 1.86 is far too high for a simple renewal process (exponential would have CV = 1.0). A burst model captures the bimodal structure.
4. **Initial burst**: The first burst of 8 cases represents the initial system loading. This is captured as part of the burst-size distribution (P(8) = 0.2).

### Model Parameters (from `extract_inter_arrival_times`)

| Component | Distribution | Parameters | n |
|---|---|---|---|
| **Burst size** | Categorical | values=[1, 2, 8], probs=[0.4, 0.4, 0.2] | 5 |
| **Intra-burst IAT** | Triangular | a=0.51, c=2.36, b=2.36 (mode at 0.72) | 9 |
| **Inter-burst gap** | Triangular | a=139.11, c=699.96, b=800.0 (mode at 699.96) | 4 |

### Simulation Interpretation

To generate arrivals:
1. Sample a burst size K from the categorical distribution.
2. Generate K arrivals spaced by intra-burst IAT samples (triangular).
3. Wait for an inter-burst gap (triangular) before the next burst.

## 5. Notes and Caveats

- **Small sample**: Only 5 bursts and 4 inter-burst gaps were observed. The triangular fits are based on very few data points and should be validated with additional data.
- **Initial burst**: The first burst of 8 cases may represent a one-time system initialization rather than a recurring pattern. The P(8) = 0.2 probability reflects this single observation out of 5 bursts.
- **Excluded cases**: 4 censored cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) were excluded from estimation per the extraction plan.
- **No trace replay**: The model uses fitted distributions, not observed timestamps.
