# Inter-Arrival Times Report — Fischertechnik Lab A

**Phase:** 4b — Inter-Arrival Times Extraction  
**Dataset:** 576 event rows, 192 activity instances, 18 cases  
**Observation window:** 2021-07-06T15:08:27.914751+00:00 → 2021-07-06T15:46:30.148432+00:00 (2282.2 s ≈ 38 min)  
**Tool:** `extract_inter_arrival_times` (case_col=`case`, timestamp_col=`time:timestamp`)

---

## 1 Case Release Timestamps

A "release" is defined as the first observed event for each case (earliest `time:timestamp`). All 18 cases are included; no left-censored cases exist.

| # | Case | Release Timestamp (UTC) | First Activity | Variant |
|---|------|------------------------|----------------|---------|
| 1 | WF_101_30 | 2021-07-06T15:08:27.914751 | /hbw/unload | WF_101 |
| 2 | WF_102_31 | 2021-07-06T15:08:28.820654 | /hbw/unload | WF_102 |
| 3 | WF_103_29 | 2021-07-06T15:08:30.476419 | /hbw/unload | WF_103 |
| 4 | WF_105_21 | 2021-07-06T15:08:31.961181 | /hbw/unload | WF_105 |
| 5 | WF_1106_21 | 2021-07-06T15:08:32.601796 | /hbw/unload | WF_1106 |
| 6 | WF_1107_16 | 2021-07-06T15:08:33.414719 | /hbw/unload | WF_1107 |
| 7 | WF_108_17 | 2021-07-06T15:08:33.924313 | /hbw/unload | WF_108 |
| 8 | WF_109_15 | 2021-07-06T15:08:34.820549 | /hbw/unload | WF_109 |
| 9 | WF_104_20 | 2021-07-06T15:19:08.317362 | /vgr/pick_up_and_transport | WF_104 |
| 10 | WF_1106_22 | 2021-07-06T15:32:28.273987 | /hbw/get_empty_bucket | WF_1106 |
| 11 | WF_103_30 | 2021-07-06T15:37:46.148703 | /hbw/unload | WF_103 |
| 12 | WF_105_22 | 2021-07-06T15:37:48.507692 | /hbw/unload | WF_105 |
| 13 | WF_101_31 | 2021-07-06T15:40:07.617580 | /hbw/unload | WF_101 |
| 14 | WF_102_32 | 2021-07-06T15:40:08.305078 | /hbw/unload | WF_102 |
| 15 | WF_1107_17 | 2021-07-06T15:41:41.711254 | /hbw/unload | WF_1107 |
| 16 | WF_104_21 | 2021-07-06T15:41:47.242446 | /hbw/unload | WF_104 |
| 17 | WF_108_18 | 2021-07-06T15:41:49.242510 | /hbw/unload | WF_108 |
| 18 | WF_109_16 | 2021-07-06T15:46:30.148432 | /hbw/unload | WF_109 |

---

## 2 Inter-Arrival Times (No Gaps Removed)

17 inter-arrival intervals between consecutive releases:

| # | From Case | To Case | IAT (s) | Regime |
|---|-----------|---------|---------|--------|
| 1 | WF_101_30 | WF_102_31 | 0.906 | intra-burst |
| 2 | WF_102_31 | WF_103_29 | 1.656 | intra-burst |
| 3 | WF_103_29 | WF_105_21 | 1.485 | intra-burst |
| 4 | WF_105_21 | WF_1106_21 | 0.641 | intra-burst |
| 5 | WF_1106_21 | WF_1107_16 | 0.813 | intra-burst |
| 6 | WF_1107_16 | WF_108_17 | 0.510 | intra-burst |
| 7 | WF_108_17 | WF_109_15 | 0.896 | intra-burst |
| 8 | WF_109_15 | WF_104_20 | 633.497 | inter-burst gap |
| 9 | WF_104_20 | WF_1106_22 | 799.957 | inter-burst gap |
| 10 | WF_1106_22 | WF_103_30 | 317.875 | inter-burst gap |
| 11 | WF_103_30 | WF_105_22 | 2.359 | intra-burst |
| 12 | WF_105_22 | WF_101_31 | 139.110 | inter-burst gap |
| 13 | WF_101_31 | WF_102_32 | 0.687 | intra-burst |
| 14 | WF_102_32 | WF_1107_17 | 93.406 | inter-burst gap |
| 15 | WF_1107_17 | WF_104_21 | 5.531 | intra-burst |
| 16 | WF_104_21 | WF_108_18 | 2.000 | intra-burst |
| 17 | WF_108_18 | WF_109_16 | 280.906 | inter-burst gap |

### Overall IAT Statistics (all 17 intervals)

| Statistic | Value |
|-----------|-------|
| N | 17 |
| Mean | 134.249 s |
| Std Dev | 242.763 s |
| Coefficient of Variation (CV) | 1.808 |
| Min | 0.510 s |
| Median | 2.000 s |
| Max | 799.957 s |

The high CV (1.808) and bimodal distribution (median ≈ 2 s, max ≈ 800 s) indicate a two-regime arrival process.

