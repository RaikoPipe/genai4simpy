# Extraction Plan Report — fischertechnik_lab_C

**Phase 3 — Extraction Planning (final, persisted)**
Status: **CONFIRMED by user** (plan as proposed; decisions 1–3 below are authoritative).

## 1. Inputs & Scope

| Item | Value |
|---|---|
| Cleaned log | `work_files/eventlog_cleaned.parquet` — 1,137 rows × 13 cols |
| Activity instances | 379 (each: scheduled → start → complete) |
| Cases | 37 (1–23 instances each) |
| Variants | 9 (WF_101–WF_105, WF_108, WF_109, WF_1106, WF_1107) |
| Activities / Resources | 21 / 15 (all capacity 1) |
| Window | 2021-07-01 18:48:23.227456 → 20:19:24.734000 UTC, T ≈ 5461.5 s |

**Service-time definition:** `ts(complete) − ts(start)` (pure service time). `complete_service_time` (request→completion) is **not** used for service times — it includes waiting.

**Censoring:** none. Initial WIP = 0 (no left-censored cases); no case is cut by the window end; `excluded_from_estimation` is empty → **all 379 instances enter estimation; nothing is excluded.**

**Failed instances (5):** 3× `/vgr/pick_up_and_transport` @ vgr_1 (HTTP 418), 2× `/hbw/unload` @ hbw_2 (HTTP 401). Each is the last activity of its case; no retries exist in the data. Per confirmed decision, failures are modelled as **case termination** (early exit at the failed step). Their start→complete durations are valid observations and are **included in the duration samples, flagged as failures** in all reports.

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | Start/end timestamps exist for all 379 instances; service times are the core simulation input. |
| inter-arrival-times-agent | **Yes** | 37 case releases in 12 bursts; open, bursty release confirmed (no WIP cap); need gap process, within-burst IATs, and burst-size distribution. |
| quantities-quality-agent | **No** | No quantity or quality columns exist in the cleaned log. `parameters` quantity/slot fields are routing parameters, not batch quantities; there is no defect/quality outcome column. Nothing to extract. |
| distribution-fitting-agent | **Yes** | Fits candidate distributions to all extracted samples (service times, waiting times, IATs, burst sizes) and estimates per-variant early-exit probabilities with the agreed smoothing rule. |

## 3. Extraction Tasks

### 3.1 Service times — durations-processing-times-agent
- **Sample:** `ts(complete) − ts(start)` per instance (n = 379), including the 5 failed instances (flagged).
- **Grouping:** **one distribution per activity × resource pair** (user decision 2). Most activities map to a single resource, so this equals per-activity grouping there. Multi-resource activities are split by resource: `/vgr/pick_up_and_transport` (vgr_1, vgr_2), `/ov/burn` (ov_1, ov_2), `/wt/pick_up_and_transport` (wt_1, wt_2), `/mm/*` (mm_1, mm_2), `/sm/*` (sm_1, sm_2), `/hbw/*` (hbw_1, hbw_2).
- **Position covariate for `/vgr/pick_up_and_transport` (user decision 2):** parse start/end positions from `parameters`; test the relationship between position (e.g., travel distance) and duration (correlation and group comparison); **report the finding, but keep a single distribution per activity/resource** — no parameterised duration — unless the relationship is overwhelming. Small samples favour simplicity.
- **Output per group:** n, mean, median, min, max, CV; groups with n < 5 flagged for conservative handling (§3.5).

### 3.2 Case arrivals — inter-arrival-times-agent
- **Sample:** release time per case = `ts(scheduled)` of the case's first activity (`/hbw/unload`), n = 37. Window starts with the first release and WIP = 0, so t = 0 is the first release (no pre-window arrivals).
- **Extract three components** (open release, no WIP cap; burst/gap structure preserved per confirmed topology decision):
  1. **Inter-burst gap IATs** — n = 11, mean 418.8 s.
  2. **Within-burst IATs** — n = 25, mean 1.97 s.
  3. **Burst sizes** — n = 12 bursts: 9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3 (mean 3.08).
- **Output:** descriptive statistics per component; samples handed to the distribution-fitting agent.

### 3.3 Waiting times — extracted alongside service times, fitted by distribution-fitting-agent
- **Sample:** `ts(start) − ts(scheduled)` per instance (n = 379; mean 53.3 s, max 1042.0 s).
- ~52% of waiting is **extraneous** (resource idle while the case waits — hand-off/transport/release delay), not queueing; per the topology report this is captured by waiting-time distributions fitted in this phase.
- **Grouping:** per activity × resource, consistent with §3.1.

### 3.4 Per-variant early-exit probabilities — distribution-fitting-agent (user decision 3)
- **Report point estimates WITH sample sizes** for each variant: P(exit) = exits/cases and the exit-point distribution (after which step/activity).
- Variant sample sizes (n cases): WF_101 = 4, WF_102 = 5, WF_103 = 5, WF_104 = 3, WF_105 = 4, WF_108 = 3, WF_109 = 3, WF_1106 = 6, WF_1107 = 4 (total 37; 24 early exits).
- **Smoothing rule:** use **Laplace-smoothed estimates where n < 5** — i.e., for WF_101, WF_104, WF_105, WF_108, WF_109, WF_1107 (all n ≤ 4); raw point estimates for WF_102, WF_103, WF_1106 (n ≥ 5).
  - Overall exit probability: p̂ = (k + 1) / (n + 2).
  - Exit-point probabilities: p̂ᵢ = (kᵢ + 1) / (n + K), K = number of distinct exit points observed for that variant.
- **WF_104:** no complete case in the window; route = longest observed partial sequence (23 steps) with `early_exit_probability = 1.0` (assumption already recorded in the spec `assumptions`).

### 3.5 Distribution review — distribution-fitting-agent
- For every extracted sample (service times, waiting times, gap IATs, within-burst IATs, burst sizes): fit candidate distributions (e.g., exponential, lognormal, gamma, Weibull, uniform, constant), select by information criterion (AIC/BIC) with a goodness-of-fit check (KS / Anderson–Darling), and report parameters, n, and fit statistics.
- **Small-sample policy:** groups with n < 5 receive a simple parametric form (exponential or constant-at-mean) and are explicitly flagged for review; the position-covariate finding for `/vgr/pick_up_and_transport` is reported in the same review.

## 4. Exclusions & Skips

| Item | Decision | Why |
|---|---|---|
| Censored cases | None excluded | `excluded_from_estimation` empty; WIP at start = 0; no right-censored cases. |
| Quantities/quality extraction | **Skipped** | No quantity or quality columns in the cleaned log (quantities-quality-agent not deployed). |
| Parameterised duration by position | **Skipped** (report only) | User decision 2: test and report the start/end position relationship; keep one distribution per activity/resource unless overwhelming. |
| `complete_service_time` as service time | **Not used** | Includes waiting time; service time derived as ts(complete) − ts(start). |
| Retry modelling | **Skipped** | No retries exist in the data; failures = case termination (confirmed). |
| Failed instances in duration samples | **Included, flagged** | They have complete start/end timestamps and are valid duration observations. |

## 5. Confirmed User Decisions (authoritative)

1. **Plan confirmed as proposed** — deploy durations-processing-times-agent, inter-arrival-times-agent, distribution-fitting-agent; skip quantities-quality-agent.
2. **`/vgr/pick_up_and_transport` position covariate** — test the start/end position relationship and report it, but keep a single distribution per activity/resource (no parameterised duration) unless the relationship is overwhelming; small samples favour simplicity.
3. **Per-variant early-exit probabilities** — report point estimates with sample sizes; use conservative Laplace-smoothed estimates where n < 5.
