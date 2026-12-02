# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

This report documents the extraction of the arrival (release) process for the Fischertechnik Lab C simulation. Case arrival times are derived from the earliest `time:timestamp` on the `scheduled` row of the first activity (`/hbw/unload`) for each case.

**Data source:** `eventlog_cleaned.parquet` — 37 cases, no censored cases excluded.

## 2. Overall Inter-Arrival Statistics (No Gaps Removed)

| Statistic | Value |
|---|---|
| Cases | 37 |
| Observation span | 4656.44 s |
| IAT count | 36 |
| Mean IAT | 129.35 s |
| Std dev | 264.36 s |
| Coefficient of variation (CV) | 2.04 |
| Median IAT | 1.64 s |
| Min IAT | 0.51 s |
| Max IAT | 989.28 s |

The very high CV (2.04) and the large gap between median (1.64 s) and mean (129.35 s) indicate a **bimodal arrival process**: short gaps within bursts and long gaps between bursts.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure:

| Regime | N | Mean (s) | Std (s) | CV | Median (s) | Min (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| Intra-burst IAT | 25 | 1.97 | 3.11 | 1.57 | 1.08 | 0.51 | 16.25 |
| Inter-burst gap | 11 | 418.83 | 334.42 | 0.80 | 416.82 | 33.30 | 989.28 |

**Separation metrics:**
- Threshold: 23.26 s
- Log separation: 0.888
- Gap-to-burst ratio: 212.2×

The two regimes are well-separated (ratio > 200×), confirming a bursty arrival pattern.

## 4. Burst Structure

| Metric | Value |
|---|---|
| Number of bursts | 12 |
| Burst sizes | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |
| Mean burst size | 3.08 |

### Burst Size Distribution (Categorical)

| Size | Probability |
|---|---|
| 1 | 0.3333 |
| 2 | 0.2500 |
| 3 | 0.0833 |
| 5 | 0.2500 |
| 9 | 0.0833 |

## 5. Chosen Arrival Model

**Model: `two_regime_bursts`**

Rationale:
- The regime decomposition clearly identifies two distinct IAT regimes (CV = 2.04 overall, gap-to-burst ratio = 212.2×).
- 12 bursts with sizes ranging from 1 to 9 cases.
- Intra-burst IATs are short (mean 1.97 s) — cases within a burst arrive almost simultaneously.
- Inter-burst gaps are long (mean 418.83 s ≈ 7 minutes) — substantial idle periods between bursts.
- The control policy is "open (bursty releases)" — not WIP-capped.
- Modest completion-triggered release lift (10.8%, 3.3× over chance) is not strong enough to justify a closed-loop (WIP-controlled) model.

### Model Parameters (written to `simulation_spec.json`)

**Burst size:** Categorical distribution over {1, 2, 3, 5, 9} with probabilities [0.3333, 0.25, 0.0833, 0.25, 0.0833].

**Intra-burst IAT:** Empirical quantiles (n=25, mean=1.97 s).

**Inter-burst gap:** Empirical quantiles (n=11, mean=418.83 s).

## 6. Simulation Implementation Notes

To simulate arrivals:
1. Sample a burst size K from the categorical distribution.
2. Generate K cases, spacing consecutive arrivals within the burst using the intra-burst IAT distribution.
3. After the burst, wait for an inter-burst gap sampled from the gap distribution before the next burst.

This preserves the observed bursty structure without replaying observed timestamps.
