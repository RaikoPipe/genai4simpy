# Inter-Arrival Times Report — Fischertechnik Lab

**Window:** 2021-07-06 15:08:27.914 → 16:01:31.117 UTC (T ≈ 3183.2 s)
**Cases:** 18 releases (all 18 included; the 3 window-cut cases WF_104_21, WF_108_18, WF_109_16 are right-censored at case level only — their release times are fully observed and are part of the arrival process)
**Tool:** `extract_inter_arrival_times` (case = `case`, timestamp = `time:timestamp`, earliest timestamp per case = release)

---

## 1. Methodology

- Arrival time per case = earliest `time:timestamp` of that case (first request / release), **not** service start (which is delayed by queueing at the first resource).
- No gaps removed: the long gaps between bursts are part of the arrival process; removing them would overstate the arrival rate.
- Two-regime decomposition: IATs split at the tool's threshold (22.73 s) into intra-burst intervals and inter-burst gaps. Regime separation is strong: log-separation 0.93, gap-to-burst ratio 237.5 → `regime = two_regime`.
- Model choice per extraction plan: **batch (burst) arrivals** — open system, no WIP cap (`release_rule: "open (bursty releases)"`), not completion-triggered (0% of releases within 30 s of a completion).

## 2. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| n IATs | 17 |
| Mean | 134.249 |
| Std | 242.763 |
| CV | 1.808 |
| Median | 2.000 |
| Min | 0.510 |
| Max | 799.957 |

The mixed mean (134.2 s) **is not modelled** — it conflates the two regimes (CV 1.81 is an artifact of the mixture, not of a single arrival process).

## 3. Regime decomposition

| Regime | n | Mean (s) | Std (s) | CV | Median (s) | Min (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| Intra-burst IAT | 11 | 1.589 | 1.440 | 0.906 | 0.906 | 0.510 | 5.531 |
| Inter-burst gap | 6 | 377.458 | 280.866 | 0.744 | 299.390 | 93.406 | 799.957 |
| Burst size | 7 bursts | 2.571 | — | — | — | 1 | 8 |

## 4. Observed burst table

| Burst | Size | Start (s from first release) | Intra-burst IATs (s) | Gap after (s) |
|---|---|---|---|---|
| 1 | 8 | 0.000 | 0.906, 1.656, 1.485, 0.641, 0.813, 0.510, 0.896 | 633.497 |
| 2 | 1 | 640.403 | — | 799.957 |
| 3 | 1 | 1440.359 | — | 317.875 |
| 4 | 2 | 1758.234 | 2.359 | 139.110 |
| 5 | 2 | 1899.703 | 0.687 | 93.406 |
| 6 | 3 | 1993.797 | 5.531, 2.000 | 280.906 |
| 7 | 1 | 2282.234 | — | (window end) |

Burst sizes: (8, 1, 1, 2, 2, 3, 1) → empirical distribution {1: 0.4286, 2: 0.2857, 3: 0.1429, 8: 0.1429}, mean 2.571.

## 5. Fitted distributions (spec `arrivals`, model = `two_regime_bursts`)

| Component | Family | Parameters | Mean (s) | n |
|---|---|---|---|---|
| `burst_size` | categorical (empirical) | values [1, 2, 3, 8], probs [0.4286, 0.2857, 0.1429, 0.1429] | 2.571 | 7 |
| `intra_burst_iat` | empirical_quantiles | 21 quantiles from 0.510 s to 5.531 s (see spec) | 1.589 | 11 |
| `inter_burst_gap` | triang | loc = 93.406176, scale = 706.550449, c = 0.291535 (as emitted by tool) | 377.458 | 6 |

All parameters copied verbatim from `extract_inter_arrival_times` output; `source` and `n` recorded on each distribution in the spec.

## 6. Chosen model and why

**`two_regime_bursts`**: each burst releases `burst_size` cases spaced by `intra_burst_iat`; consecutive bursts are separated by `inter_burst_gap`.

- The two-regime decomposition is unambiguous (gap/burst ratio ≈ 237×, log-separation 0.93).
- A single renewal process on the mixed IAT (mean 134 s, CV 1.81) would misrepresent both regimes and is explicitly rejected by the extraction plan.
- No WIP cap and no completion-triggering observed → not `wip_controlled`.

## 7. Caveats

1. **Very thin sample — all fits provisional.** 7 bursts / 11 intra-burst IATs / 6 gaps in a 53-minute window. Every distribution in `arrivals` carries `provisional: true`. The distribution-fitting-agent should re-review these before any long-horizon calibration.
2. **Burst structure may be a window artifact.** Whether the 7-burst pattern is real batch-release behaviour or an artifact of the 53-min window is unresolved by the data. **Autonomous decision (per task context):** model it as real batch-release behaviour beyond the window, using the fitted distribution of the 6 observed between-burst gaps for longer horizons — flagged provisional.
3. **Inter-burst gap fit is the weakest link.** n = 6, CV 0.74, range 93–800 s; the triang fit is sensitive to the single 800 s observation (the largest gap, which is also the last-observed gap and may be truncated by the window end).
4. **Burst size 8 is a single observation** (the opening burst, which may also be a window-start artifact: the window begins mid-burst, so the true first burst could have been larger). The empirical categorical keeps it at probability 1/7.
5. **Intra-burst IATs** are short (0.5–5.5 s) and consistent with a batch-release mechanism (e.g., a scheduler releasing a queue of cases); empirical quantiles are used instead of a parametric fit given n = 11.
6. No observed case ids or timestamps are used as model inputs — only the fitted distributions (no trace replay).
