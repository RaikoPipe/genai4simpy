# Inter-Arrival Times Report — fischertechnik_lab_C

**Basis:** `work_files/eventlog_cleaned.parquet` (1,137 rows, 37 cases). Release time of a case = `time:timestamp` of its first `scheduled` row (37 releases). No censored cases; no exclusions. Window: 2021-07-01 18:48:23.227 → 20:19:24.734 UTC (5,461.5 s).

## 1. Overall IAT statistics (no gaps removed)

37 releases → 36 consecutive spacings, span 4,656.44 s:

| n | mean (s) | median (s) | min (s) | max (s) | std (s) | CV |
|---|---|---|---|---|---|---|
| 36 | 129.35 | 1.64 | 0.51 | 989.28 | 264.36 | 2.04 |

⚠️ The mixed mean IAT (≈129 s) **must not be used as an arrival parameter** — it conflates inter-burst gaps with intra-burst spacing.

## 2. Regime decomposition

The 36 spacings separate cleanly into two regimes (gap-to-burst ratio ≈ 212):

- **Intra-burst IAT** (n=25): mean 1.97 s, median 1.08 s, min 0.51 s, max 16.25 s, std 3.10 s, CV 1.57
- **Inter-burst gap** (n=11): mean 418.83 s, median 416.82 s, min 33.30 s, max 989.28 s, std 334.42 s, CV 0.80
- **Burst sizes** (n=12): [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] — mean 3.08, median 2, min 1, max 9, std 2.47

### Segmentation decision (logged)

The extraction plan proposed a 10 s intra/inter threshold. Verification against the data:

- At **10 s**: 13 bursts, sizes [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, **1, 2**] — the last burst (3 cases) is split because its internal spacing is **16.25 s**, which exceeds 10 s.
- At **23.261 s** (the data-driven threshold from `extract_inter_arrival_times`, i.e. the midpoint of the clean separation between the largest intra-burst spacing 16.25 s and the smallest inter-burst gap 33.30 s): **12 bursts, sizes [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3]** — exactly matching the plan's expected segmentation.

**Decision:** threshold adjusted from 10 s to 23.261 s. The 16.25 s spacing is intra-burst (it sits inside the 3-case burst; the separation between regimes is clean: 16.25 s ≪ 33.30 s). This yields 25 intra-burst IATs (not the 26 anticipated in the plan, which assumed the 10 s threshold) and 11 inter-burst gaps.

## 3. Chosen model

**`two_regime_bursts`** (spec `arrivals`), per the tool's regime detection (`regime == "two_regime"`, CV 2.04, gap/burst ratio 212):

- `burst_size`: categorical over {1, 2, 3, 5, 9} with probs {0.3333, 0.25, 0.0833, 0.25, 0.0833}, mean 3.083 (n=12)
- `intra_burst_iat`: empirical quantiles, mean 1.974 s (n=25)
- `inter_burst_gap`: empirical quantiles, mean 418.83 s (n=11)

Empirical quantiles are used as placeholders; the distribution-fitting agent will replace them with fitted families (lognormal/gamma/Weibull/exponential for the continuous samples; geometric/negative binomial for burst size).

## 4. Process notes

- **Open process** (no closed population, no WIP cap): `control_policies.release_rule` = "open (bursty releases)"; WIP at t0 = 0.
- **First release** occurs at the window start (offset 0.0 s from t0 = 2021-07-01 18:48:23.227 UTC) — the log window begins with the first burst of 9 cases.
- No observed arrival times are replayed; the spec contains only distribution parameters.

## 5. Raw samples for the distribution-fitting agent

Written to `work_files/arrival_samples.json`: the 37 release times, 25 intra-burst IAT values, 11 inter-burst gap values, 12 burst sizes, segmentation threshold, and per-sample summary statistics.
