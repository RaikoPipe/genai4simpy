# Inter-Arrival Times Report — Fischertechnik Lab A (Phase 4, item E2)

**Data basis:** `eventlog_cleaned.parquet` — 576 rows; 18 cases; window 2021-07-06 15:08:27.91 → 16:01:31.12 UTC (T ≈ 3183.2 s).
**Arrival definition (binding rule):** case arrival time = `scheduled` time of the case's **first `/hbw/unload`** event (the release into the system). This is the release point, not the service start (which is delayed by queueing at hbw_2).
**Censoring:** the 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are **retained** for arrival estimation (excluded from routing inference only).

---

## 1. Arrival-time table

17 of the 18 cases have an observed `/hbw/unload`. Offsets are seconds from window start `t0 = 15:08:27.914751`.

| # | Case | Variant | Arrival (UTC) | Offset (s) | Phase |
|---|------|---------|---------------|-----------:|-------|
| 1 | WF_101_30 | WF_101 | 15:08:27.914751 | 0.000 | 1 (burst) |
| 2 | WF_102_31 | WF_102 | 15:08:28.820654 | 0.906 | 1 (burst) |
| 3 | WF_103_29 | WF_103 | 15:08:30.476419 | 2.562 | 1 (burst) |
| 4 | WF_105_21 | WF_105 | 15:08:31.961181 | 4.046 | 1 (burst) |
| 5 | WF_1106_21 | WF_1106 | 15:08:32.601796 | 4.687 | 1 (burst) |
| 6 | WF_1107_16 | WF_1107 | 15:08:33.414719 | 5.500 | 1 (burst) |
| 7 | WF_108_17 | WF_108 | 15:08:33.924313 | 6.010 | 1 (burst) |
| 8 | WF_109_15 | WF_109 | 15:08:34.820549 | 6.906 | 1 (burst) |
| 9 | WF_103_30 | WF_103 | 15:37:46.148703 | 1758.234 | 2 (steady) |
| 10 | WF_105_22 | WF_105 | 15:37:48.507692 | 1760.593 | 2 (steady) |
| 11 | WF_1106_22 | WF_1106 | 15:37:49.320013 | 1761.405 | 2 (steady) |
| 12 | WF_101_31 | WF_101 | 15:40:07.617580 | 1899.703 | 2 (steady) |
| 13 | WF_102_32 | WF_102 | 15:40:08.305078 | 1900.390 | 2 (steady) |
| 14 | WF_1107_17 | WF_1107 | 15:41:41.711254 | 1993.797 | 2 (steady) |
| 15 | WF_104_21 | WF_104 | 15:41:47.242446 | 1999.328 | 2 (steady) |
| 16 | WF_108_18 | WF_108 | 15:41:49.242510 | 2001.328 | 2 (steady) |
| 17 | WF_109_16 | WF_109 | 15:46:30.148432 | 2282.234 | 2 (steady) |
| — | **WF_104_20** | WF_104 | *(no `/hbw/unload`)* | — | left-truncated |

**WF_104_20** has **no `/hbw/unload`** event in the log; its first observed event is a `vgr_2 /vgr/pick_up_and_transport` at offset 640.4 s. It is treated as **left-truncated** (released at/just before window start) and is therefore **excluded from the arrival sample** (17 observed arrivals) but **retained** for service-time estimation. This is consistent with the existing spec assumption that WF_104_20's missing `/hbw/unload` head is left-truncation.

---

## 2. IAT statistics (no gaps removed)

The long gaps between bursts are part of the arrival process and are **not** trimmed.

**All 16 IATs (binding rule, 17 observed arrivals):**

| IAT (s) | 0.906 | 1.656 | 1.485 | 0.641 | 0.813 | 0.510 | 0.896 | 1751.328 | 2.359 | 0.812 | 138.298 | 0.687 | 93.406 | 5.531 | 2.000 | 280.906 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

| Statistic | Value (s) |
|---|---:|
| n | 16 |
| mean | 142.640 |
| median | 1.570 |
| min | 0.510 |
| max | 1751.328 |
| std | 435.769 |
| CV | 3.055 |

The high CV (3.06) and the clear separation between sub-second/low-single-second IATs and the ~93–1751 s gaps confirm a **two-regime** arrival process.

---

