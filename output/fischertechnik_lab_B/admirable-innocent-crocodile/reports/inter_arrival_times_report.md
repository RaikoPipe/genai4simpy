# Inter-Arrival Times Report — Fischertechnik Lab B (Phase 4)

**Data basis:** `eventlog_cleaned.parquet` · 38 cases · window 2021-06-30 15:24:34 → 17:03:37 UTC (T ≈ 5943.7 s).
**Arrival definition:** earliest `time:timestamp` per case = the `scheduled` row of the first activity `/hbw/unload` (system entry, not service start). **All 38 cases used**, including the 3 failure-only cases (`WF_102_16`, `WF_102_17`, `WF_104_9`) — arrivals are real system inputs. No gaps removed.

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| Cases | 38 |
| IATs | 37 |
| Span | 5189.38 |
| Mean | 140.25 |
| Std | 280.42 |
| CV | 1.999 |
| Median | 3.19 |
| Min | 0.56 |
| Max | 1336.65 |

The overall mean IAT (140.25 s) is a **mixture** of two very different regimes and must not be used as a single arrival rate.

## 2. Two-regime decomposition

Threshold 17.85 s separates the regimes cleanly (log-separation 0.88; gap-to-burst ratio ≈ 162×).

| Regime | n | Mean (s) | Std (s) | CV | Median (s) | Min (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| Intra-burst IAT | 24 | 2.444 | 2.381 | 0.975 | 1.443 | 0.563 | 9.873 |
| Inter-burst gap IAT | 13 | 394.672 | 357.469 | 0.906 | 294.136 | 32.267 | 1336.649 |

**Burst structure — 14 bursts:** sizes `[4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]`, mean 2.714.
Burst-size distribution (categorical): 1 → 0.5714, 2 → 0.0714, 4 → 0.1429, 5 → 0.0714, 6 → 0.0714, 9 → 0.0714.

## 3. Case arrival timestamps (38)

| Case | Arrival (UTC) |
|---|---|
| WF_101_13 | 15:24:34.013 |
| WF_102_14 | 15:24:35.384 |
| WF_103_14 | 15:24:36.496 |
| WF_104_7 | 15:24:37.811 |
| WF_101_14 | 15:38:56.468 |
| WF_102_15 | 15:38:57.355 |
| WF_103_15 | 15:38:58.323 |
| WF_104_8 | 15:38:58.885 |
| WF_105_8 | 15:38:59.589 |
| WF_1106_6 | 15:39:00.296 |
| WF_108_7 | 15:39:02.140 |
| WF_109_5 | 15:39:02.892 |
| WF_1107_6 | 15:39:09.588 |
| WF_102_16 | 16:01:26.237 |
| WF_101_15 | 16:01:27.946 |
| WF_104_9 | 16:01:30.275 |
| WF_103_16 | 16:01:31.790 |
| WF_104_10 | 16:09:30.006 |
| WF_105_9 | 16:09:35.862 |
| WF_1106_7 | 16:09:36.514 |
| WF_108_8 | 16:09:41.902 |
| WF_109_6 | 16:09:51.774 |
| WF_102_17 | 16:10:53.724 |
| WF_101_16 | 16:14:07.078 |
| WF_103_17 | 16:18:06.300 |
| WF_102_18 | 16:21:15.915 |
| WF_109_7 | 16:30:00.646 |
| WF_1107_7 | 16:30:04.867 |
| WF_1106_8 | 16:30:05.491 |
| WF_105_10 | 16:30:06.141 |
| WF_101_17 | 16:30:09.147 |
| WF_104_11 | 16:30:11.863 |
| WF_108_9 | 16:30:44.130 |
| WF_103_18 | 16:35:38.266 |
| WF_109_8 | 16:38:57.701 |
| WF_101_18 | 16:46:00.885 |
| WF_105_11 | 16:46:04.073 |
| WF_1106_9 | 16:51:03.395 |

## 4. Chosen model: `two_regime_bursts`

**Why:** `regimes.regime == "two_regime"` — CV of overall IAT is 1.999, and the two regimes are separated by a factor of ≈162 (intra-burst mean 2.44 s vs gap mean 394.67 s). A single renewal/exponential model on the mixed mean would be wrong: it would either overstate the arrival rate during gaps or understate burst intensity.

**Model (written to spec `arrivals`, values copied verbatim from `extract_inter_arrival_times` `recommended`):**
- **Burst size:** categorical over {1, 2, 4, 5, 6, 9} with probs {0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714}, mean 2.714 (n = 14 bursts).
- **Intra-burst IAT:** empirical quantiles (21 points, 5% spacing), mean 2.4435 s (n = 24).
- **Inter-burst gap:** empirical quantiles (21 points, 5% spacing), mean 394.6721 s (n = 13).

Empirical quantiles are used because n is small (13–24) and both regimes are right-skewed (CV ≈ 0.9–1.0); parametric fits are left to the distribution-fitting agent.

**Caveats:**
- `WF_101_13` is left-censored (its first timestamp equals the window start); it is kept per the extraction spec, so the first burst (size 4) may be truncated on the left.
- Gap sample is small (n = 13); the 95th percentile (1049.85 s) and max (1336.65 s) rest on few observations.
- No trace replay: the spec contains only distributional parameters, not observed arrival times.
