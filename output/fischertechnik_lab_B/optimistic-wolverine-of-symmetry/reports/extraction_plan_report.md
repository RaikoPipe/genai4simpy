# Extraction Plan Report — Fischertechnik Lab B (Phase 3)

Scope: define the parameter extractions needed to fill the simulation spec sections `activities` (per-activity service times, failure probabilities, retry behaviour) and `arrivals` (case release process). Based on `column_mapping_report.md`, `topology_report.md`, and the typed spec (variants, control_policies, initial_state).

## 1. Data basis

- **Service time** = `operation_end_time` − `time:timestamp` on the `start` row (per authoritative semantics). `complete_service_time` (scheduled→complete, includes queueing) and `planned_operation_time` (nominal) are **not** service times.
- 461 instances, all with the full `scheduled → start → complete` tuple → **no right-censored service times**; initial WIP = 0 → **no left-censored cases**. The 24 early-exit cases are *not* censored: their completed instances are valid samples.
- **9 failed instances** (7× 418, 2× 401): `operation_end_time` deviates up to ~33 s on failed instances and a failed operation is not a completed service → **exclude all 9 from service-time fitting**; use them only for failure/retry estimation (452 successful service times remain).

## 2. Extraction E1 — Service times per activity

- **Grouping: per activity** (20 activities). The topology shows deterministic per-(variant, activity, step) machine routing and **no evidence of resource-specific service behaviour**, so per-activity grouping is the default for the spec.
- **Diagnostic (not a spec split by default):** for the six dual-resource classes (hbw, vgr, ov, wt, mm, sm), also compute per activity × resource statistics. If a machine pair shows a material difference (e.g. `/vgr/pick_up_and_transport` on vgr_1 vs vgr_2, `/ov/burn` on ov_1 vs ov_2), split that activity's service-time distribution by resource in the spec; otherwise keep the pooled per-activity distribution.
- **Exclusions:** the 9 failed instances (see §1). No other exclusions.
- **Small samples:** several activities have low n (e.g. `/hbw/store` n≈14, `/dm/*`, `/pm/*` single-resource steps). Flag n < 15 for the distribution review; prefer simple parametric forms or empirical distributions there.
- **Sanity check:** compare fitted means against `planned_operation_time` (nominal) per activity — large deviations are a data-quality signal, not a fit target.

## 3. Extraction E2 — Failure probabilities

- **Grouping: per activity × status code** (418 vs 401), because the control policy differs by code (418 on `/wt/pick_up_and_transport` → retry; 401 and other 418 → case abandonment).
- Observed base rates (to be recomputed exactly by the agent): `/wt/pick_up_and_transport` 418 ≈ 4/its instances; `/hbw/unload` 401 = 1/38; `/vgr/pick_up_and_transport` 401 = 1/its instances; `/hbw/store_empty_bucket` 418 = 1/37 (the WF_102_15 case that skipped it and still completed is an observed exception — keep the abandonment rule, note the exception).
- All other activities: 0 observed failures → model as failure probability 0 (do not invent a rate).
- Small-sample caveat: rates come from n = 1–4 failures; report with counts, not just percentages.

## 4. Extraction E3 — Retry behaviour

- Only `/wt/pick_up_and_transport` 418 failures are retried (4 retries across 3 cases, same resource).
- Extract: **retry delay** = scheduled time of the retry instance − complete time of the failed instance (4 observed values, 11.9–71.8 s); **max retries per case** (2 observed for one case); confirm same-resource routing of retries.
- n = 4 → use the empirical values (or a simple bounded form) with an explicit small-sample caveat; do not over-fit.

## 5. Extraction E4 — Case release / arrival process

- **Release time per case** = `scheduled` timestamp of the case's first instance (`/hbw/unload` on hbw_2). 38 releases, 14 bursts.
- **Burst segmentation:** gap IAT (mean 394.7 s) vs intra-burst IAT (mean 2.4 s) are strongly separated → segment with a threshold between them (e.g. 60 s); verify the 14-burst structure is reproduced.
- Extract three components:
  1. **Burst size** — 14 samples (mean 2.7, max 9) → discrete distribution (geometric/Poisson or empirical).
  2. **Intra-burst IAT** — 24 samples (mean 2.4 s) → exponential or empirical.
  3. **Inter-burst gap IAT** — 13 samples (mean 394.7 s) → exponential/lognormal or empirical.
- The first burst (4 cases at t0) is the simulation's initial release burst; initial WIP = 0 is preserved.
- No WIP cap or completion-triggered release (topology §4.2) → open system, no additional arrival parameters.

## 6. What is skipped, and why

| Item | Decision | Reason |
|---|---|---|
| Quantities / quality | **Skip** | No quantity or quality/defect columns exist in the log (1 workpiece per case, no scrap/rework quantities beyond the 9 failures already covered in E2/E3). |
| `complete_service_time` | Skip as parameter | Includes queueing, which is endogenous in the simulation; usable only for validation. |
| `planned_operation_time` | Skip as parameter | Nominal only; used as sanity check in E1. |
| Waiting times (scheduled→start) | Skip as parameter | Endogenous queueing; use for validation of the simulated queues (esp. hbw priority). |
| Per-activity × resource service times as primary grouping | Skip (diagnostic only) | Topology shows deterministic routing, no resource-specific behaviour; split only if the E1 diagnostic shows a material machine difference. |

## 7. Distribution review (always)

For every extracted quantity (E1 service times, E4 arrival components, E3 retry delays): candidate distributions, fit statistics, and a small-sample verdict (parametric vs empirical). Particular attention: `/hw/human_review` (human-paced, likely high variance), `/vgr/pick_up_and_transport` (highest volume, two machines), and the 13-sample gap IAT.

## 8. Sub-agent deployment

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | E1: per-activity service times from 452 successful instances (9 failed excluded) + per-activity × resource diagnostic for the six dual-resource classes; E3: retry-delay samples. |
| inter-arrival-times-agent | **Yes** | E4: release-time series → burst segmentation, burst sizes (n=14), intra-burst IAT (n=24), inter-burst gap IAT (n=13). |
| quantities-quality-agent | **No** | No quantity or quality columns in the log; nothing to extract. |
| distribution-fitting-agent | **Yes** | §7: fit/review all extracted distributions, small-sample handling, sanity check vs `planned_operation_time`. |

## 9. Validation hooks (post-extraction)

- Simulated per-activity service-time means/medians vs observed (452 samples).
- Simulated hbw queue behaviour vs the observed priority order (bucket-return steps ahead of unloads).
- Simulated release pattern (burst count/size, gap statistics) vs the 14 observed bursts over the 5944 s window.
- Failure/retry counts vs the observed 9 failures / 4 retries.
