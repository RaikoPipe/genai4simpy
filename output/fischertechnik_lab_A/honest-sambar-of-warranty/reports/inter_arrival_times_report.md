# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Overview

| Attribute | Value |
|-----------|-------|
| Source | `eventlog_cleaned.parquet` |
| Cases used | 14 (4 right-censored cases excluded) |
| Excluded cases | WF_104_21, WF_108_18, WF_109_16, WF_1107_17 |
| Arrival timestamp | `scheduled` transition (earliest per case) |
| Observation span | 1900.4 s (~31.7 min) |
| Arrival model | **two_regime_bursts** |

## 2. Overall IAT Statistics (no gaps removed)

| Statistic | Value |
|-----------|-------|
| N IATs | 13 |
| Mean | 146.18 s |
| Std | 271.39 s |
| CV | 1.86 |
| Median | 1.48 s |
| Min | 0.51 s |
| Max | 799.96 s |

The high CV (1.86) and large gap between median (1.48 s) and mean (146.18 s) indicate a **bimodal arrival process**: near-simultaneous releases within bursts separated by long idle gaps.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure using an automated threshold (18.12 s) with strong separation (gap-to-burst ratio = 427.4).

### 3.1 Intra-Burst IATs (within bursts)

| Statistic | Value |
|-----------|-------|
| N | 9 |
| Mean | 1.11 s |
| Std | 0.61 s |
| CV | 0.55 |
| Median | 0.90 s |
| Min | 0.51 s |
| Max | 2.36 s |

Cases within a burst are released nearly simultaneously (sub-3 second spacing).

### 3.2 Inter-Burst Gaps (between bursts)

| Statistic | Value |
|-----------|-------|
| N | 4 |
| Mean | 472.61 s |
| Std | 299.00 s |
| CV | 0.63 |
| Median | 475.69 s |
| Min | 139.11 s |
| Max | 799.96 s |

Gaps between bursts range from ~2.3 min to ~13.3 min.

### 3.3 Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| N bursts | 5 |
| Mean size | 2.8 |
| Observed sizes | [8, 1, 1, 2, 2] |

The first burst contains 8 cases (the initial batch at window start). Subsequent bursts are small (1-2 cases each).

## 4. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- CV = 1.86 >> 1, indicating non-Poisson arrivals
- Automated regime detection confirms two distinct IAT regimes (intra-burst vs. inter-burst)
- Gap-to-burst ratio of 427.4 shows clear separation between the two time scales
- `control_policies.release_rule` = "open (bursty releases)" confirms bursty arrivals
- Not WIP-controlled (no release cap observed)

### 4.1 Model Parameters (written to spec)

| Component | Distribution | Parameters | N |
|-----------|-------------|------------|---|
| **Burst size** | Categorical | values=[1,2,8], probs=[0.4, 0.4, 0.2] | 5 |
| **Intra-burst IAT** | Triangular | a=0.51, c=0.92, b=2.36 (mean=1.11 s) | 9 |
| **Inter-burst gap** | Triangular | a=139.11, c=475.69, b=800.0 (mean=472.61 s) | 4 |

Triangular distributions are used for both IAT components due to the small sample sizes (n=9 and n=4), which preclude reliable parametric fitting. The triangular distribution captures the observed range and central tendency without strong distributional assumptions.

## 5. Notes

- The first burst of 8 cases is included in the burst size distribution (not treated as an extra stream).
- 4 right-censored cases excluded to avoid bias from incomplete arrival data at the window edge.
- For WF_104, the first observed activity (`/vgr/pick_up_and_transport`) was used as arrival proxy (no `/hbw/unload` step).
- Small sample sizes (n=4 gaps, n=5 bursts) limit the precision of the estimated distributions. Flag for review during distribution fitting.
