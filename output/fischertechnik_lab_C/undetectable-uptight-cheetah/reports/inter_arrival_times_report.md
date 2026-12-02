# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

This report documents the extraction of inter-arrival times (IATs) for the **global arrival process** into the Fischertechnik Lab C manufacturing system. Arrivals are identified as `/hbw/unload` `start` transitions — the first activity each case encounters upon entering the system.

| Metric | Value |
|---|---|
| Total cases | 37 |
| Observation window | 4,656.4 s (~77.6 min) |
| IAT observations | 36 (n−1 between consecutive arrivals) |
| Overall mean IAT | 129.35 s |
| Overall median IAT | 1.64 s |
| Overall CV | 2.04 |
| Min IAT | 0.51 s |
| Max IAT | 989.28 s |

## 2. Overall IAT Distribution (No Gaps Removed)

The raw inter-arrival time distribution is highly bimodal:

- **Mean**: 129.35 s (heavily influenced by long inter-burst gaps)
- **Median**: 1.64 s (reflects the dense intra-burst spacing)
- **CV**: 2.04 (very high variability, indicating mixed regimes)
- **Range**: 0.51 s – 989.28 s

The large gap between median (1.64 s) and mean (129.35 s) immediately signals a **two-regime arrival process**: short intra-burst intervals mixed with long inter-burst gaps.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool performed a two-regime decomposition using a threshold of **23.26 s** (automatically determined). The log-separation score of **0.888** and gap-to-burst ratio of **212.2×** confirm a clear bimodal structure.

### 3.1 Intra-Burst IATs (25 observations)

Short gaps between consecutive cases within the same burst:

| Statistic | Value |
|---|---|
| Count (n) | 25 |
| Mean | 1.97 s |
| Std | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

Cases within a burst arrive rapidly, typically within 1–2 seconds of each other. The high CV (1.57) reflects some variability in intra-burst spacing, with a few longer gaps (up to 16.25 s) within larger bursts.

### 3.2 Inter-Burst Gaps (11 observations)

Long gaps between bursts:

| Statistic | Value |
|---|---|
| Count (n) | 11 |
| Mean | 418.83 s (~6.98 min) |
| Std | 334.42 s |
| CV | 0.80 |
| Median | 416.82 s (~6.95 min) |
| Min | 33.30 s |
| Max | 989.28 s (~16.49 min) |

Inter-burst gaps average ~7 minutes, with substantial variability (CV = 0.80). The minimum gap of 33.30 s is still well above the intra-burst threshold, confirming the regime separation.

### 3.3 Burst Size Distribution (12 bursts)

| Statistic | Value |
|---|---|
| Number of bursts | 12 |
| Mean burst size | 3.08 cases |
| Burst sizes observed | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |

The categorical burst size distribution:

| Burst Size | Probability |
|---|---|
| 1 | 0.3333 |
| 2 | 0.2500 |
| 3 | 0.0833 |
| 5 | 0.2500 |
| 9 | 0.0833 |

Burst sizes range from 1 to 9 cases. Single-case bursts are most common (33%), followed by size-2 and size-5 bursts (25% each). The largest burst contained 9 cases.

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **Clear bimodal structure**: The CV of 2.04 and the 212× gap-to-burst ratio unambiguously indicate two distinct regimes.
2. **Release rule**: The control policy specifies `"open (bursty releases)"` — not WIP-capped — confirming bursty arrivals rather than controlled release.
3. **Physical interpretation**: Cases are released in batches (bursts) from the order entry system, with long idle periods between batches. This is consistent with a manual or semi-automated order release process.
4. **Single global arrival**: All cases enter through `/hbw/unload` as a single stream; variant assignment (9 variants) follows process-model proportions after arrival.

### Model Components

The arrival process is modeled as:

1. **Burst size** (categorical): Sample from {1, 2, 3, 5, 9} with probabilities {0.3333, 0.25, 0.0833, 0.25, 0.0833}
2. **Inter-burst gap** (empirical quantiles): Sample the time between consecutive bursts (mean 418.83 s, n=11)
3. **Intra-burst IAT** (empirical quantiles): Sample the spacing between consecutive cases within a burst (mean 1.97 s, n=25)

### Simulation Logic

```
while simulation_running:
    gap = sample(inter_burst_gap)
    wait(gap)
    burst_size = sample(burst_size_distribution)
    for i in range(burst_size):
        if i > 0:
            wait(sample(intra_burst_iat))
        case = create_case(variant=sample(variant_mixture))
        arrive(case, resource="hbw_2", activity="/hbw/unload")
```

## 5. Variant Assignment

After global arrival, each case is assigned a variant according to the process-model proportions (9 variants, probabilities from the `variants` spec section). The most common variants are:

| Variant | Probability |
|---|---|
| WF_1106 | 0.1622 |
| WF_102 | 0.1351 |
| WF_103 | 0.1351 |
| WF_101 | 0.1081 |
| WF_105 | 0.1081 |
| WF_1107 | 0.1081 |
| WF_104 | 0.0811 |
| WF_108 | 0.0811 |
| WF_109 | 0.0811 |

## 6. Data Quality Notes

- **No censored cases excluded**: The `initial_state` specifies `wip_at_start: 0` and `cases_in_progress: []`, so no left-censored cases were excluded from IAT estimation.
- **Failed cases included**: WF_101_26 and WF_101_28 (failed at `/hbw/unload`) are included in the arrival count as they represent legitimate arrivals that entered the system.
- **Empirical quantiles used**: Due to limited sample sizes (n=11 for inter-burst gaps, n=25 for intra-burst IATs), empirical quantile distributions are used instead of parametric fits to preserve the observed variability without distributional assumptions.

## 7. Spec Section Written

The `arrivals` section of the simulation spec has been written with:
- `model`: `two_regime_bursts`
- `burst_size`: categorical distribution over {1, 2, 3, 5, 9}
- `intra_burst_iat`: empirical quantiles (n=25, mean=1.97 s)
- `inter_burst_gap`: empirical quantiles (n=11, mean=418.83 s)

All parameters sourced from `extract_inter_arrival_times` tool output.
