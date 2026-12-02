# Inter-Arrival Times Report — fischertechnik_lab_C (magnificent-mantis-of-poetry)

**Phase:** 4 · **Agent:** inter-arrival-times · **Data:** `work_files/eventlog_cleaned.parquet`
**Window:** 2021-07-01 18:48:23 → 20:19:24 UTC (horizon 5,461.5 s ≈ 91 min)
**Release definition:** per case, timestamp of the case's first `scheduled` event (queue entry of `/hbw/unload`, the first activity). 37 releases, 0 censored cases, `wip_at_start = 0`.

---

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| Cases / releases | 37 |
| IATs (n) | 36 |
| Span (first→last release) | 4,656.44 |
| Mean | 129.35 |
| Std | 264.36 |
| CV | 2.044 |
| Min | 0.510 |
| Median | 1.641 |
| Max | 989.28 |
| Zero IATs | 0 |

The overall process is **not** a single renewal process: CV = 2.04 with a median (1.64 s) far below the mean (129.3 s) — the classic signature of a bursty arrival stream. The long gaps between bursts are part of the arrival process and were **not** removed.

## 2. Regime decomposition (two-regime)

`extract_inter_arrival_times` found `regime = two_regime` (threshold 23.26 s, log-separation 0.888, gap-to-burst ratio 212.2):

| Regime | n | Mean (s) | Std (s) | CV | Min | Median | Max |
|---|---|---|---|---|---|---|---|
| In-burst IAT | 25 | 1.974 | 3.105 | 1.573 | 0.510 | 1.078 | 16.25 |
| Inter-burst gap | 11 | 418.83 | 334.42 | 0.798 | 33.30 | 416.82 | 989.28 |

**Burst sizes** (n = 12 bursts, 37 releases, mean 3.083, range 1–9):

| Burst size | 1 | 2 | 3 | 5 | 9 |
|---|---|---|---|---|---|
| Count | 4 | 3 | 1 | 3 | 1 |
| Prob | 0.3333 | 0.25 | 0.0833 | 0.25 | 0.0833 |

Observed burst sequence: [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3].

## 3. Chosen model: `two_regime_bursts`

**Why:** the two regimes are cleanly separated (ratio 212×, log-separation 0.888) and the plan's release-control detection independently found the same 12-burst structure. A single exponential with the overall mean (129.3 s) would badly misrepresent both the fast in-burst releases (≈ 2 s) and the long idle gaps (≈ 419 s). No WIP cap or completion-triggered release was detected (max WIP 9, time-avg 6.07), so `wip_controlled` is not applicable.

### Fitted parameters (written to spec `arrivals`)

| Parameter | Family | Mean (s) | n | 95 % CI (mean) | Notes |
|---|---|---|---|---|---|
| `burst_size` | categorical (empirical) | 3.083 | 12 | — | counts above; n = 12 is small, so the empirical counts are kept as the conservative fit (no smoothing, no parametric fit) |
| `intra_burst_iat` | exponential (mean-anchored) | 1.974 | 25 | [0.692, 3.256] | near-deterministic in practice (median 1.08 s, 17/25 < 2 s); exponential is the conservative small-sample choice per plan |
| `inter_burst_gap` | exponential (mean-anchored) | 418.83 | 11 | [194.16, 643.49] | weakest estimate (n = 11); mean-anchored exponential per plan — no overfitting with a heavier-tailed distribution |

CI method: t-based on the sample mean (t₀.₉₇₅,₂₄ = 2.064; t₀.₉₇₅,₁₀ = 2.228).

**Sanity checks:**
- Exponential in-burst IAT (mean 1.974): P(X < 2 s) = 0.637 vs observed 17/25 = 0.68 — consistent.
- Exponential gap (mean 418.8): P(X < 33.3 s) = 0.076 — the observed minimum gap is a plausible draw, no contradiction.
- Effective release rate: 37 releases / 4,656.4 s span ≈ 1 per 125.9 s, consistent with the overall mean IAT 129.3 s (3.083 releases per burst cycle).

### Variant mix (single global stream, split by process-model proportions)

One order stream into `/hbw/unload`; the 9 process models are interleaved draws from it. Mix from the 37 case counts (already in spec `variants`):

| Variant | WF_101 | WF_102 | WF_103 | WF_104 | WF_105 | WF_108 | WF_109 | WF_1106 | WF_1107 |
|---|---|---|---|---|---|---|---|---|---|
| Prob | 0.1081 | 0.1351 | 0.1351 | 0.0811 | 0.1081 | 0.0811 | 0.0811 | 0.1622 | 0.1081 |

## 4. DECISIONS (assumptions made autonomously)

1. **Release time = first `scheduled` timestamp per case** (queue entry of `/hbw/unload`), per the extraction plan; not the `start` timestamp (which is delayed by queueing at hbw).
2. **Model = `two_regime_bursts`** (not renewal, not wip_controlled): two-regime evidence from the tool (ratio 212×) plus the plan's independent burst detection; no WIP cap detected.
3. **In-burst IAT fitted as mean-anchored exponential (mean 1.974 s)** rather than deterministic: the sample is not perfectly constant (std 3.1 s, one 16.25 s outlier within the regime), and the plan allows "near-deterministic or exponential"; exponential is the conservative small-sample choice.
4. **Inter-burst gap fitted as mean-anchored exponential (mean 418.83 s)** with a wide t-based CI [194.2, 643.5 s]; n = 11 is too small for a heavier-tailed fit (plan: do not overfit).
5. **Burst size kept as empirical categorical** (counts of 12 bursts) — no parametric fit at n = 12; the empirical distribution is the conservative choice.
6. **No gaps removed** from the IAT sample; the long inter-burst gaps are part of the arrival process.
7. **Variant mix taken from all 37 cases** (including the 19 missing-data cases, each of which has a definite `process_model_id`), matching the spec `variants` probabilities.
8. **No `initial_burst` parameter** in the spec: the first burst (size 9) is treated as a normal draw from the burst-size distribution; with n = 12 there is no evidence the opening burst is special.

## 5. Caveats

- The inter-burst gap distribution is the weakest estimate in this report (n = 11, CI spans a factor of ~3.3). Treat the 419 s mean as an order-of-magnitude anchor, not a precise parameter.
- The 16.25 s in-burst IAT is the largest in-regime value; it is kept (no data defect) and is absorbed by the exponential fit.
- Only one observation window (~91 min) was available; burst structure may vary across shifts.
