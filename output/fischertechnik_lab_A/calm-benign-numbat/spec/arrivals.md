# Arrivals Spec — Fischertechnik Lab A

## Model

**Type:** `two_regime_bursts`

Arrivals are modelled as bursts of cases separated by long gaps. Each burst contains K cases (drawn from the burst size distribution), with cases within a burst spaced by short intra-burst inter-arrival times. Bursts are separated by inter-burst gaps.

## Parameters

### Burst Size

| Field | Value |
|---|---|
| Family | `categorical` |
| Values | [1, 2, 8] |
| Probabilities | [0.4, 0.4, 0.2] |
| Mean | 2.80 |
| Observations (n) | 5 |
| Source | `extract_inter_arrival_times` |

### Intra-Burst Inter-Arrival Time

| Field | Value |
|---|---|
| Family | `triang` |
| loc (a) | 0.509594 s |
| c (mode fraction) | 0.209064 |
| scale (b − a) | 1.849395 s |
| Derived mode | 0.89 s |
| Derived upper (b) | 2.36 s |
| Mean | 1.1058 s |
| Observations (n) | 9 |
| Source | `extract_inter_arrival_times` |

### Inter-Burst Gap

| Field | Value |
|---|---|
| Family | `triang` |
| loc (a) | 139.109888 s |
| c (mode fraction) | 0.50931 |
| scale (b − a) | 660.846737 s |
| Derived mode | 475.69 s |
| Derived upper (b) | 799.96 s |
| Mean | 472.6095 s |
| Observations (n) | 4 |
| Source | `extract_inter_arrival_times` |

## Simulation Logic

1. Draw burst size K ~ Categorical({1: 0.4, 2: 0.4, 8: 0.2}).
2. For each of the K cases in the burst, schedule arrival after a delay drawn from Intra-Burst IAT (Triangular).
3. After the burst completes, wait for a gap drawn from Inter-Burst Gap (Triangular) before the next burst.

## Notes

- 4 left-censored cases excluded: WF_104_21, WF_108_18, WF_109_16, WF_1107_17.
- 14 cases, 13 inter-arrival observations used.
- First burst (size 8) corresponds to the initial loading phase; subsequent bursts are smaller (1-2 cases).
- Only 4 inter-burst gaps observed; triangular fit uses observed min/median/max. Validate with more data if available.