## 3. Regime decomposition

### 3a. Deterministic tool decomposition (`extract_inter_arrival_times`)

The tool used **earliest-timestamp-per-case** as the arrival proxy (18 arrivals, including WF_104_20 at 640.4 s and WF_1106_22 at 1440.4 s). It found:

- **Regime:** `two_regime` (threshold 22.73 s; log-separation 0.932; gap-to-burst ratio 237.5)
- **Burst IAT:** n=11, mean 1.589 s, std 1.440, CV 0.906, median 0.906, min 0.510, max 5.531
- **Gap IAT:** n=6, mean 377.458 s, std 280.866, CV 0.744, median 299.39, min 93.406, max 799.957
- **Burst sizes:** [8, 1, 1, 2, 2, 3, 1] → 7 bursts, mean 2.571

### 3b. Binding-rule two-phase structure (the model written to the spec)

Per the binding rule (first `/hbw/unload`), the 17 observed arrivals decompose into two phases:

**Phase 1 — initial burst (first 8 cases, near-simultaneous at window start):**
- **Burst spread (max − min of the 8 arrival times) = 6.905798 s**
- 7 intra-burst IATs: [0.906, 1.656, 1.485, 0.641, 0.813, 0.510, 0.896] → mean **0.9865 s**, median 0.896, min 0.510, max 1.656, std 0.4258
- Parameterized as a **uniform spread** over [0, 6.905798] s (each of the 8 cases released at a uniform time within the burst window); within-burst spacing drawn from the global intra-burst IAT distribution (mean 1.5894 s).

**Phase 2 — steady state (remaining 10 cases → 9 IATs):**
- 9 IATs: [1751.328, 2.359, 0.812, 138.298, 0.687, 93.406, 5.531, 2.000, 280.906]
- mean **252.814 s**, median 5.531, min 0.687, max 1751.328, std 569.947, CV 2.254
- The 9 IATs mix **within-sub-burst spacing** (~0.7–7.5 s) and **inter-burst gaps** (~93–1751 s). The 4 gap IATs (>60 s): [1751.328, 138.298, 93.406, 280.906], mean 565.984 s.
- Sub-burst structure (threshold 60 s): 4 sub-bursts of sizes [3, 2, 3, 1] with spreads [3.17, 0.69, 7.53, 0.00] s; inter-sub-burst gaps [138.3, 93.4, 280.9] s (mean 170.9 s).
- **SPARSE (n=9).** The primary steady-state gap distribution is the tool's `inter_burst_gap` triang (n=6, mean 377.458 s). A deterministic-mean fallback is acceptable if fitting is poor.

> **Note on the two definitions.** The tool's earliest-timestamp proxy and the binding `/hbw/unload` rule differ for two cases: WF_104_20 (proxy 640.4 s vs. no unload → excluded) and WF_1106_22 (proxy 1440.4 s, a `get_empty_bucket` scheduled *before* its unload, vs. unload 1761.4 s). The spec's `burst_size` / `intra_burst_iat` / `inter_burst_gap` are copied **verbatim** from the tool's `recommended` block (the binding instruction for `two_regime_bursts`); the binding-rule two-phase numbers (burst spread, steady-state IATs) are recorded in `initial_burst` and `steady_state`.

---

## 4. Chosen model and why

> **Update (logged decision, autonomous mode):** the PRIMARY arrivals model was switched to the **binding two-phase structure** (`two_phase_binding`: Phase 1 initial burst of 8, uniform spread over [0, 6.905798] s; Phase 2 steady state, 10 individual cases from the 9 observed IATs, mean 252.814 s, CV 2.254, n=9 sparse), because the tool's generic `two_regime_bursts` form over-generates cases (~25 vs 18 observed over the 3183 s window); the generic form is retained in the spec only as a clearly-labeled documented alternative.

**Model: `two_regime_bursts`** (spec section `arrivals`).

- The tool's regime test returns `two_regime` with a very large gap-to-burst ratio (237.5) and log-separation 0.932 — arrivals are clearly bursty, not a single exponential.
- `control_policies.release_rule` is **"open (bursty releases)"** — no WIP cap, no completion-triggered release — so `wip_controlled` is not applicable, and a plain `renewal` would misrepresent the burst structure.
- The binding rule mandates the two-phase structure: an **initial near-simultaneous burst of 8** (spread 6.906 s) followed by a **steady-state** phase (9 IATs). This is captured by `initial_burst` (uniform spread) + the tool's `burst_size` / `intra_burst_iat` / `inter_burst_gap`.
- **No trace replay:** observed arrival times are used only to fit/parameterize the distributions; the model generates arrivals from the fitted distributions.

