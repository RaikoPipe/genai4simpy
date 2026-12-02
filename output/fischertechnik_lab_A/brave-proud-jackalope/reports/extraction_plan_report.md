# Extraction Plan — Fischertechnik Lab Event Log (Phase 3)

**Window:** 2021-07-06 15:08:27.914 → 16:01:31.117 UTC (T = 3183.2 s)
**Volume:** 576 rows = 192 activity instances × 3 lifecycle rows; 18 cases, 9 variants, 20 activities, 15 single-capacity machines (9 classes).
**Outcomes:** 184 success, 8 failure (7× HTTP 418, 1× HTTP 401).

---

## 1. Extraction Items

### 1.1 Service times (spec `activities`)
- **Definition:** service time = `operation_end_time` − `time:timestamp` on the `start` row (verified invariant; mean ≈ 32 s, max ≈ 246 s). Never read from `scheduled` rows (predicted end) or `complete` rows (lags in 31/192 instances).
- **Fit population:** SUCCESSFUL completions only (184 instances). The 8 failed instances are excluded from service-time fitting and used solely for failure probabilities.
- **Grouping:** per activity (20 activities). **No per-activity × resource split** — the topology shows no resource-specific service-time behaviour: all classes except vgr have 100% extraneous (idle) waiting and no contention; vgr is 100% FIFO with no overtakes. Parallel machines of a class are pooled (mm_1+mm_2, ov_1+ov_2, sm_1+sm_2, wt_1+wt_2, vgr_1+vgr_2). hbw needs no split because its activities are already resource-specific by name (hbw_1: get_empty_bucket/store; hbw_2: unload/store_empty_bucket).
- **Thin-sample handling:** several activities have very few instances (pm punches ≈ 1–2 each, dm ≈ 2 each, mm/transport_from_to ≈ 1–2). Rule: fit per-activity where n ≥ 5; otherwise pool at machine-class level (e.g., one "pm punch" distribution) and cross-check fitted means against `planned_operation_time` (constant per activity, 24 distinct values — used as anchor, not as observed data).
- **Censoring:** no service time is censored — all 192 instances have complete rows with observed ends. The 3 window-cut cases (WF_104_21, WF_108_18, WF_109_16) and the 12 interior-terminating cases are right-censored at *case* level only (missing later steps); their completed activity instances are fully observed and **included** in service-time fitting.

### 1.2 Failure probabilities (spec `activities`)
- Per activity, from all 192 instances (success + failure):
  - `/vgr/pick_up_and_transport`: 5 failures (all on vgr_1, all 418)
  - `/hbw/store_empty_bucket`: 2 failures (hbw_2, 418)
  - `/hbw/unload`: 1 failure (hbw_2, 401)
  - all other 17 activities: 0 observed failures
- With 0–5 failures per activity, estimates are noisy; apply a small-sample correction (e.g., Laplace smoothing) and report raw + smoothed values.
- **Retry policy (authoritative):** on failure, retry the same activity as a new instance of the same case. Note: the data shows no observed same-activity re-instances after failure (cases skip or terminate) — flagged in §4 and QUESTIONS.

### 1.3 Arrival / release process (spec `arrivals`)
- **Model: batch (burst) arrivals** — open system, no WIP cap, not completion-triggered (0% of releases within 30 s of a completion).
- Extract from the 18 case releases:
  - **Burst structure:** 7 bursts, sizes (8, 1, 1, 2, 2, 3, 1) → burst-size distribution (empirical; n = 7).
  - **Within-burst IAT:** 11 intervals, mean ≈ 1.59 s.
  - **Between-burst gap:** 6 gaps, mean ≈ 377.5 s.
- Do **not** model the mixed mean IAT (134 s) — it conflates the two regimes.
- Very thin sample (7 bursts / 6 gaps in a 53-min window) — parametric fits to be treated as provisional; flagged in §4.

### 1.4 Variant mix (spec `variants` — spec revision, no sub-agent)
- Per the authoritative decision, the variant mix is estimated from `process_model_id` across **all 18 cases** (do not pool variants). Current spec probabilities (0.133/0.067) reflect a 15-case basis (3 censored cases excluded); recompute on all 18 cases. If the 3 excluded cases are one each of WF_104/WF_108/WF_109, the mix becomes uniform 2/18 ≈ 0.111 per variant — to be confirmed by the recompute.

### 1.5 Early-exit probabilities (spec `variants` — spec revision, no sub-agent)
- Per the authoritative decision, cases ending without `/hbw/store` are **right-censored (window truncation), not scrap** → set `early_exit_probability ≈ 0` for all variants and drop the `early_exit_after` / `early_exit_after_n_steps` fields currently in the spec (0.5–1.0 values are artifacts of the thin 3/18-complete sample).

