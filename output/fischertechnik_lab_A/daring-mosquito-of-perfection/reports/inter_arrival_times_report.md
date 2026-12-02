# Inter-Arrival Times Report — Fischertechnik Lab A (Phase 4)

**Source:** `work_files/eventlog_cleaned.parquet` (576 rows, 18 cases, window 2021-07-06 15:08:27.914751 → 16:01:31.117 UTC, 3183.2 s). Per-case release time = earliest `scheduled` timestamp of the case (first request/release, not service start). Evidence: `extract_inter_arrival_times` (case_col=`case`, timestamp_col=`time:timestamp`, unit=seconds) + `run_python` verification. No gaps removed — the long gaps between bursts are part of the arrival process.

---

## 1. Per-case release times (18 cases, chronological)

| # | Case | Release (UTC+2) | First activity | IAT to next (s) |
|---|---|---|---|---|
| 1 | WF_101_30 | 15:08:27.915 | /hbw/unload | 0.906 |
| 2 | WF_102_31 | 15:08:28.821 | /hbw/unload | 1.656 |
| 3 | WF_103_29 | 15:08:30.476 | /hbw/unload | 1.485 |
| 4 | WF_105_21 | 15:08:31.961 | /hbw/unload | 0.641 |
| 5 | WF_1106_21 | 15:08:32.602 | /hbw/unload | 0.813 |
| 6 | WF_1107_16 | 15:08:33.415 | /hbw/unload | 0.510 |
| 7 | WF_108_17 | 15:08:33.924 | /hbw/unload | 0.896 |
| 8 | WF_109_15 | 15:08:34.821 | /hbw/unload | 633.497 |
| 9 | WF_104_20 | 15:19:08.317 | /vgr/pick_up_and_transport (proxy) | 799.957 |
| 10 | WF_1106_22 | 15:32:28.274 | /hbw/get_empty_bucket (proxy) | 317.875 |
| 11 | WF_103_30 | 15:37:46.149 | /hbw/unload | 2.359 |
| 12 | WF_105_22 | 15:37:48.508 | /hbw/unload | 139.110 |
| 13 | WF_101_31 | 15:40:07.618 | /hbw/unload | 0.687 |
| 14 | WF_102_32 | 15:40:08.305 | /hbw/unload | 93.406 |
| 15 | WF_1107_17 | 15:41:41.711 | /hbw/unload | 5.531 |
| 16 | WF_104_21 | 15:41:47.242 | /hbw/unload | 2.000 |
| 17 | WF_108_18 | 15:41:49.243 | /hbw/unload | 280.906 |
| 18 | WF_109_16 | 15:46:30.148 | /hbw/unload | — |

**Proxy notes (per binding extraction plan):**
- **WF_104_20** (missing first activity `/hbw/unload`): release proxied by its earliest observed `scheduled` timestamp (15:19:08.317, second step `/vgr/pick_up_and_transport` on vgr_2). Assumed to fall inside the initial burst; the proxy introduces a late bias on this one burst-phase case only (burst phase is not distribution-fitted, so steady-state estimates are unaffected).
- **WF_1106_22**: earliest observed `scheduled` is `/hbw/get_empty_bucket` (15:32:28.274) — its head steps are absent from the log (incomplete-interior case). Same proxy rule (earliest observed `scheduled`) applied; it is the first steady-state case, so the preceding 799.957 s gap is a lower bound on the true gap.

## 2. Overall IAT statistics (17 IATs, no gaps removed)

| Statistic | Value (s) |
|---|---|
| n | 17 |
| Mean | 134.249 |
| Std | 242.763 |
| CV | 1.808 |
| Min | 0.510 |
| Median | 2.000 |
| Max | 799.957 |
| Span (first→last release) | 2282.234 |

The overall mean mixes two very different regimes (CV 1.81) — a single exponential/renewal fit on all 17 IATs would be wrong.

## 3. Regime decomposition (`extract_inter_arrival_times`)

Tool threshold 22.73 s (log-separation 0.932, gap-to-burst ratio 237.5) → **regime = two_regime**:

| Regime | n | Mean (s) | Std (s) | CV | Min | Median | Max |
|---|---|---|---|---|---|---|---|
| Intra-burst IAT | 11 | 1.589 | 1.440 | 0.906 | 0.510 | 0.906 | 5.531 |
| Inter-burst gap | 6 | 377.458 | 280.866 | 0.744 | 93.406 | 299.390 | 799.957 |
| Burst sizes | 7 bursts | 2.571 | — | — | — | — | — |

