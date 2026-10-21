# Arrival Process — Fischertechnik Lab B

**Model:** `two_regime_bursts` (compound burst model)
**Source:** `extract_inter_arrival_times` on 38 cases, 37 inter-arrival intervals
**Observation window:** ~5,189 s

---

## Model Description

Arrivals occur in bursts. The process is modeled as:

1. **Inter-burst gap** — wait time between consecutive bursts
2. **Burst size** — number of cases in each burst
3. **Intra-burst IAT** — spacing between consecutive cases within a burst

---

## Parameters

### Burst Size (categorical)

| Size | Probability |
|------|-------------|
| 1 | 0.5714 |
| 2 | 0.0714 |
| 4 | 0.1429 |
| 5 | 0.0714 |
| 6 | 0.0714 |
| 9 | 0.0714 |

- **Mean:** 2.714 cases per burst
- **Observed:** 14 bursts
- **Source:** `extract_inter_arrival_times`

### Intra-Burst IAT (empirical quantiles, seconds)

| Quantile | Value (s) |
|----------|-----------|
| 0.00 | 0.56 |
| 0.10 | 0.65 |
| 0.25 | 0.74 |
| 0.50 | 1.44 |
| 0.75 | 3.05 |
| 0.90 | 5.72 |
| 1.00 | 9.87 |

- **Mean:** 2.44 s
- **Observed:** 24 intra-burst intervals
- **Source:** `extract_inter_arrival_times`

### Inter-Burst Gap (empirical quantiles, seconds)

| Quantile | Value (s) |
|----------|-----------|
| 0.00 | 32.27 |
| 0.10 | 87.48 |
| 0.25 | 193.35 |
| 0.50 | 294.14 |
| 0.75 | 478.22 |
| 0.90 | 1,049.85 |
| 1.00 | 1,336.65 |

- **Mean:** 394.67 s (~6.6 min)
- **Observed:** 13 inter-burst gaps
- **Source:** `extract_inter_arrival_times`

---

## Simulation Implementation

```
loop:
    gap = sample(inter_burst_gap)
    wait(gap)
    n = sample(burst_size)
    release(case_1)
    for i in 2..n:
        iat = sample(intra_burst_iat)
        wait(iat)
        release(case_i)
```

---

## Evidence Summary

| Metric | Value |
|--------|-------|
| Regime | two_regime |
| Gap-to-burst ratio | 161.5× |
| Log separation | 0.882 |
| Separation threshold | 17.85 s |
| Global CV | 1.999 |
| Global mean IAT | 140.25 s |
| Global median IAT | 3.19 s |

The high CV and bimodal distribution confirm that a single renewal process is inappropriate. The compound burst model preserves both the short intra-burst spacing (~2.4 s) and the long inter-burst gaps (~395 s).
