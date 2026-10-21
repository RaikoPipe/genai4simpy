# Arrivals Spec — Fischertechnik Lab B (Miniature Artificial Pillbug)

## Model

**Type:** `two_regime_bursts`

Cases arrive in bursts. A burst is generated after an inter-burst gap, and cases within the burst are spaced by intra-burst IATs.

## Burst Size

| Parameter | Value |
|---|---|
| Family | categorical |
| Values | [1, 2, 4, 5, 6, 9] |
| Probabilities | [0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714] |
| Mean | 2.714 |
| n (bursts) | 14 |
| Source | extract_inter_arrival_times |

## Intra-Burst IAT

| Parameter | Value |
|---|---|
| Family | empirical_quantiles |
| Mean | 2.4435 s |
| n (IATs) | 24 |
| Source | extract_inter_arrival_times |

### Quantiles

| Quantile | Value (s) |
|---|---|
| 0.00 | 0.5625 |
| 0.05 | 0.6276 |
| 0.10 | 0.6507 |
| 0.15 | 0.6756 |
| 0.20 | 0.7055 |
| 0.25 | 0.7409 |
| 0.30 | 0.8741 |
| 0.35 | 0.9747 |
| 0.40 | 1.1527 |
| 0.45 | 1.3343 |
| 0.50 | 1.4428 |
| 0.55 | 1.6407 |
| 0.60 | 1.8171 |
| 0.65 | 2.3052 |
| 0.70 | 2.7451 |
| 0.75 | 3.0515 |
| 0.80 | 3.6017 |
| 0.85 | 4.8629 |
| 0.90 | 5.7152 |
| 0.95 | 6.5699 |
| 1.00 | 9.8728 |

## Inter-Burst Gap

| Parameter | Value |
|---|---|
| Family | empirical_quantiles |
| Mean | 394.6721 s |
| n (gaps) | 13 |
| Source | extract_inter_arrival_times |

### Quantiles

| Quantile | Value (s) |
|---|---|
| 0.00 | 32.2674 |
| 0.05 | 50.0768 |
| 0.10 | 87.4826 |
| 0.15 | 164.0813 |
| 0.20 | 191.1099 |
| 0.25 | 193.3535 |
| 0.30 | 197.0022 |
| 0.35 | 207.3923 |
| 0.40 | 231.2652 |
| 0.45 | 261.1879 |
| 0.50 | 294.1356 |
| 0.55 | 297.2473 |
| 0.60 | 324.0943 |
| 0.65 | 398.4119 |
| 0.70 | 445.1972 |
| 0.75 | 478.2162 |
| 0.80 | 506.1251 |
| 0.85 | 591.5162 |
| 0.90 | 791.8717 |
| 0.95 | 1049.8537 |
| 1.00 | 1336.6488 |

## Variant Mix

| Variant | Count | Probability |
|---|---|---|
| WF_101 | 6 | 0.158 |
| WF_102 | 5 | 0.132 |
| WF_103 | 5 | 0.132 |
| WF_104 | 5 | 0.132 |
| WF_105 | 4 | 0.105 |
| WF_108 | 3 | 0.079 |
| WF_109 | 4 | 0.105 |
| WF_1106 | 4 | 0.105 |
| WF_1107 | 2 | 0.053 |
| **Total** | **38** | **1.000** |
