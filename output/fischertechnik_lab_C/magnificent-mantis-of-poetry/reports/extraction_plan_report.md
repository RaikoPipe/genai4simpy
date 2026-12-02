# Extraction Plan — fischertechnik_lab_C (magnificent-mantis-of-poetry)

**Phase:** 4 (parameter extraction) · **Run dir:** `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_C/magnificent-mantis-of-poetry`
**Data:** `work_files/eventlog_cleaned.parquet` — 1,137 rows, 379 activity instances (3 lifecycle rows each), 37 work orders, 9 variants, 21 activities, 15 resources.
**Window:** 2021-07-01 18:48:23 → 20:19:24 UTC (horizon 5,461.5 s ≈ 91 min). `wip_at_start = 0`; 0 censored cases.

---

## 1. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | **Yes** | 21 activities with 379 complete instances; service times must be fitted per activity from `start` rows only, plus per-activity failure probabilities (5 failed instances). |
| **inter-arrival-times-agent** | **Yes** | 37 case releases in 12 bursts with a clear two-regime structure (in-burst IAT ≈ 2.0 s, gap IAT ≈ 419 s); a single global arrival process into `/hbw/unload` must be characterised. |
| **quantities-quality-agent** | **Yes** | Quality/routing-relevant statistics exist: WF_104 rework pass after `/hw/human_review` (1 observed), failure-only scrap rates per variant, human-review green-button outcomes (15/17), and batch `quantity` fields in `parameters`. |
| **distribution-fitting-agent** | **Yes** | All samples are small (37 cases, 2–6 per variant); a final review pass is needed to enforce conservative distribution choices, pooling, and sanity checks against `planned_operation_time`. |

All four agents are deployed; none is skipped.

---

## 2. durations-processing-times-agent

**Task:** extract service-time distributions and failure probabilities for all 21 activities.

- **Data (authoritative):** `actual_duration = operation_end_time − time:timestamp` on **`start` rows only** (service time, no queueing). Never use `complete_service_time` (includes queueing) or `scheduled`-row `operation_end_time` (planned future timestamp).
- **Grouping strategy:**
  - **Per activity, pooled across variants and resources** (default). Rationale: 2–6 cases per variant makes per-activity × variant samples unusable (n ≈ 1–4); the topology shows **no resource-specific behaviour** (vgr FIFO at 100 %, no contention anywhere; ov/mm/wt/sm paired per line but no evidence of duration differences between `*_1`/`*_2`).
  - **Route exception:** `/vgr/pick_up_and_transport` (10 distinct planned times), `/wt/pick_up_and_transport`, `/mm/transport_from_to` are route-dependent. Group by route (start/end positions from `parameters`) **only if n ≥ 10 per route**; otherwise pool and flag the residual variance.
- **Exclusions:**
  - `/hbw/unload` 0.03 s instance — **data error, drop** from fitting.
  - The 5 **failed** instances (2× `/hbw/unload` HTTP 401, 3× `/vgr` HTTP 418) — precondition violations, no real service performed → **exclude from service-time fitting**, but **include in failure-probability estimation**.
- **Failure probabilities (per activity):** from `lifecycle:state` on `complete` rows — `/hbw/unload` 2/37 ≈ 0.054, `/vgr/pick_up_and_transport` 3/n_vgr, all others 0. These are the per-activity scrap (precondition-failure) rates; report with confidence intervals (small denominators).
- **Known override:** `/ov/burn` — use the **observed mean ≈ 31 s**, not the planned 222 s (digital twin of actual behaviour).
- **Waiting times:** not extracted here (start rows already exclude queueing); hbw priority queue and vgr FIFO are already fixed in the spec.

## 3. inter-arrival-times-agent

**Task:** characterise the single global arrival/release process.

- **Data:** one release per case = timestamp of the case's first `scheduled` event (queue entry of `/hbw/unload`, the first activity). 37 releases total.
- **Structure (from release-control detection):** **open release with bursts** — 37 releases in **12 bursts** (mean burst size 3.1, range 1–9); **in-burst IAT ≈ 2.0 s**, **inter-burst gap ≈ 419 s** (two-regime). No WIP cap, no completion-triggered release (max WIP 9, time-avg 6.07).
- **Plan:**
  1. Extract per-case release times; segment into the 12 bursts (gap threshold between the two regimes).
  2. Fit: burst-size distribution (n = 12 — small; report empirical counts + conservative fit), in-burst IAT (≈ 2 s; near-deterministic or exponential), inter-burst gap (≈ 419 s; exponential or lognormal with CI).
  3. **Variant mix:** single global stream, then split by process-model proportions already in the spec (WF_101 0.1081, WF_102 0.1351, WF_103 0.1351, WF_104 0.0811, WF_105 0.1081, WF_108 0.0811, WF_109 0.0811, WF_1106 0.1622, WF_1107 0.1081) — the 9 models are interleaved draws from one stream.
