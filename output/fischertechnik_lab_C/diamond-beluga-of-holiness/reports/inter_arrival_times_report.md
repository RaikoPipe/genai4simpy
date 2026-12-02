# Inter-Arrival Times Report — fischertechnik_lab_C

**Data basis:** `reports/eventlog_cleaned.parquet` — 37 cases; release = first `/hbw/unload` per case (n=37). Window 2021-07-01 18:48:23 → 20:19:24 UTC (span ≈ 4656.4 s ≈ 91 min). No censored cases (initial WIP = 0), so no exclusions.

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| Cases / IATs | 37 / 36 |
| Mean | 129.35 |
| Std | 264.36 |
| CV | 2.044 |
| Min | 0.51 |
| Median | 1.64 |
| Max | 989.28 |

The overall mean (129.3 s) is **not** a usable arrival-rate parameter: it mixes two very different regimes (CV 2.04, bimodal structure). It is reported for completeness only.

## 2. Regime decomposition

The IAT stream separates cleanly into two regimes (tool-detected, threshold 23.26 s, log-separation 0.888, gap-to-burst ratio 212.2):

- **Bursts:** 12 bursts of 1–9 releases, separated by short within-burst IATs.
- **Gaps:** 11 long inter-burst gaps.

### 2.1 Burst sizes (n = 12)

Observed burst sizes in order: `[9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3]`

| Size | Count | Probability |
|---|---|---|
| 1 | 4 | 0.3333 |
| 2 | 3 | 0.2500 |
| 3 | 1 | 0.0833 |
| 5 | 3 | 0.2500 |
| 9 | 1 | 0.0833 |

Mean burst size = 3.083 (total 37 releases / 12 bursts).

### 2.2 Within-burst IATs (n = 25)

| Statistic | Value (s) |
|---|---|
| Mean | 1.974 |
| Std | 3.105 |
| CV | 1.573 |
| Median | 1.078 |
| Min | 0.51 |
| Max | 16.25 |

Mostly sub-2 s (consecutive unloads of a batch), with one outlier at 16.25 s.

### 2.3 Inter-burst gap IATs (n = 11)

| Statistic | Value (s) |
|---|---|
| Mean | 418.83 |
| Std | 334.42 |
| CV | 0.798 |
| Median | 416.82 |
| Min | 33.30 |
| Max | 989.28 |

**Low-confidence flag:** only 11 gap observations over a 91-min window. Gap statistics (and especially the tail, min 33.3 s vs max 989.3 s) are wide; the distribution-fitting agent should treat the gap process as low-confidence and validate against a longer log if available.

## 3. Chosen model and rationale

**Model: `two_regime_bursts`** (spec section `arrivals` written via `draft_arrivals_spec`).

- Release control is open (no WIP cap, no completion-triggered release — `control_policies.release_rule = "open (bursty releases)"`), so `wip_controlled` is not applicable.
- The two-regime decomposition is well separated (ratio 212.2), so a single renewal IAT would be misleading (mean 129.3 s, CV 2.04).
- Parameters (copied verbatim from `extract_inter_arrival_times`, `recommended`):
  - `burst_size`: categorical, values [1, 2, 3, 5, 9], probs [0.3333, 0.25, 0.0833, 0.25, 0.0833], mean 3.083, n=12.
  - `intra_burst_iat`: empirical quantiles, mean 1.974 s, n=25.
  - `inter_burst_gap`: empirical quantiles, mean 418.83 s, n=11 (low-confidence).
- No observed case ids or timestamps are used as model inputs; the empirical-quantile families carry the sample distributions for the distribution-fitting agent to finalise (e.g. Poisson/negative-binomial for burst size, exponential/gamma for gaps).

## 4. Assumptions

1. Release time = first `/hbw/unload` start per case, per the extraction plan (not service start at a downstream resource).
2. Segmentation threshold (23.26 s) is the tool-detected split between the two regimes; it sits far between the within-burst max (16.25 s) and the gap min (33.30 s), so the split is robust to small threshold changes.
3. The 16.25 s within-burst IAT is kept in the sample (no documented data defect); it is flagged as an outlier for the fitter.
4. Gap process is low-confidence (n=11); flagged for validation.
