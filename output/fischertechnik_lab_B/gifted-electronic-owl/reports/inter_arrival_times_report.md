# Inter-Arrival Times Report — fischertechnik_lab_B (gifted-electronic-owl)

**Release definition:** release time of a case = `time:timestamp` of the `scheduled` row of its first activity (`/hbw/unload` on hbw_2). Single release stream — all 38 cases enter via hbw_2. No censored releases (initial WIP = 0; all 38 releases fully observed within the window 2021-06-30 15:24:34 → 17:03:37 UTC, ~99 min).

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| Cases (arrivals) | 38 |
| IATs | 37 |
| Span | 5189.38 |
| Mean | 140.25 |
| Std | 280.42 |
| CV | 1.999 |
| Min | 0.56 |
| Median | 3.19 |
| Max | 1336.65 |

The overall mean IAT (140.25 s) is a **mixture** of two very different regimes and must not be used as a single exponential/renewal rate: the CV ≈ 2.0 and the median (3.19 s) vs. max (1336.65 s) show a strongly bimodal structure.

## 2. Regime decomposition (two_regime)

The tool's burst/gap decomposition finds two well-separated regimes (threshold 17.85 s; log-separation 0.882; gap-to-burst ratio 161.5):

### 2.1 Burst segmentation
- **14 bursts** observed over the 99-min window.
- Burst sizes: [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1] → mean 2.71, range 1–9.

### 2.2 Burst-size distribution
| Size | 1 | 2 | 4 | 5 | 6 | 9 |
|---|---|---|---|---|---|---|
| Count | 8 | 1 | 2 | 1 | 1 | 1 |
| Prob | 0.5714 | 0.0714 | 0.1429 | 0.0714 | 0.0714 | 0.0714 |

Mean burst size = 2.714 (n = 14 bursts).

### 2.3 Intra-burst IAT (within a burst)
| Statistic | Value (s) |
|---|---|
| n | 24 |
| Mean | 2.44 |
| Std | 2.38 |
| CV | 0.975 |
| Median | 1.44 |
| Min / Max | 0.56 / 9.87 |

### 2.4 Inter-burst gap (between bursts)
| Statistic | Value (s) |
|---|---|
| n | 13 |
| Mean | 394.67 |
| Std | 357.47 |
| CV | 0.906 |
| Median | 294.14 |
| Min / Max | 32.27 / 1336.65 |

The long inter-burst gaps are part of the arrival process (open, bursty release — no WIP cap, no completion-triggered release per `control_policies.release_rule`) and were **not** removed as outliers.

## 3. Chosen model: `two_regime_bursts`

**Why:** `regimes.regime == "two_regime"` with a 161.5× gap-to-burst separation; a single renewal process on the mixed mean (140.25 s) would misrepresent both the fast within-burst releases (mean 2.44 s) and the long idle gaps (mean 394.67 s). The release rule is open (no WIP cap), so `wip_controlled` does not apply.

**Spec parameters (copied verbatim from `extract_inter_arrival_times` → `recommended`):**
- `burst_size`: categorical, values [1, 2, 4, 5, 6, 9], probs [0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714], mean 2.714 (n = 14)
- `intra_burst_iat`: empirical_quantiles, mean 2.4435 (n = 24)
- `inter_burst_gap`: empirical_quantiles, mean 394.6721 (n = 13)

Empirical quantiles are used for the IAT/gap processes because the samples are small (n = 24 and n = 13) and right-skewed; parametric fits are deferred to the distribution-fitting agent.

## 4. Assumptions
1. Burst/gap parameters describe this single ~99-min observation window; the batch-release mechanism (e.g., operator batching) is not resolvable from the log, so bursts are modelled as observed.
2. The first burst is not conditioned on a preceding gap; the simulation should start with an initial burst drawn from the same distributions (no `initial_burst` override specified).
3. No censored releases: all 38 cases' first-activity `scheduled` timestamps fall inside the window.
