# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Overview

This report documents the extraction and modelling of the case arrival (release) process from the cleaned event log. Arrivals are identified as the earliest `scheduled` lifecycle timestamp per case. Four left-censored cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from arrival estimation as they were already in-progress at the window start.

| Metric | Value |
|---|---|
| Cases used | 14 (of 18 total; 4 censored excluded) |
| Inter-arrival observations | 13 |
| Observation window | 1900.39 s (~31.7 min) |

## 2. Global Inter-Arrival Statistics (No Gaps Removed)

The raw inter-arrival times exhibit high variability due to the bursty nature of arrivals. Long gaps between bursts are part of the arrival process and are **not** removed.

| Statistic | Value (seconds) |
|---|---|
| Mean | 146.18 |
| Std Dev | 271.39 |
| CV | 1.86 |
| Min | 0.51 |
| Median | 1.48 |
| Max | 799.96 |
| Zero IATs | 0 |

The high coefficient of variation (CV = 1.86 >> 1) confirms a non-Poisson, bursty arrival process. A single exponential renewal model would be inappropriate.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool performs a two-regime decomposition separating **intra-burst** inter-arrival times from **inter-burst gaps**.

### 3.1 Detection Parameters

| Parameter | Value |
|---|---|
| Regime classification | **two_regime** |
| Separation threshold | 18.12 s |
| Log separation score | 0.962 |
| Gap-to-burst ratio | 427.4× |

The large gap-to-burst ratio (427×) and high log separation (0.96) strongly support a two-regime burst model.

### 3.2 Intra-Burst Inter-Arrival Times

Within-burst IATs represent the spacing between consecutive cases arriving in the same burst.

| Statistic | Value (seconds) |
|---|---|
| Observations (n) | 9 |
| Mean | 1.11 |
| Std Dev | 0.61 |
| CV | 0.55 |
| Min | 0.51 |
| Median | 0.90 |
| Max | 2.36 |

**Fitted distribution:** Triangular
- `loc` (a): 0.51 s
- `c`: 0.209 (mode at 0.89 s)
- `scale` (b-a): 1.85 s → `b` = 2.36 s

### 3.3 Inter-Burst Gaps

Gap IATs represent the waiting time between the last case of one burst and the first case of the next burst.

| Statistic | Value (seconds) |
|---|---|
| Observations (n) | 4 |
| Mean | 472.61 |
| Std Dev | 299.00 |
| CV | 0.63 |
| Min | 139.11 |
| Median | 475.69 |
| Max | 799.96 |

**Fitted distribution:** Triangular
- `loc` (a): 139.11 s
- `c`: 0.509 (mode at 475.69 s)
- `scale` (b-a): 660.85 s → `b` = 799.96 s

### 3.4 Burst Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 5 |
| Mean burst size | 2.80 |
| Burst sizes observed | [8, 1, 1, 2, 2] |

**Fitted distribution:** Categorical
- P(size=1) = 0.40
- P(size=2) = 0.40
- P(size=8) = 0.20

Note: the first burst (size 8) corresponds to the initial batch of cases released at the start of the observation window. The remaining 4 bursts have sizes {1, 1, 2, 2}.

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **Regime detection:** The tool classified the arrival process as `two_regime` with a log separation score of 0.962 and a gap-to-burst ratio of 427×.
2. **High CV:** Global CV of 1.86 far exceeds the CV=1 expected under a Poisson/renewal process.
3. **Control policy:** The `release_rule` is "open (bursty releases)" — not WIP-capped — confirming an exogenous bursty arrival process.
4. **Domain consistency:** The extraction plan and topology report both identify bursty arrivals with ~7 bursts, consistent with the 5 bursts detected from the 14 non-censored cases.

### Model Parameters (written to `spec/arrivals`)

| Component | Distribution | Parameters | Mean | n |
|---|---|---|---|---|
| Burst size | Categorical | values=[1,2,8], probs=[0.4,0.4,0.2] | 2.80 | 5 |
| Intra-burst IAT | Triangular | a=0.51, mode=0.89, b=2.36 | 1.11 | 9 |
| Inter-burst gap | Triangular | a=139.11, mode=475.69, b=799.96 | 472.61 | 4 |

### Simulation Interpretation

In the discrete-event simulation, arrivals are generated as follows:
1. Draw a burst size K from the categorical distribution.
2. Generate K cases, spaced by independent draws from the intra-burst IAT distribution.
3. After the burst, wait for a gap drawn from the inter-burst gap distribution before the next burst.

The first burst (size 8) represents the initial batch of cases present at the start of the observation window. In simulation, this can be modelled as an initial warm-up burst followed by the steady-state burst process.

## 5. Data Quality Notes

- **Left-censored cases excluded:** 4 cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) were already in the system at the window start and excluded from arrival estimation.
- **Small sample for gaps:** Only 4 inter-burst gaps were observed. The triangular fit uses the observed min/median/max as parameters. This should be validated with additional data if available.
- **Initial burst size 8:** The first burst is unusually large (8 cases) compared to subsequent bursts (1-2 cases). This may reflect a warm-up/loading phase rather than steady-state behaviour.
