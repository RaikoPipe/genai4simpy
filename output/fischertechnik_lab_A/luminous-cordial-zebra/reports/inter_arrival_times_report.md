# Inter-Arrival Times Report — fischertechnik_lab_A (luminous-cordial-zebra)

**Task E2 — Arrival process extraction**
Data: `work_files/eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases).
Window: 2021-07-06 15:08:27.91 → 16:01:31.12 UTC, T ≈ 3183.2 s.
Arrival time per case = timestamp of the first `scheduled` row (18 cases; the 4 incomplete cases WF_104_21, WF_108_18, WF_109_16, WF_1107_17 are retained for arrival statistics per the E2 binding rule).

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| Cases | 18 |
| IATs (n) | 17 |
| Span (first → last arrival) | 2282.23 |
| Mean | 134.249 |
| Std | 242.763 |
| CV | 1.808 |
| Min | 0.510 |
| Median | 2.000 |
| Max | 799.957 |

The high CV (1.81) and the two-regime decomposition below show the overall mean IAT is a mixture of two very different processes. **The mixed mean (≈ 134 s) must not be used as a model parameter.**

## 2. Regime decomposition (threshold 22.73 s; log-separation 0.932; gap/burst ratio 237.5)

`extract_inter_arrival_times` classifies the process as **two_regime**. Independently re-verified with pandas on the cleaned log (first `scheduled` row per case).

### Phase 1 — initial burst (first 8 cases, 15:08:27.91 → 15:08:34.82)

Within-burst IATs (n = 11, spanning the initial 8-case burst and the later small bursts):

| Statistic | Value (s) |
|---|---|
| n | 11 |
| Mean | 1.589 |
| Std | 1.440 |
| CV | 0.906 |
| Median | 0.906 |
| Min | 0.510 |
| Max | 5.531 |

Raw samples (s): 0.510, 0.641, 0.687, 0.813, 0.896, 0.906, 1.485, 1.656, 2.000, 2.359, 5.531.

### Phase 2 — steady state: burst/gap process

**Gap IATs between bursts** (n = 6) — the primary steady-state arrival parameter:

| Statistic | Value (s) |
|---|---|
| n | 6 |
| Mean | 377.458 |
| Std | 280.866 |
| CV | 0.744 |
| Median | 299.390 |
| Min | 93.406 |
| Max | 799.957 |

Raw samples (s): 93.406, 139.110, 280.906, 317.875, 633.497, 799.957.

**Burst sizes** (n = 7 bursts):

| Statistic | Value |
|---|---|
| n bursts | 7 |
| Mean | 2.571 |
| Observed sizes | 8, 1, 1, 2, 2, 3, 1 |
| Categorical probs | P(1)=0.4286, P(2)=0.2857, P(3)=0.1429, P(8)=0.1429 |

Burst timeline: B1 = 8 cases (initial, 15:08:28–15:08:35) → gap 633.5 s → B2 = 1 (15:19:08) → gap 800.0 s → B3 = 1 (15:32:28) → gap 317.9 s → B4 = 2 (15:37:46–48) → gap 139.1 s → B5 = 2 (15:40:08–15:40:08) → gap 93.4 s → B6 = 3 (15:41:42–49) → gap 280.9 s → B7 = 1 (15:46:30).

## 3. Chosen model and rationale

**Model: `two_regime_bursts`** (spec `arrivals`), because:

1. `regimes.regime == "two_regime"` with a well-separated gap/burst ratio of 237.5 (log-separation 0.932) — a single renewal/exponential model on the mixed IAT would be wrong (CV 1.81, bimodal structure).
2. `control_policies.release_rule` is "open (bursty releases)" — no WIP cap, so `wip_controlled` is not applicable.
3. The E2 plan mandates a two-phase model: initial near-simultaneous burst (Phase 1) + steady-state burst/gap process (Phase 2), with the gap IAT as the primary steady-state parameter.

Spec parameters (copied verbatim from `extract_inter_arrival_times` `recommended`, all 18 cases):

- `burst_size`: categorical over {1, 2, 3, 8}, probs {0.4286, 0.2857, 0.1429, 0.1429}, mean 2.571, n = 7.
- `intra_burst_iat`: empirical_quantiles (21 quantiles), mean 1.589 s, n = 11.
- `inter_burst_gap`: triang (loc 93.406, c 0.291535, scale 706.550), mean 377.458 s, n = 6.

No observed case ids or timestamps are used as model inputs (no trace replay); the initial 8-case burst is represented by the burst-size distribution, not by replaying the observed first burst.

## 4. Small-sample flag

**7 bursts / 6 gaps / 11 intra-burst IATs — fitting confidence is LOW.** Both point estimates and raw samples are reported above (Sections 2). The gap distribution (triang) is a 3-parameter fit on n = 6 and should be treated as indicative; the burst-size categorical includes the single observed size-8 burst (the initial burst), which dominates the mean (2.571). Recommend longer observation before finalizing arrival parameters.

## 5. Notes / deviations

- The `draft_arrivals_spec` tool initially wrote a 5-burst / 4-gap decomposition (gap mean 472.6 s, intra-burst n = 9) because it excluded the 4 incomplete cases. This contradicted the E2 binding rule (all 18 cases retained for arrival statistics) and the extraction tool's own evidence; the spec `arrivals` section was corrected via `write_spec_section` with the 18-case numbers (justified, tool_evidence).
- The 4 incomplete cases are retained here for arrival statistics only; they remain excluded from routing inference (per spec `assumptions`).
