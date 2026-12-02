# Inter-Arrival Times Report — fischertechnik_lab_A / educational-tested-chimpanzee

**Sample:** 18 case release times = first `scheduled` event per case (release = queue entry at the first resource, not service start). All 18 cases included, including the 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) and the 4 late-entering cases (first arrival 15:41–15:46, treated as ordinary cases per binding decision). No gaps removed as outliers.

**Window:** t0 = 2021-07-06 15:08:27.914751 UTC; release span = 2282.234 s (last release at 15:46:30.149).

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| n IATs | 17 |
| Mean | 134.249 |
| Std | 242.763 |
| CV | 1.808 |
| Median | 2.000 |
| Min | 0.510 |
| Max | 799.957 |

The high CV (1.81) and the 2.0 s median vs 134 s mean already signal a mixed process. **The mixed mean IAT (134.249 s) is NOT used as a model input** — it understates the true idle gaps and overstates arrival frequency.

## 2. Two-regime decomposition

Threshold 22.73 s (log-scale separation 0.932; gap-to-burst ratio 237.5) cleanly separates the regimes:

### Inter-burst gaps (n = 6)
| Statistic | Value (s) |
|---|---|
| Mean | 377.458 |
| Std | 280.866 |
| CV | 0.744 |
| Median | 299.390 |
| Min / Max | 93.406 / 799.957 |

Values: 633.497, 799.957, 317.875, 139.110, 93.406, 280.906.

### Burst sizes (n = 7 bursts)
Sizes: **8, 1, 1, 2, 2, 3, 1** → mean 2.571.
Distribution: P(1)=0.4286, P(2)=0.2857, P(3)=0.1429, P(8)=0.1429.

### Within-burst IATs (n = 11)
| Statistic | Value (s) |
|---|---|
| Mean | 1.589 |
| Std | 1.440 |
| CV | 0.906 |
| Median | 0.906 |
| Min / Max | 0.510 / 5.531 |

Values: 0.906, 1.656, 1.485, 0.641, 0.813, 0.510, 0.896, 2.359, 0.687, 5.531, 2.000.

## 3. Release timeline (s from t0)

| Case | Release (s) | Burst |
|---|---|---|
| WF_101_30 | 0.000 | 1 |
| WF_102_31 | 0.906 | 1 |
| WF_103_29 | 2.562 | 1 |
| WF_105_21 | 4.046 | 1 |
| WF_1106_21 | 4.687 | 1 |
| WF_1107_16 | 5.500 | 1 |
| WF_108_17 | 6.010 | 1 |
| WF_109_15 | 6.906 | 1 |
| WF_104_20 | 640.403 | 2 |
| WF_1106_22 | 1440.359 | 3 |
| WF_103_30 | 1758.234 | 4 |
| WF_105_22 | 1760.593 | 4 |
| WF_101_31 | 1899.703 | 5 |
| WF_102_32 | 1900.390 | 5 |
| WF_1107_17 | 1993.797 | 6 |
| WF_104_21 | 1999.328 | 6 |
| WF_108_18 | 2001.328 | 6 |
| WF_109_16 | 2282.234 | 7 |

Burst 1 (size 8) is the initial load of the system at t0; bursts 2–7 are the observed inter-burst process.

## 4. Chosen model: `two_regime_bursts`

**Why:** `regimes.regime == "two_regime"` with a 237× gap-to-burst ratio; control_policies.release_rule = "open (bursty releases)" (no WIP cap, not completion-triggered). A single renewal process on the mixed IAT would be wrong (CV 1.81, bimodal). Model: after an inter-burst gap, release a burst of B cases spaced by short within-burst IATs.

**Spec parameters (written to `arrivals`, source = extract_inter_arrival_times, full 18-case sample):**
- `burst_size`: categorical, values [1, 2, 3, 8], probs [0.4286, 0.2857, 0.1429, 0.1429], mean 2.571, n = 7.
- `intra_burst_iat`: triang(c=0.209064, loc=0.509594, scale=5.021598), mean 1.5894, n = 11. (Mode position and min from the tool's fit; scale set to the 11-sample range so the mean matches the sample mean 1.5894.)
- `inter_burst_gap`: triang(c=0.291535, loc=93.406176, scale=706.550449), mean 377.4584, n = 6 (verbatim from tool).

**Small-sample caveat:** n = 6 (gaps) and n = 7 (burst sizes) are small; the size-8 burst is a single observation and the triangular gap fit is low-confidence. The distribution-fitting agent should treat these as wide-CI estimates.

**Note on the draft tool:** `draft_arrivals_spec` excluded the 3 right-censored cases (15 cases → 5 gaps / 6 bursts / 9 intra-burst IATs), contradicting the binding decision and plan §3/§6 (18 release times, 6/7/11). The spec was therefore written with the full-sample values, justified and logged.
