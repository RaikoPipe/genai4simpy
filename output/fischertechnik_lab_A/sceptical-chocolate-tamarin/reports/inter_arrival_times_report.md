# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Overview

This report documents the extraction of the arrival (release) process from the event log. Cases arrive in **bursts** separated by long idle gaps. The arrival process is modelled as a **two-regime burst process**: a gap distribution governs the time between bursts, a burst-size distribution governs how many cases arrive together, and an intra-burst IAT distribution governs spacing within each burst.

**Excluded case:** `WF_104_20` (starts mid-process at `/vgr/pick_up_and_transport`; no observable release at `/hbw/unload`).

## 2. Case Release Times

Release time = `time:timestamp` of the `scheduled` row for the first activity (`/hbw/unload`) of each case.

| Cases with observable release | 17 |
|---|---|
| Inter-arrival observations | 16 |
| Observation window | 2282.2 s (~38 min) |

## 3. Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|---|---|
| Mean IAT | 142.64 s |
| Std dev | 359.38 s |
| CV | 2.52 |
| Median | 1.83 s |
| Min | 0.51 s |
| Max | 1433.45 s |

The very high CV (2.52) and the large gap between median (1.83 s) and mean (142.64 s) confirm a **bimodal** arrival process: short intra-burst intervals mixed with long inter-burst gaps.

## 4. Regime Decomposition

The `extract_inter_arrival_times` tool automatically detected **two regimes** using a data-driven threshold of **22.73 s** (log-separation = 0.916, gap-to-burst ratio = 285.0).

### 4.1 Intra-Burst IAT (within bursts)

| Statistic | Value |
|---|---|
| Observations (n) | 11 |
| Mean | 1.59 s |
| Std dev | 1.44 s |
| CV | 0.91 |
| Median | 0.91 s |
| Min | 0.51 s |
| Max | 5.53 s |

### 4.2 Inter-Burst Gap (between bursts)

| Statistic | Value |
|---|---|
| Observations (n) | 5 |
| Mean | 452.95 s (~7.5 min) |
| Std dev | 556.10 s |
| CV | 1.23 |
| Median | 280.91 s (~4.7 min) |
| Min | 93.41 s (~1.6 min) |
| Max | 1433.45 s (~23.9 min) |

### 4.3 Burst Size

| Statistic | Value |
|---|---|
| Number of bursts | 6 |
| Mean burst size | 2.83 |
| Values | [8, 1, 2, 2, 3, 1] |
| Min | 1 |
| Max | 8 |

## 5. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The regime detection found a clear two-regime structure (CV = 2.52, gap-to-burst ratio = 285).
- The control policy `release_rule` is "open (bursty releases)" — not WIP-capped.
- A single renewal process would be inappropriate: the bimodal IAT distribution would require a mixture model, and the burst structure is the natural generative mechanism.

### 5.1 Distribution Assignments

| Component | Family | Parameters | Source |
|---|---|---|---|
| **Burst size** | `categorical` | values=[1,2,3,8], probs=[0.333, 0.333, 0.167, 0.167] | extract_inter_arrival_times (n=6) |
| **Intra-burst IAT** | `empirical_quantiles` | 21 quantiles from 0.51 to 5.53 s (mean=1.59 s) | extract_inter_arrival_times (n=11) |
| **Inter-burst gap** | `triang` | loc=93.41, scale=1340.05, c=0.1399 (mean=452.95 s) | extract_inter_arrival_times (n=5) |

### 5.2 Simulation Logic

1. Draw a gap ~ `inter_burst_gap` → wait that many seconds.
2. Draw a burst size k ~ `burst_size`.
3. Release k cases, spacing consecutive releases within the burst by ~ `intra_burst_iat`.
4. Repeat from step 1.

## 6. Caveats

- **Small samples:** Only 5 gap observations and 11 intra-burst IAT observations. The triangular fit for gaps is driven by min/mean/max; the empirical quantiles for intra-burst IAT preserve the observed shape.
- **Short observation window:** ~38 minutes captures only 6 bursts. The true gap distribution may have heavier tails.
- **Burst size variance:** One burst of 8 cases dominates the mean (2.83). The categorical distribution preserves the exact observed values.
