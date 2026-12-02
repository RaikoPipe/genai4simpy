# Inter-Arrival Times Report — fischertechnik_lab_C (run: sturdy-friendly-marten)

## 1. Data Basis

- **Arrival definition:** first `/hbw/unload` (release) per case — earliest `time:timestamp` of each case. 37 cases, 36 inter-arrival times (IATs).
- **Window:** 2021-07-01 18:48:23 → 20:19:24 UTC (≈ 5,461.5 s); arrival span 4,656.4 s.
- **Censoring:** none (0 left-censored, 0 right-censored, initial WIP 0) → no cases excluded.
- **Scope:** single global arrival process into hbw. The 9 process models are interleaved draws from one stream — no per-variant split (per extraction plan §3).

## 2. Overall IAT Statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| n IATs | 36 |
| Mean | 129.35 |
| Std | 264.36 |
| CV | 2.044 |
| Min | 0.510 |
| Median | 1.641 |
| Max | 989.28 |
| Zero IATs | 0 |

The high CV (2.04) and the huge min/max spread (0.5 s vs 989 s) indicate a strongly non-homogeneous arrival process — a single exponential (or any single-family) fit would be inappropriate.

## 3. Regime Decomposition

The tool's two-regime decomposition finds a clean separation:

- **Regime:** `two_regime` (log-separation 0.888; gap-to-burst ratio **212.2×**; threshold 23.26 s)
- **12 bursts**, sizes: [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] → mean burst size **3.083**
- **Within-burst IATs** (n=25): mean **1.974 s**, median 1.078 s, max 16.25 s, CV 1.573
- **Inter-burst gaps** (n=11): mean **418.83 s**, median 416.82 s, min 33.30 s, max 989.28 s, CV 0.798

This matches the extraction plan's expectation (12 bursts, mean size ≈ 3.1, within-burst ≈ 2 s, gaps ≈ 419 s). The long gaps are part of the arrival process and were **not** removed.

## 4. Chosen Model: `two_regime_bursts`

Per the binding plan and the evidence (two_regime, no WIP cap, no completion-triggered release — `control_policies.release_rule` = "open (bursty releases)"):

| Component | Family | Parameters | n |
|---|---|---|---|
| `burst_size` | categorical | values [1, 2, 3, 5, 9], probs [0.3333, 0.25, 0.0833, 0.25, 0.0833], mean 3.083 | 12 |
| `intra_burst_iat` | empirical_quantiles | 21 quantiles, mean 1.9737 s | 25 |
| `inter_burst_gap` | empirical_quantiles | 21 quantiles, mean 418.8268 s | 11 |

All parameters copied verbatim from `extract_inter_arrival_times` (`recommended`). No observed case ids or timestamps are used as model inputs.

**Fitting rationale (small-sample conservatism):** with only 12 bursts and 11 gaps, parametric fits (e.g. lognormal/gamma for gaps, geometric for burst size) would be poorly supported; empirical quantiles preserve the observed shape (including the 989 s max gap and the 9-case mega-burst) without overfitting. The burst-size categorical is the exact empirical distribution.

## 5. Diagnostics & Caveats

- **Small samples:** n=12 bursts, n=11 gaps, n=25 within-burst IATs. The 989 s gap and the size-9 burst are single observations each; the empirical distributions carry that uncertainty. Stationarity over longer horizons is unverified (91-minute window only).
- **Within-burst IAT tail:** one 16.25 s within-burst IAT (vs median 1.08 s) — retained, no documented data defect.
- **Gap regime:** min gap 33.3 s is well below the 23.26 s threshold boundary region but classified as a gap by the tool; the 212× ratio makes misclassification impact negligible.
- **Overall mean IAT (129.35 s) mixes both regimes** and must not be used as a single exponential rate.

## 6. Variant-Mix Verification (post-arrival split)

Observed per-case process-model counts (37 cases) vs planned proportions:

| Variant | Planned | Observed | n |
|---|---|---|---|
| WF_101 | 0.108 | 0.1081 | 4 |
| WF_102 | 0.135 | 0.1351 | 5 |
| WF_103 | 0.135 | 0.1351 | 5 |
| WF_104 | 0.081 | 0.0811 | 3 |
| WF_105 | 0.108 | 0.1081 | 4 |
| WF_108 | 0.081 | 0.0811 | 3 |
| WF_109 | 0.081 | 0.0811 | 3 |
| WF_1106 | 0.162 | 0.1622 | 6 |
| WF_1107 | 0.108 | 0.1081 | 4 |

**Verified:** observed proportions match the planned values exactly (to 3 decimals). The post-arrival split by process model is confirmed as a categorical draw with the planned probabilities.

## 7. Assumptions

1. Arrival time = first `/hbw/unload` request per case (release into the system), not service start (which is delayed by queueing at hbw).
2. The two regimes are separated at the tool's data-driven threshold (23.26 s); no manual re-thresholding.
3. Empirical-quantile families chosen over parametric fits due to small n (12 bursts / 11 gaps) — conservative per plan §5.
4. The 989 s max gap and size-9 burst are retained as real process behaviour (no data defect identified).