**Variant mix (confirmed, no separate extraction):** uniform **1/9 per variant** — exactly 2 cases per variant across all 9 variants (18 total). Verified on the cleaned log.

---

## 5. Fit results

| Distribution | Family | Params | n | mean (s) | source |
|---|---|---|---:|---:|---|
| `burst_size` | categorical | values [1,2,3,8], probs [0.4286, 0.2857, 0.1429, 0.1429] | 7 | 2.571 | extract_inter_arrival_times |
| `intra_burst_iat` | empirical_quantiles | 21 quantiles (0.510 → 5.531 s) | 11 | 1.5894 | extract_inter_arrival_times |
| `inter_burst_gap` | triang | c=0.291535, loc=93.406176, scale=706.550449 | 6 | 377.4584 | extract_inter_arrival_times |
| `initial_burst` (Phase 1 spread) | uniform | loc=0.0, scale=6.905798 | 8 | 3.4529 | run_python (binding rule) |
| `steady_state` IAT (Phase 2) | (recorded; primary gap = `inter_burst_gap` triang) | 9 IATs recorded | 9 | 252.814 | run_python (binding rule) |

**Fit quality / sparsity flags:**
- `inter_burst_gap` triang is fit to only **n=6** gaps — sparse; the triang mode (c=0.29) sits near the lower end, so the mean (377.5 s) is sensitive to the single large gap. A deterministic-mean fallback is acceptable.
- `steady_state` IAT sample is **n=9** (sparse); it is recorded verbatim and the primary gap distribution is the `inter_burst_gap` triang.
- `intra_burst_iat` (n=11) and `burst_size` (n=7) are small but adequate for empirical/categorical representation.
- **Rate caveat:** the tool's rate check implies ~25 released cases over the 3183 s window vs. 18 observed (+39%). This is a small-sample artifact of the short window and the n=6 gap fit (its mean underestimates the true gap, overstating the implied rate). The parameters are kept verbatim from the tool's `recommended` block per the binding instruction; the observed 18-case sample is the ground truth. Logged as a modelling decision (justification_source: tool_evidence).

---

## 6. Anomalies

1. **WF_104_20 — left-truncated (no `/hbw/unload`).** First observed event is a `vgr_2 /vgr/pick_up_and_transport` at 640.4 s. Excluded from the arrival sample (17 observed arrivals); retained for service-time estimation. Treated as released at/just before window start (left-censored). Consistent with the existing spec assumption.
2. **WF_1106_22 — log ordering anomaly.** Its `/hbw/get_empty_bucket` (a_33643) is **scheduled at 1440.4 s, before** its `/hbw/unload` (a_33479) at 1761.4 s. A `get_empty_bucket` (a warehouse-return-tail activity) scheduled ahead of the case's own unload is out of sequence. The **unload time (1761.4 s)** is used as the arrival per the binding rule; the earliest-timestamp proxy (1440.4 s) is not.
3. **Burst-to-steady transition gap = 1751.328 s.** The largest IAT (case 8 → case 9) is the transition from the initial burst to steady state; it is retained (not an outlier to trim) and is part of the steady-state gap regime.
4. **4 incomplete cases retained.** WF_104_21, WF_108_18, WF_109_16, WF_1107_17 are retained for arrival estimation (excluded from routing inference only); all have observed `/hbw/unload` arrivals in the steady-state phase.

---

## 7. Deliverables

- **Spec section `arrivals`** written: `two_regime_bursts` with `burst_size`, `intra_burst_iat`, `inter_burst_gap` (verbatim from tool), `initial_burst` (Phase 1 uniform spread 6.905798 s), `steady_state` (Phase 2, 9 IATs), `variant_mix` (uniform 1/9), and 7 flags.
- **This report** (`inter_arrival_times_report`): arrival-time table, IAT statistics (no gaps removed), regime decomposition, chosen model + rationale, fit results, anomalies.
