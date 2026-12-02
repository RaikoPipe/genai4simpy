# Inter-Arrival Times Report — fischertechnik_lab_C (run: lumpy-realistic-spider)

**Scope.** Single global order stream into hbw: 37 case start times (earliest `time:timestamp`
per case, i.e. first `/hbw/unload` request). No censored cases to exclude (0 left-censored per
extraction plan). No gaps removed — the long inter-burst gaps are part of the arrival process.
Variants are interleaved draws split by the spec's variant proportions; there is no per-variant
arrival process.

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| Cases | 37 |
| Span (first → last arrival) | 4656.44 |
| IATs (n) | 36 |
| Mean | 129.35 (95% CI ≈ 39.9 – 218.7) |
| Std | 264.36 |
| CV | 2.04 |
| Min / Median / Max | 0.51 / 1.64 / 989.28 |
| Zero IATs | 0 |

Overall arrival rate ≈ 37 / 4656.44 s ≈ 0.00795 cases/s (≈ 1 case per 126 s over the arrival
span; ≈ 1 per 148 s over the full 5461.5 s window).

## 2. Regime decomposition

The tool's two-regime test finds a clear separation (threshold 23.26 s, log-separation 0.888,
gap-to-burst ratio 212.2) → **regime = two_regime**. The overall mean IAT (129.3 s) is a mixture
of two very different processes and must not be used as a single exponential.

| Component | n | Mean (s) | Std (s) | CV | Median (s) | Min (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| Intra-burst IAT | 25 | 1.97 | 3.11 | 1.57 | 1.08 | 0.51 | 16.25 |
| Inter-burst gap | 11 | 418.83 | 334.42 | 0.80 | 416.82 | 33.30 | 989.28 |
| Burst size (cases/burst) | 12 | 3.08 | 2.47 | 0.80 | 2.5 | 1 | 9 |

Burst sizes observed (12 bursts): [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3].

## 3. Chosen model: `two_regime_bursts`

Per the extraction plan (binding) and the regime evidence, arrivals are modelled as a
burst/gap process, not a single renewal with the mixed mean IAT:

1. **Inter-burst gap** — empirical quantiles of the 11 observed gaps (mean 418.83 s).
2. **Intra-burst spacing** — empirical quantiles of the 25 observed intra-burst IATs
   (mean 1.97 s).
3. **Burst size** — categorical over {1, 2, 3, 5, 9} with probs {0.3333, 0.25, 0.0833, 0.25,
   0.0833} (mean 3.08).

Empirical quantiles are used for the two timing components because the samples are small and
right-skewed (intra-burst max 16.25 s vs median 1.08 s; gap min 33.3 s vs median 416.8 s);
parametric fits would be poorly identified. The spec `arrivals` section was written by
`draft_arrivals_spec` with these components copied verbatim from the tool output.

## 4. Uncertainty notes (small samples)

- **Inter-burst gap (n=11):** 95% CI on the mean ≈ 194 – 644 s (t-based). The gap distribution
  is wide (33 s to 989 s); the empirical quantile table is the best available representation,
  but individual quantiles carry large sampling error.
- **Intra-burst spacing (n=25):** 95% CI on the mean ≈ 0.7 – 3.3 s. One outlier (16.25 s)
  dominates the upper tail; it is retained (no documented data defect) and is captured by the
  empirical quantiles.
- **Burst size (n=12):** 95% CI on the mean ≈ 1.5 – 4.6. The categorical probabilities are
  single-count estimates (e.g. size 9 and size 3 each occur once); treat the tail of the
  distribution as uncertain.
- **Overall rate:** the 37-case sample over one ~91-minute window gives a rate estimate with
  roughly ±16% (1σ, Poisson) relative uncertainty.
- The release rule is open (no WIP cap, no completion trigger — within-5 s lift 2.501 not
  significant, within-30 s lift 0.753 < 1), so no `wip_controlled` model applies.
