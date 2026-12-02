# Arrivals Specification

## Model

**Type:** `two_regime_bursts`

Arrivals are modeled as a compound burst process: bursts of cases arrive separated by long gaps, with cases within each burst arriving in rapid succession.

## Components

### Burst Size

| Parameter | Value |
|-----------|-------|
| Family | categorical |
| Values | [1, 2, 8] |
| Probabilities | [0.50, 0.33, 0.17] |
| Mean | 2.50 |
| Observations | 6 |
| Source | extract_inter_arrival_times |

### Intra-Burst Inter-Arrival Time

| Parameter | Value |
|-----------|-------|
| Family | triang |
| loc (min) | 0.51 s |
| c (mode offset) | 0.21 |
| scale (range) | 1.85 s |
| Mean | 1.11 s |
| Observations | 9 |
| Source | extract_inter_arrival_times |

### Inter-Burst Gap

| Parameter | Value |
|-----------|-------|
| Family | triang |
| loc (min) | 93.41 s |
| c (mode offset) | 0.32 |
| scale (range) | 706.55 s |
| Mean | 396.77 s |
| Observations | 5 |
| Source | extract_inter_arrival_times |

## Simulation Logic

1. Sample a burst size K from the categorical distribution.
2. Generate K cases, spaced by intra-burst IAT samples (triangular).
3. Wait for an inter-burst gap (triangular) before the next burst.

## Notes

- Right-censored cases (WF_104_21, WF_108_18, WF_109_16) excluded from estimation.
- Effective sample: 15 cases, 14 inter-arrival times.
- Small sample caveat: only 5 inter-burst gaps and 9 intra-burst IATs observed.
