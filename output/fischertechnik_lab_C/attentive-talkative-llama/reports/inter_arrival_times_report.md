# Inter-Arrival Times Report — Arrival/Release Process into hbw

**Data basis:** `eventlog_cleaned.parquet`, window t0 = 2021-07-01T18:48:23Z, horizon 5461.5 s.
**Arrival definition:** release time per case = earliest `time:timestamp` of the case = the `scheduled` row of the first activity `/hbw/unload` (37 releases; no censored cases — `initial_state.excluded_from_estimation` is empty).
**Tool:** `extract_inter_arrival_times` (case_col=`case`, timestamp_col=`time:timestamp`).

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| Arrivals (cases) | 37 |
| IATs (n) | 36 |
| Span | 4656.44 |
| Mean | 129.35 |
| Std | 264.36 |
| CV | 2.04 |
| Min | 0.51 |
| Median | 1.64 |
| Max | 989.28 |

The overall mean IAT (129.3 s) is a **mixture** of two very different regimes and must not be used as a single interarrival distribution (it would overstate the arrival rate ~3×).

## 2. Regime decomposition (two_regime)

The tool's burst/gap decomposition finds a clean two-regime structure (regime = `two_regime`, log-separation 0.888, gap-to-burst ratio 212.2, threshold 23.26 s):

- **12 bursts**, burst sizes: [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] → mean size **3.083** (values 1–9).
- **Burst IAT** (within bursts, n = 25): mean **1.974 s**, std 3.105, CV 1.573, median 1.078, min 0.51, max 16.25.
- **Gap IAT** (between bursts, n = 11): mean **418.83 s**, std 334.42, CV 0.798, median 416.82, min 33.30, max 989.28.

The long inter-burst gaps are part of the arrival process (open release rule, no WIP cap) and are retained — never trimmed as outliers.

## 3. Chosen model: `two_regime_bursts`

Per the confirmed decision (extraction plan E2 / control_policies.release_rule), the observed burst/gap structure is modelled as-is, not as a Poisson/renewal stream:

- **`inter_burst_gap`** (primary process, n = 11): empirical quantiles, mean 418.83 s — the gap process is what is fitted, not the mixed 129 s mean.
- **`intra_burst_iat`** (n = 25): empirical quantiles, mean 1.974 s — spacing between cases inside a burst.
- **`burst_size`** (n = 12): categorical over {1, 2, 3, 5, 9} with probs {0.3333, 0.25, 0.0833, 0.25, 0.0833}, mean 3.083.

Empirical quantiles are used for the continuous samples because n is small (11 and 25) and the gap sample is right-skewed (CV 0.80, max ≈ 2.4× median); parametric fits would be low-confidence. All parameters were written to spec section `arrivals` verbatim from the tool output (source = `extract_inter_arrival_times`).

## 4. Variant split (single global stream)

One global arrival stream into hbw; the 9 variants are interleaved draws from it (no per-variant arrival processes). Proportions computed from the 37 scheduled `/hbw/unload` releases:

| Variant | Count | Share |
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

These match the spec's variant probabilities exactly, so the simulation can split the global stream by the existing variant probabilities. Recorded in spec `arrivals.variant_split`.

## 5. Caveats

- Small samples: 11 gaps and 25 intra-burst IATs → quantile-based sampling is the robust choice; treat the gap mean (418.8 s) as ±~100 s at 95% confidence.
- The first burst (size 9) occurs at window start; the spec's `initial_burst` is not set, so the first simulated burst is drawn from the same size distribution.
- No observed case ids or timestamps are used as model inputs (no trace replay).