- **Caveat:** only 12 gaps → gap distribution is the weakest estimate; prefer mean-anchored exponential and report the CI; do not overfit.

## 4. quantities-quality-agent

**Task:** compute quantity and quality statistics.

- **Batch quantities:** extract the `quantity` field from `parameters` / `requested_service_url` per case; report distribution (expected: 1 workpiece per work order — verify and confirm).
- **Scrap rates (failure-only, per variant):** WF_101 2/4 = 0.50, WF_103 1/5 = 0.20, WF_104 1/3 ≈ 0.33, WF_1107 1/4 = 0.25, others 0. Denominators are 3–5 cases → report with wide CIs; also compute the pooled global rate (5/37 ≈ 0.135) as a sanity check. **Keep** the 5 failure-ending sequences (real scrap); **drop** the 19 success-ending non-terminal stubs from early-exit estimation (missing data, per `lifecycle:state`).
- **WF_104 rework:** rework pass after `/hw/human_review` observed in 1 of 3 WF_104 cases (WF_104_18, steps 15–23); the other two WF_104 cases are scrapped/incomplete. Estimate the rework-branch probability from observed data (1/3) with an explicit uncertainty flag — it is a **probabilistic branch after human review**, not a fixed step.
- **Human review outcomes:** `human_workstation_green_button_pressed` = 1 in 15/17 instances (0.882) — report as review-outcome statistic (context for the rework branch).
- **No other quality columns exist** (no defect counts, no rework quantities) — do not invent them.

## 5. distribution-fitting-agent

**Task:** review and finalise all distributions produced by agents 1–3.

- **Small-sample guardrails (37 cases, 2–6 per variant):**
  - n < 10 → prefer **deterministic (mean)** or **exponential (mean)**; no 3-parameter fits.
  - Use **pooled** samples (across variants/resources) as the primary basis; per-variant fits only where n ≥ 10 (likely none).
  - Report n, mean, std, and 95 % CI for every fitted parameter.
- **Sanity checks:** compare fitted service times against `planned_operation_time` per activity (expect agreement except `/ov/burn`, where observed ≈ 31 s is authoritative); flag any activity whose fitted mean deviates > 2× from plan for manual review.
- **Finalise:** per-activity service-time distributions, per-activity failure probabilities, arrival process (burst size / in-burst IAT / gap), rework probability, variant mix (fixed from case counts), and the quantities summary.

---

## 6. Global exclusions & data handling

| Item | Handling |
|---|---|
| `/hbw/unload` 0.03 s instance | Drop (data error) |
| 5 failed instances (401/418) | Exclude from service-time fitting; include in failure/scrap rates |
| 19 success-ending non-terminal cases | Exclude from early-exit & routing-completeness estimation (missing data); their complete activity instances remain usable for service times |
| 5 failure-ending cases | Keep (real scrap) |
| `complete_service_time` | Context only (response time incl. queueing) — never a service duration |
| `planned_operation_time` | Context / sanity check only (except as noted for `/ov/burn`) |

---

## 7. DECISIONS (assumptions made autonomously)

1. **Release time = first `scheduled` timestamp per case** (queue entry of `/hbw/unload`), consistent with the release-control detection.
2. **Failed instances excluded from service-time fitting** (precondition violations performed no real service) but **included in failure-probability estimation**.
3. **Durations pooled per activity across variants and resources**; per-route grouping only for the three route-dependent transport activities and only if n ≥ 10 per route. No per-activity × resource grouping (topology shows no resource-specific behaviour).
4. **WF_104 rework probability = 1/3** (1 rework pass observed out of 3 WF_104 cases; the other two are scrapped/incomplete) — flagged as high-uncertainty, modelled as a probabilistic branch after `/hw/human_review`.
5. **Variant mix taken from all 37 cases** (spec probabilities); the 19 missing-data cases still count for mix (each case has a definite `process_model_id`).
6. **`/ov/burn` fitted to observed ≈ 31 s**, overriding the 222 s plan.
7. **Inter-burst gap (n = 12) fitted as mean-anchored exponential** with CI rather than a heavier-tailed fit, given the tiny sample.
8. **Global scrap sanity rate 5/37 ≈ 0.135** reported alongside per-variant failure-only rates.
