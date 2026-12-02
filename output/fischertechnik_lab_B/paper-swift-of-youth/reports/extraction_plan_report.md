# Extraction Plan Report — Fischertechnik Lab B (paper-swift-of-youth)

**Phase 3 — Parameter Extraction Planning**
**Data basis:** 461 activity instances, 38 cases, 20 activities, 15 resources (9 classes), window T ≈ 5,943.71 s (2021-06-30 15:24:34 → 17:03:37 UTC).
**Layout:** lifecycle (scheduled/start/complete, 3 rows per instance). Actual duration = `operation_end_time` − `time:timestamp` on the `start` row. Queueing time observable (scheduled → start). 9 failure instances retained (real factory behavior).

---

## 1. Extraction Items

### E1 — Actual service times (per activity)
- **Grouping strategy:** start at **activity × resource** level (e.g., `/vgr/pick_up_and_transport` × {vgr_1, vgr_2}; `/hbw/*` × {hbw_1, hbw_2}; `/ov/burn` × {ov_1, ov_2}; `/mm/*` × {mm_1, mm_2}; `/wt/*` × {wt_1, wt_2}; `/sm/*` × {sm_1, sm_2}).
- **Split rule (high-volume activities):** for vgr (127 inst.), hbw (104), mm (54), ov (47), wt (41), sm (37), hw (30) — test whether duration differs by resource (non-parametric test + practical effect-size threshold, e.g. ≥10–20% relative median difference). **Split only where the difference is real and measurable**; otherwise collapse to activity level.
- **Low-sample combos:** pool **within resource class** — pm (13 instances across 3 activities: punch_recesses / punch_gill / punch_ribbing) and dm (8 instances across 2: lower / cylindrical_drill).
- **Exclusions:**
  - Failed instances are **excluded from the service-time distributions** (aborted durations may be censored) but retained for E4.
  - The 6 zero-duration `/hw/human_review` instances are **kept** (genuine instantaneous reviews, not data errors).
  - The 3 failure-terminated cases (WF_102_16, WF_102_17, WF_104_9): their **successfully completed steps are valid service observations and are included** in E1; they remain excluded only from routing / variant-mix / early-exit estimation (handled in Phase 2).

### E2 — Planned durations (separate set)
- Parse `planned_operation_time` (timedelta → seconds; 22 distinct values, 5–222 s).
- Extract **per activity** (and per activity × resource where it varies) as a **separate parameter set** for comparison/validation against E1 (planned-vs-actual ratio, bias, variance).

### E3 — Inter-arrival times
- **All 38 cases, including the 3 failure-terminated cases** — arrivals are real system inputs.
- Case arrival time = first `scheduled` timestamp of the case.
- Known structure: open release, **bursty two-regime** process (in-burst IAT ≈ 2.4 s, inter-burst gap ≈ 395 s, mean burst size ≈ 2.7) → fit within-burst and between-burst IATs as separate regimes.

### E4 — Failure probabilities & retry delays (explicit, not deferred to manual modeling)
- **`/wt/pick_up_and_transport`** — retry-on-same-resource with delay:
  - Per-attempt failure probability (binomial, with confidence interval).
  - **Retry delay** = time from failed attempt's completion to the next attempt's start on the same resource. Observed retry delays: 4 (WF_104_8 ×2, WF_109_6 ×1, WF_1107_7 ×1) — small sample, flag accordingly.
- **`/hbw/store_empty_bucket`** — skip-on-failure, **no retry**: per-attempt failure probability only (no delay parameter).
- **`/hbw/unload`** and **`/vgr/pick_up_and_transport`** — terminal failures (the 3 failure-terminated cases end here with no recovery): extract per-attempt failure probability; model as terminal (case ends).
- All failure probabilities reported with confidence intervals (small n).

### E5 — Distribution fitting (review of all extracted samples)
- Fit candidate distributions to every E1–E4 sample; report fit statistics and the selected distribution per parameter.
- Planned durations (E2): check whether constant per activity (→ deterministic) or variable (→ fitted).

### Skipped
- **Quantities / quality: not extracted.** The nested `parameters` dict carries a quantity field, but each case is a single workpiece (quantity expected constant = 1 — verify with a quick constancy check during E1 data prep). No quality / pass-fail attribute columns exist beyond `lifecycle:state`, which is already consumed by E4.

---

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason / Scope |
|---|---|---|
| **durations-processing-times-agent** | **Yes** | E1 + E2 + E4: actual service times at activity × resource level with split/pool rules; planned durations as a separate validation set; explicit failure probabilities and retry-delay parameters for `/wt/pick_up_and_transport`, `/hbw/store_empty_bucket`, `/hbw/unload`, `/vgr/pick_up_and_transport`. |
| **inter-arrival-times-agent** | **Yes** | E3: all 38 cases (incl. the 3 failure-terminated cases); two-regime bursty IAT model (in-burst vs. inter-burst). |
| **quantities-quality-agent** | **No** | No simulation-relevant quantity/quality columns: quantity is constant 1 per case (single workpiece per case; constancy check only), and no quality attributes exist beyond lifecycle state (handled by E4). |
| **distribution-fitting-agent** | **Yes** | E5: distribution review/fitting for all extracted samples (service times, planned durations, IAT regimes, retry delays; binomial CIs for failure probabilities). |

---

## 3. Assumptions (best-guess, flagged)
1. Failed instances are excluded from service-time distributions (aborted durations potentially censored) but used for E4.
2. Quantity field in `parameters` is constant 1; a constancy check is performed, and if it varies the quantities-quality-agent is deployed as a follow-up.
3. The 3 failure-terminated cases contribute to E1 (their successful steps) and E4 (their terminal failures), but not to routing / variant-mix / early-exit (Phase 2 scope).
4. Retry delay is measured failed-completion → next-start on the same resource.
5. Resource-level split requires both statistical significance and a practically meaningful effect (≥10–20% relative median difference); the agent reports the test evidence for each candidate split.

## 4. Open Questions
- Should a failed attempt's duration be included in the service-time distribution when the failure occurs only after full service (e.g., end-of-operation precondition check)?
- Are terminal failures on `/hbw/unload` / `/vgr/pick_up_and_transport` to be modeled as case termination (scrap) in the simulation, or treated as artifacts to ignore?
