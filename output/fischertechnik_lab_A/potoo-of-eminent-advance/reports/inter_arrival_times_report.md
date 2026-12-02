# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Overview

This report documents the extraction of inter-arrival time parameters for the arrival (release) process. Cases arrive in **bursts** of near-simultaneous releases separated by longer idle gaps. The model uses a **two-regime burst** structure.

**Data source:** `eventlog_cleaned.parquet` (18 cases, 576 events, ~53 min window: 2021-07-06 15:08–16:01 UTC).

## 2. Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Cases | 18 |
| Time span | 2282.2 s (~38 min) |
| IAT count | 17 |
| Mean IAT | 134.2 s |
| Std dev | 242.8 s |
| CV | 1.81 |
| Median | 2.0 s |
| Min | 0.51 s |
| Max | 800.0 s |

The very high CV (1.81) and large gap between median (2.0 s) and mean (134.2 s) confirm a **bimodal** arrival process: short within-burst intervals mixed with long inter-burst gaps.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure using a threshold of 22.73 s (log-separation = 0.932, gap-to-burst ratio = 237.5).

### 3.1 Within-Burst IATs (Burst IAT)

| Statistic | Value |
|-----------|-------|
| Count | 11 |
| Mean | 1.59 s |
| Std dev | 1.44 s |
| CV | 0.91 |
| Median | 0.91 s |
| Range | 0.51 – 5.53 s |

Cases within a burst arrive nearly simultaneously, typically within 1–2 seconds of each other.

### 3.2 Between-Burst Gaps (Gap IAT)

| Statistic | Value |
|-----------|-------|
| Count | 6 |
| Mean | 377.5 s (~6.3 min) |
| Std dev | 280.9 s |
| CV | 0.74 |
| Median | 299.4 s (~5.0 min) |
| Range | 93.4 – 800.0 s |

Gaps between bursts range from ~1.5 min to ~13.3 min, with moderate variability (CV = 0.74).

### 3.3 Burst Sizes

| Statistic | Value |
|-----------|-------|
| Number of bursts | 7 |
| Mean burst size | 2.57 |
| Observed sizes | [8, 1, 1, 2, 2, 3, 1] |

**Note:** The first burst (8 cases) occurs at the start of the observation window. This is part of the observed burst size distribution, not a separate arrival stream.

## 4. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The regime decomposition clearly separates into two distinct regimes (log-separation = 0.932).
- The gap-to-burst ratio of 237.5× confirms that inter-burst gaps are orders of magnitude larger than within-burst intervals.
- The release rule in `control_policies` is "open (bursty releases)" — no WIP cap controls arrivals.
- A simple renewal process would be inappropriate given the bimodal IAT distribution (CV = 1.81).

### 4.1 Model Parameters (from `draft_arrivals_spec`)

**Burst Size** (categorical, n=5 bursts):

| Size | Probability |
|------|-------------|
| 1 | 0.40 |
| 2 | 0.40 |
| 8 | 0.20 |

Mean burst size: **2.8**

**Within-Burst IAT** (triangular distribution, n=9):
- Location (min): 0.51 s
- Scale (range): 1.85 s
- Mode parameter (c): 0.209
- Mean: **1.11 s**

**Between-Burst Gap** (triangular distribution, n=4):
- Location (min): 139.1 s
- Scale (range): 660.8 s
- Mode parameter (c): 0.509
- Mean: **472.6 s (~7.9 min)**

### 4.2 Sample Size Caveats

- **Gap IAT:** Only 4 gap observations used for fitting (after excluding the initial burst which has no preceding gap). Triangular distribution is used due to low sample size.
- **Burst size:** 5 bursts used for the categorical distribution. The initial burst of 8 is included.
- **Within-burst IAT:** 9 observations, sufficient for a triangular fit.

## 5. Arrival Process Summary

```
Arrival process:
  ┌─────────────────────────────────────────────┐
  │  Burst 1 (size k₁) ──gap──► Burst 2 (size k₂) ──gap──► ...  │
  │  ┌─┬─┬─┐              ┌─┬─┐                  │
  │  │ │ │ │  (burst_iat) │ │ │  (burst_iat)     │
  │  └─┴─┴─┘              └─┴─┘                  │
  └─────────────────────────────────────────────┘

  burst_size ~ Categorical({1: 0.40, 2: 0.40, 8: 0.20})
  intra_burst_iat ~ Triang(loc=0.51, scale=1.85, c=0.209)
  inter_burst_gap ~ Triang(loc=139.1, scale=660.8, c=0.509)
```

## 6. Spec Section Written

The `arrivals` section of the simulation spec has been written with the parameters above. See `read_spec(sections=["arrivals"])` for the authoritative JSON.
