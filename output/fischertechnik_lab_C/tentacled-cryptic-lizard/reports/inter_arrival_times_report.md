# Inter-Arrival Times Report — fischertechnik_lab_C

Run dir: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_C/tentacled-cryptic-lizard/`
Window: 2021-07-01 18:48:23 → 20:19:24 UTC (5461.5 s ≈ 91 min) · 37 cases · 379 activity instances

## 1. Arrival definition

- **Case arrival** = first `/hbw/unload` `scheduled` timestamp per case (the release into the system; not the service start, which is delayed by queueing at hbw).
- 37 arrivals, one per case; no left-censored cases (initial WIP = 0), so no exclusions were needed.
- Single global order stream into hbw; the 9 process models are interleaved draws from this stream.

## 2. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| n (IATs) | 36 |
| Mean | 129.346 |
| Std | 264.359 |
| CV | 2.044 |
| Min | 0.510 |
| Median | 1.641 |
| Max | 989.276 |
| Span (first→last arrival) | 4656.439 |

The overall mean mixes two very different regimes (CV ≈ 2.0) and must not be used as a single exponential rate: it would overstate the arrival rate by ~21× during gaps.

## 3. Regime decomposition (two-regime, confirmed)

Tool: `extract_inter_arrival_times` (case col `case`, timestamp col `time:timestamp`).
Regime detection: threshold 23.261 s, log-separation 0.888, **gap/burst ratio 212.2** → `regime = two_regime`.

### (a) Burst size — n = 12 bursts

Observed sizes (chronological): 9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3

| Statistic | Value |
|---|---|
| Mean | 3.083 |
| Min / Max | 1 / 9 |

**Recommended: categorical** (n=12 too small for a parametric count distribution):
values [1, 2, 3, 5, 9] with probs [0.3333, 0.25, 0.0833, 0.25, 0.0833] (mean 3.083).

### (b) Intra-burst IAT — n = 25

| Statistic | Value (s) |
|---|---|
| Mean | 1.974 |
| Std | 3.105 |
| CV | 1.573 |
| Min / Median / Max | 0.510 / 1.078 / 16.250 |

**Recommended: empirical quantiles** (21-point quantile table, mean 1.9737 s, n=25). n is too small to support a parametric shape; the 16.25 s outlier is a real observation (kept, not trimmed).

### (c) Inter-burst gap IAT — n = 11

| Statistic | Value (s) |
|---|---|
| Mean | 418.827 |
| Std | 334.421 |
| CV | 0.798 |
| Min / Median / Max | 33.297 / 416.818 / 989.276 |

**Recommended: empirical quantiles** (21-point quantile table, mean 418.8268 s, n=11). n=11 is too small for a reliable parametric fit; the gaps are part of the arrival process and were **not** removed as outliers.

## 4. Chosen model and why

**`two_regime_bursts`** (spec section `arrivals`):

- `burst_size`: categorical [1, 2, 3, 5, 9] / [0.3333, 0.25, 0.0833, 0.25, 0.0833] (mean 3.083, n=12)
- `intra_burst_iat`: empirical quantiles (mean 1.9737 s, n=25)
- `inter_burst_gap`: empirical quantiles (mean 418.8268 s, n=11)

Rationale:
1. The release rule is **open with bursty releases** (no WIP cap, not completion-triggered) — confirmed by the control-policy evidence and the 212× gap/burst separation, so `wip_controlled` and plain `renewal` are both wrong.
2. A single renewal process cannot reproduce both the ~2 s within-burst spacing and the ~7-min gaps; the two-regime decomposition does, with all 36 IATs accounted for (25 intra-burst + 11 gaps).
3. Parametric fits were rejected for all three components on sample-size grounds (n = 12, 25, 11); empirical quantiles / categorical preserve the observed variability without overfitting.

## 5. Variant split (interleaved draws)

Each arrival draws a process model with the proportions below (all 37 released cases; matches the spec `variants` probabilities):

| Variant | Count | Probability |
|---|---|---|
| WF_1106 | 6 | 0.1622 |
| WF_102 | 5 | 0.1351 |
| WF_103 | 5 | 0.1351 |
| WF_101 | 4 | 0.1081 |
| WF_105 | 4 | 0.1081 |
| WF_1107 | 4 | 0.1081 |
| WF_104 | 3 | 0.0811 |
| WF_108 | 3 | 0.0811 |
| WF_109 | 3 | 0.0811 |

## 6. Assumptions / notes

- No observed case ids or timestamps are used as model inputs (no trace replay); only distributional parameters.
- The 16.25 s intra-burst IAT and the 33.3 s gap are real observations, kept per the statistics policy (no outlier trimming without a documented data defect).
- The first burst (size 9 at window start) is the initial backlog release; the model starts with an initial burst drawn from the same burst-size distribution.
- Gap statistics rest on n=11; revisit with a longer observation window if gap behavior changes.
