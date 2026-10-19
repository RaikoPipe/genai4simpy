# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Overview

This report documents the extraction of inter-arrival times (IAT) for the arrival (release) process from the cleaned event log. The analysis uses 14 usable cases (18 total minus 4 right-censored exclusions).

**Excluded cases (right-censored):** `WF_104_21`, `WF_108_18`, `WF_109_16`, `WF_1107_17`

**Arrival model chosen:** `two_regime_bursts` — arrivals occur in bursts separated by long gaps.

---

## 2. Global IAT Statistics (No Gaps Removed)

| Statistic | Value |
|---|---|
| Cases analyzed | 14 |
| Time span | 1900.39 s |
| Mean IAT | 146.18 s |
| Std dev | 271.39 s |
| Coefficient of variation (CV) | 1.86 |
| Min IAT | 0.51 s |
| Median IAT | 1.48 s |
| Max IAT | 799.96 s |
| Zero IATs | 0 |

The high CV (1.86) and the large gap between median (1.48 s) and mean (146.18 s) indicate a strongly bimodal arrival process — short intra-burst intervals mixed with long inter-burst gaps.

---

## 3. Regime Decomposition

The algorithm detected a **two-regime** structure with a separation threshold of **18.12 s** (log separation = 0.962, gap-to-burst ratio = 427.4).

### 3.1 Intra-Burst IATs (9 observations)

| Statistic | Value |
|---|---|
| Count | 9 |
| Mean | 1.11 s |
| Std dev | 0.61 s |
| CV | 0.55 |
| Median | 0.90 s |
| Min | 0.51 s |
| Max | 2.36 s |

Cases within a burst arrive within ~1–2 seconds of each other.

### 3.2 Inter-Burst Gaps (4 observations)

| Statistic | Value |
|---|---|
| Count | 4 |
| Mean | 472.61 s |
| Std dev | 299.00 s |
| CV | 0.63 |
| Median | 475.69 s |
| Min | 139.11 s |
| Max | 799.96 s |

Gaps between bursts range from ~140 s to ~800 s, with a mean of ~473 s (~7.9 min).

### 3.3 Burst-Size Distribution (5 bursts)

| Burst Size | Probability |
|---|---|
| 1 | 0.40 |
| 2 | 0.40 |
| 8 | 0.20 |

Mean burst size: **2.8 cases**. The first burst (size 8) represents the initial system startup / batch loading. The remaining 4 bursts are small (1–2 cases each).

---

## 4. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The regime detection algorithm identified two distinct IAT regimes (CV = 1.86 overall, with clear bimodal separation).
- The `control_policies.release_rule` is `"open (bursty releases)"` — not WIP-capped.
- The gap-to-burst ratio of 427× confirms that inter-burst gaps dominate the timeline.
- The extraction plan explicitly calls for a two-phase model (initial burst + steady-state).

### 4.1 Model Parameters

**Burst size** (categorical):
- Values: [1, 2, 8]
- Probabilities: [0.4, 0.4, 0.2]
- Mean: 2.8

**Intra-burst IAT** (triangular):
- Parameters: loc=0.51, c=0.21, scale=1.85
- Mean: 1.11 s
- n=9 observations

**Inter-burst gap** (triangular):
- Parameters: loc=139.11, c=0.51, scale=660.85
- Mean: 472.61 s
- n=4 observations

---

## 5. Simulation Implementation Notes

1. **Initial burst:** The first burst of 8 cases represents system startup. In simulation, this can be modeled as an initial batch of 8 cases arriving at t=0, spaced by intra-burst IATs (~1 s each).

2. **Steady-state arrivals:** After the initial burst, generate subsequent bursts by:
   - Sampling a gap from the inter-burst gap distribution (triangular, mean 473 s).
   - Sampling a burst size from the categorical distribution (1, 2, or 8 cases).
   - Spacing cases within each burst by intra-burst IATs (triangular, mean 1.1 s).

3. **Data sparsity warning:** Only 4 inter-burst gaps and 9 intra-burst IATs were observed. The triangular distributions are fitted to very small samples; treat these as indicative rather than precise.

4. **No trace replay:** The model uses fitted distributions, not observed timestamps. This ensures the simulation generates novel arrival patterns consistent with the observed process.

---

## 6. Source

All parameters extracted by `extract_inter_arrival_times` tool from `eventlog_cleaned.parquet` (14 cases, 4 censored excluded). Written to `simulation_spec.json` under the `arrivals` section.