---

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | **Yes** | Extract service times for all 20 activities from the 184 successful instances (per-activity grouping, class-pooled for parallel machines, thin-sample fallback per §1.1) and per-activity failure probabilities from the 8 failures (§1.2). |
| **inter-arrival-times-agent** | **Yes** | Extract the batch/burst release process: burst-size distribution (7 bursts), within-burst IAT (11 intervals, ~1.6 s), between-burst gap (6 gaps, ~377 s) (§1.3). |
| **quantities-quality-agent** | **No** | No quantity or quality columns exist in the cleaned log. Workpiece quantity is constant 1 per case (the `parameters` quantity field carries no variation to estimate), and the 8 failures are transient HTTP errors (418/401), not quality scrap — there is no quality/scrap signal to extract. |
| **distribution-fitting-agent** | **Yes** | Review and finalise all distributions in `activities` + `arrivals`: per-activity service-time families (right-skewed, mean ≈ 32 s, max ≈ 246 s → candidates lognormal/gamma/Weibull/exponential), per-activity failure probabilities (thin, smoothed), and batch-arrival parameters (very thin). Cross-check all fitted service times against `planned_operation_time` as a sanity anchor. |

**Execution order:** durations-processing-times-agent and inter-arrival-times-agent in parallel → distribution-fitting-agent last (it consumes their raw estimates). Spec revisions §1.4–1.5 (variant mix, early-exit ≈ 0) are applied by the orchestrator to `variants` after extraction; no sub-agent owns that section.

---

## 3. What Is Skipped and Why

- **quantities-quality-agent:** skipped — no quantity/quality columns (see table above).
- **Per-activity × resource service-time splits:** skipped — topology shows no resource-specific service-time behaviour (only vgr has real contention, 46%, and it is 100% FIFO with no overtakes; all other classes 100% extraneous waiting).
- **Queueing/waiting-time extraction:** out of scope for the 4 agents — waiting is dominated by extraneous (idle/hand-off) time (hbw 64%, vgr 54%) and is a control-policy property (hbw priority, vgr FIFO), already captured in `control_policies`, not a fitted distribution.
- **Routing/early-exit estimation:** not re-extracted — routings are fixed in `variants`; only the early-exit probabilities are revised to ≈ 0 (§1.5).

---

## 4. Risks & Assumptions

1. **Thin samples everywhere:** 192 instances / 20 activities; pm and dm activities have 1–2 instances each; 7 bursts / 6 gaps for arrivals. All fitted parameters should carry confidence notes; `planned_operation_time` is the fallback anchor.
2. **Retry discrepancy (assumption noted):** the authoritative decision mandates retry-as-new-instance on failure, but the observed data shows cases either skip the failed step or terminate — no same-activity re-instances after a failure. The plan follows the authoritative decision for the spec; the durations agent still estimates per-activity failure probability from the 8 observed failures. Flagged for confirmation.
3. **Burst structure may be a window artifact:** 7 bursts in 53 min; the between-burst gap distribution (n = 6) is provisional for any horizon longer than the window.
4. **hbw priority evidence is machine-specific:** the priority rule (agreement 0.971 vs FIFO 0.559) is driven almost entirely by hbw_2 (55 violations) while hbw_1 is near-FIFO (1 violation). No extraction impact (control policy, not a distribution), but flagged.
5. **Variant mix basis change:** recomputing on all 18 cases changes spec probabilities (0.133/0.067 → likely uniform 0.111); downstream calibration must use the revised mix.

---

## QUESTIONS FOR USER

1. **Retry policy:** the data shows no same-activity re-instances after a failure (cases skip the failed step or terminate), but the authoritative decision says retry the same activity as a new instance. Confirm: (a) retry, (b) skip-and-continue, or (c) terminate — and separately for 418 vs 401?
2. **Thin service-time cells:** pm punch activities have ≈1–2 instances each (dm ≈2). Accept class-level pooling (one "pm punch" / one "dm" distribution) with `planned_operation_time` as anchor, or keep per-activity fits with wide uncertainty?
3. **vgr_1 vs vgr_2:** the first pick is always on vgr_2, subsequent picks on vgr_1 (routing-specific assignment). Pool both for service time (no evidence of a difference), or split per machine?
4. **Burst arrivals on a longer horizon:** is the 7-burst structure a real batch-release behaviour to model beyond the 53-min window, or a window artifact? What inter-burst gap distribution is intended for longer horizons (only 6 gaps observed)?
5. **Failure-probability smoothing:** with 0–5 failures per activity, apply Laplace-style smoothing (and to what prior), or keep raw frequencies (0 for the 17 activities with no observed failure)?
6. **hbw priority scope:** is the activity-priority dispatch (store > store_empty_bucket > get_empty_bucket > unload) a system-wide hbw policy or specific to hbw_2 (which drives 55 of 56 FIFO violations)? Should hbw_1 be modelled FIFO?