Burst sizes (chronological): **[8, 1, 1, 2, 2, 3, 1]** — the first burst is the one-time initial batch of 8; the remaining 6 steady-state bursts total 10 cases (sizes 1,1,2,2,3,1).

### Phase 1 — initial burst (first 8 cases)
- 7 IATs: 0.906, 1.656, 1.485, 0.641, 0.813, 0.510, 0.896 → **mean 0.987 s**, span 6.907 s.
- Cumulative offsets from case 1: **0.0, 0.906, 2.562, 4.047, 4.688, 5.501, 6.011, 6.907 s**.
- Modeled as **near-simultaneous with small fixed offsets — no distribution fit** (per binding plan).

### Phase 2 — steady state (remaining 10 cases, cases 9→18)
- Entry gap from the initial burst: case 8→9 = **633.497 s** (lower bound — WF_104_20 proxy).
- The 9 steady-state IATs (cases 9→18): 799.957, 317.875, 2.359, 139.110, 0.687, 93.406, 5.531, 2.000, 280.906.
- Split at 22.73 s (tool regime decomposition, all 17 IATs): **6 inter-burst gaps** (633.497, 799.957, 317.875, 139.110, 93.406, 280.906; mean **377.458 s**, std 280.866) and **11 intra-burst IATs** (7 from the initial burst + 2.359, 0.687, 5.531, 2.000 from steady state; mean 1.589 s).
- Steady-state burst sizes: 1, 1, 2, 2, 3, 1 → p(1)=0.500, p(2)=0.333, p(3)=0.167, mean 1.667.

## 4. Chosen model: `two_regime_bursts` (two-phase)

**Why:** the tool's regime test finds two well-separated regimes (gap/burst ratio 237×), and the binding extraction plan mandates the two-phase structure: (1) initial near-simultaneous burst of the first 8 cases, (2) steady-state arrivals of the remaining 10 cases. `control_policies.release_rule` is "open (bursty releases)" — no WIP cap, so `wip_controlled` is not applicable.

**Spec `arrivals` (written, values verbatim from `extract_inter_arrival_times`):**
- `initial_burst`: categorical over the 8 observed offsets [0.0, 0.906, 2.562, 4.047, 4.688, 5.501, 6.011, 6.907] s, equal probability (fixed near-simultaneous burst, no parametric fit).
- `burst_size` (steady state): categorical {1: 0.5000, 2: 0.3333, 3: 0.1667}, mean 1.6667, n=6.
- `intra_burst_iat`: empirical quantiles, mean 1.5894 s, n=11 (all intra-burst IATs incl. initial burst).
- `inter_burst_gap`: **empirical quantiles, mean 377.4584 s, n=6** — chosen over the tool's triang fit (c=0.291535, loc=93.406176, scale=706.550449) because with n=6 the triang MLE mean (397.58 s) is +5% biased vs the sample mean; the empirical quantile preserves the exact observed mean.

## 5. ⚠️ Mandatory distribution review flag (small sample)

- Steady-state gap sample is **n=6** (IAT n=9) — too small for a reliable parametric fit. Parametric fits on the 6 gaps are unstable: gamma MLE mean 181.0 s (−52%), weibull 335.9 s (−11%), triang 397.6 s (+5%); only the empirical quantile reproduces the sample mean exactly.
- **Action for the modeling stage:** review the steady-state arrival distribution before trusting any parametric form; consider keeping the empirical-quantile gap (as written in the spec) or pooling with domain knowledge. The initial burst is deterministic by construction and needs no review.
- The 799.957 s gap (case 9→10) is a **lower bound** (WF_1106_22's true release is earlier than its first observed `scheduled` step); the 633.497 s gap (case 8→9) is a **lower bound** for the same reason (WF_104_20 proxy). Both are kept as real variability — no trimming.

## 6. What was NOT done

- No trace replay: observed case ids/timestamps are used only as evidence; the spec carries distributions/offsets, not the observed arrival sequence.
- No gaps removed as outliers (long inter-burst gaps are part of the arrival process).
- No WIP cap (release rule is open).
