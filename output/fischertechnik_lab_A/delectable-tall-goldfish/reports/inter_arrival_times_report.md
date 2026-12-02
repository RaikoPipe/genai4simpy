# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Overview

This report characterizes the arrival (release) process for cases entering the Fischertechnik Lab A system. Arrivals are extracted from the `time:timestamp` of the first activity (`/hbw/unload`) per case, using the cleaned event log.

**Cases used:** 14 (excluded 4 incomplete/censored cases: WF_104_21, WF_108_18, WF_109_16, WF_1107_17)
**Total IATs computed:** 13
**Observation window:** 1900.39 s

## 2. Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|---|---|
| Mean IAT | 146.18 s |
| Std Dev | 271.39 s |
| CV | 1.86 |
| Median | 1.48 s |
| Min | 0.51 s |
| Max | 799.96 s |

The very high coefficient of variation (CV = 1.86) and the large gap between median (1.48 s) and mean (146.18 s) indicate a **bimodal arrival process**: near-simultaneous bursts separated by long idle gaps.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure:

| Metric | Value |
|---|---|
| Regime | two_regime |
| Separation threshold | 18.12 s |
| Log separation | 0.962 |
| Gap-to-burst ratio | 427.4× |

### 3.1 Intra-Burst IATs (within-burst spacing)

| Statistic | Value |
|---|---|
| Count (n) | 9 |
| Mean | 1.11 s |
| Std Dev | 0.61 s |
| CV | 0.55 |
| Median | 0.90 s |
| Min | 0.51 s |
| Max | 2.36 s |

Within-burst inter-arrival times are short (sub-3 seconds), consistent with near-simultaneous case releases.

### 3.2 Inter-Burst Gaps (between-burst spacing)

| Statistic | Value |
|---|---|
| Count (n) | 4 |
| Mean | 472.61 s |
| Std Dev | 299.00 s |
| CV | 0.63 |
| Median | 475.69 s |
| Min | 139.11 s |
| Max | 799.96 s |

Gaps between bursts range from ~2.3 min to ~13.3 min, with a mean of ~7.9 min.

### 3.3 Burst Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 5 |
| Mean burst size | 2.8 |
| Observed sizes | [8, 1, 1, 2, 2] |

The first burst is large (8 cases), followed by smaller bursts of 1–2 cases.

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

Rationale:
- The regime decomposition clearly identifies two distinct IAT regimes (CV = 1.86 overall, with a 427× gap-to-burst ratio).
- The `control_policies.release_rule` is "open (bursty releases)" — not WIP-capped.
- A single renewal process would be inappropriate given the bimodal distribution.

### Model Parameters (written to `simulation_spec.json`)

| Component | Distribution | Parameters | n |
|---|---|---|---|
| **Burst size** | Categorical | values=[1, 2, 8], probs=[0.4, 0.4, 0.2] | 5 |
| **Intra-burst IAT** | Triangular | loc=0.51, c=0.209, scale=1.85 (mean=1.11 s) | 9 |
| **Inter-burst gap** | Triangular | loc=139.11, c=0.509, scale=660.85 (mean=472.61 s) | 4 |

### Simulation Interpretation

The arrival process generates bursts of cases:
1. Sample a burst size from the categorical distribution (1, 2, or 8 cases).
2. Within each burst, space cases by sampling from the intra-burst IAT distribution (~1 s apart).
3. Between bursts, wait by sampling from the inter-burst gap distribution (~473 s apart).

## 5. Caveats

- **Small sample:** Only 5 bursts and 4 gaps observed. The triangular fits are parametric approximations with limited data. Flag for manual review.
- **First burst is atypical:** The initial burst of 8 cases may represent a warm-up/load scenario not repeated in steady-state. Consider whether the simulation should start with a similar initial burst or model only the steady-state pattern.
- **Excluded cases:** 4 cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) were excluded as incomplete/censored.