---

## 3 Burst Identification Methodology

The `extract_inter_arrival_times` tool uses a data-driven threshold to separate intra-burst IATs from inter-burst gaps:

- **Threshold:** 22.73 s (computed from the IAT distribution)
- **Log separation:** 0.932 (clear bimodal separation)
- **Gap-to-burst ratio:** 237.5× (gaps are ~237× larger than intra-burst IATs)

IATs below the threshold are classified as **intra-burst** (within the same batch of arrivals). IATs above the threshold are classified as **inter-burst gaps** (between separate batches).

### Identified Bursts

| Burst # | Cases | Size | First Release | Last Release | Duration (s) |
|---------|-------|------|---------------|--------------|--------------|
| 1 | WF_101_30, WF_102_31, WF_103_29, WF_105_21, WF_1106_21, WF_1107_16, WF_108_17, WF_109_15 | 8 | 15:08:27.9 | 15:08:34.8 | 6.9 |
| 2 | WF_104_20 | 1 | 15:19:08.3 | 15:19:08.3 | 0 |
| 3 | WF_1106_22 | 1 | 15:32:28.3 | 15:32:28.3 | 0 |
| 4 | WF_103_30, WF_105_22 | 2 | 15:37:46.1 | 15:37:48.5 | 2.4 |
| 5 | WF_101_31, WF_102_32 | 2 | 15:40:07.6 | 15:40:08.3 | 0.7 |
| 6 | WF_1107_17, WF_104_21, WF_108_18 | 3 | 15:41:41.7 | 15:41:49.2 | 7.5 |
| 7 | WF_109_16 | 1 | 15:46:30.1 | 15:46:30.1 | 0 |

---

## 4 Regime Decomposition

### 4.1 Intra-Burst Inter-Arrival Times (Within-Burst Spacing)

11 intra-burst intervals (spacing between consecutive cases within the same burst):

| Statistic | Value |
|-----------|-------|
| N | 11 |
| Mean | 1.589 s |
| Std Dev | 1.440 s |
| CV | 0.906 |
| Min | 0.510 s |
| Median | 0.906 s |
| Max | 5.531 s |

**Distribution:** Empirical quantiles (N=11, too few for parametric fit). Values range from 0.5–5.5 s, reflecting rapid sequential loading of workpieces.

### 4.2 Inter-Burst Gaps (Between-Burst Intervals)

6 inter-burst gaps (time between the last case of one burst and the first case of the next):

| Statistic | Value |
|-----------|-------|
| N | 6 |
| Mean | 377.458 s (~6.3 min) |
| Std Dev | 280.866 s |
| CV | 0.744 |
| Min | 93.406 s (~1.6 min) |
| Median | 299.390 s (~5.0 min) |
| Max | 799.957 s (~13.3 min) |

**Distribution:** Triangular (loc=93.4 s, scale=706.6 s, c=0.292). Mode ≈ 194 s.

### 4.3 Burst Size Distribution

7 bursts observed:

| Statistic | Value |
|-----------|-------|
| N bursts | 7 |
| Mean burst size | 2.571 cases |
| Min | 1 |
| Max | 8 |
| Values | [8, 1, 1, 2, 2, 3, 1] |

**Distribution:** Categorical over {1, 2, 3, 8} with probabilities {0.4286, 0.2857, 0.1429, 0.1429}.

---

## 5 Chosen Arrival Model

**Model:** `two_regime_bursts` (compound burst process)

**Rationale:**
- The `extract_inter_arrival_times` tool identified a clear **two_regime** pattern (regime = "two_regime")
- Log separation of 0.932 confirms bimodal IAT distribution
- Gap-to-burst ratio of 237.5× shows extreme separation between intra-burst and inter-burst timescales
- CV of 1.808 for overall IATs is too high for a simple renewal process
- `control_policies.release_rule` = "open (bursty releases)" — no WIP cap or completion-triggered release

**Simulation generation logic:**
1. Sample an inter-burst gap from the triangular distribution (mean 377.5 s)
2. Sample a burst size from the categorical distribution (mean 2.57)
3. Within each burst, space cases using intra-burst IATs (empirical quantiles, mean 1.59 s)

**Spec section written:** `arrivals` in `simulation_spec.json` with model = `two_regime_bursts`.

---

## 6 Notes and Caveats

1. **Small sample size:** Only 18 cases and 7 bursts. Distribution parameters should be treated as preliminary estimates.
2. **Right-censored cases:** WF_104_21, WF_108_18, and WF_109_16 are included in arrival analysis (their release times are fully observed) but excluded from routing estimation.
3. **First burst:** Burst 1 (8 cases) may reflect initial system loading rather than steady-state behavior. The large burst size (8) is an outlier in the burst size distribution.
4. **No WIP cap:** The `control_policies` confirm open releases with no WIP limit. Arrival timing is independent of system state.
5. **Variant WF_104:** Case WF_104_20 enters via `/vgr/pick_up_and_transport` rather than `/hbw/unload`, but this is a routing difference, not an arrival mechanism difference.
