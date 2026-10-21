# Arrivals Specification — Fischertechnik Lab B

## Model

**Type:** `two_regime_bursts`

Arrivals follow a bursty pattern: cases arrive in batches (bursts) separated by long idle gaps. Within each burst, cases are released in quick succession.

## Parameters

### Burst Size

- **Family:** categorical
- **Values:** [1, 2, 4, 5, 6, 9]
- **Probabilities:** [0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714]
- **Mean:** 2.714
- **n:** 14 bursts
- **Source:** extract_inter_arrival_times

### Intra-Burst Inter-Arrival Time

- **Family:** empirical_quantiles
- **Mean:** 2.444 s
- **n:** 24 observations
- **Source:** extract_inter_arrival_times

| Quantile | Value (s) |
|----------|-----------|
| 0.00 | 0.563 |
| 0.05 | 0.628 |
| 0.10 | 0.651 |
| 0.15 | 0.676 |
| 0.20 | 0.706 |
| 0.25 | 0.741 |
| 0.30 | 0.874 |
| 0.35 | 0.975 |
| 0.40 | 1.153 |
| 0.45 | 1.334 |
| 0.50 | 1.443 |
| 0.55 | 1.641 |
| 0.60 | 1.817 |
| 0.65 | 2.305 |
| 0.70 | 2.745 |
| 0.75 | 3.051 |
| 0.80 | 3.602 |
| 0.85 | 4.863 |
| 0.90 | 5.715 |
| 0.95 | 6.570 |
| 1.00 | 9.873 |

### Inter-Burst Gap

- **Family:** empirical_quantiles
- **Mean:** 394.672 s
- **n:** 13 observations
- **Source:** extract_inter_arrival_times

| Quantile | Value (s) |
|----------|-----------|
| 0.00 | 32.267 |
| 0.05 | 50.077 |
| 0.10 | 87.483 |
| 0.15 | 164.081 |
| 0.20 | 191.110 |
| 0.25 | 193.353 |
| 0.30 | 197.002 |
| 0.35 | 207.392 |
| 0.40 | 231.265 |
| 0.45 | 261.188 |
| 0.50 | 294.136 |
| 0.55 | 297.247 |
| 0.60 | 324.094 |
| 0.65 | 398.412 |
| 0.70 | 445.197 |
| 0.75 | 478.216 |
| 0.80 | 506.125 |
| 0.85 | 591.516 |
| 0.90 | 791.872 |
| 0.95 | 1049.854 |
| 1.00 | 1336.649 |

## Variant Mix

| Variant | Cases | Probability |
|---------|-------|-------------|
| WF_101 | 6 | 0.1579 |
| WF_102 | 5 | 0.1316 |
| WF_103 | 5 | 0.1316 |
| WF_104 | 5 | 0.1316 |
| WF_105 | 4 | 0.1053 |
| WF_108 | 3 | 0.0789 |
| WF_109 | 4 | 0.1053 |
| WF_1106 | 4 | 0.1053 |
| WF_1107 | 2 | 0.0526 |

## Notes

- WF_102_16 excluded (single-event truncation artifact); 37 cases used for IAT extraction
- Burst threshold: 17.849 s (auto-detected via log-separation analysis)
- Empirical quantiles used due to small sample sizes (n=13–24) and high variability
- Release rule: open (bursty releases), no WIP cap
