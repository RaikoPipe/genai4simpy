# Topology Report — fischertechnik_lab_B (run wild-axiomatic-pelican)

## 1. Observation Window & Censoring

| Property | Value |
|---|---|
| Window | 2021-06-30 15:24:34 → 17:03:37 UTC (5,943.7 s ≈ 99 min) |
| Cases | 38 (14 complete, 24 early-exit, 0 right-censored, 0 left-censored) |
| Activity instances | 461 (3 lifecycle rows each: scheduled / start / complete) |
| Activities | 20 |
| Resources | 15 (9 classes, 2 shop floors) |
| Variants | 9 (WF_101…WF_109, WF_1106, WF_1107) |
| Outcomes | 452 success, 9 failure (7 × HTTP 418, 2 × HTTP 401) |
| Initial WIP at window start | 0 (no left-censored cases) |

**Censoring verdict:** No case is cut by the window edges. The 24 cases that end without the terminal activity `/hbw/store` end well inside the window → they are **early exits** (scrap/abandonment), not truncation. They are excluded from routing and variant-mix estimation but included in arrival/service-time estimation.

## 2. Resources

15 machines, capacity 1 each. Suffix `_1`/`_2` = shop floor. The process runs **floor 2 first, then floor 1**: all early steps (unload, first transports, burn, temper, mill/drill, sort/transport, lower, punch) execute on `_2` machines; after `/hw/human_review` (hw_1) the remaining steps (get_empty_bucket, final transports, store) execute on `_1` machines.

| Class | Machines | Activities observed |
|---|---|---|
| hbw (bucket warehouse) | hbw_1, hbw_2 | /hbw/unload, /hbw/store_empty_bucket, /hbw/get_empty_bucket, /hbw/store |
| vgr (vision gripper robot) | vgr_1, vgr_2 | /vgr/pick_up_and_transport (127 instances — the dominant activity) |
| ov (oven) | ov_1, ov_2 | /ov/burn, /ov/temper |
| wt (work table) | wt_1, wt_2 | /wt/pick_up_and_transport |
| mm (milling machine) | mm_1, mm_2 | /mm/mill, /mm/deburr, /mm/drill, /mm/transport_from_to |
| sm (sorting machine) | sm_1, sm_2 | /sm/sort, /sm/transport |
| dm (drilling machine) | dm_2 only | /dm/lower, /dm/cylindrical_drill |
| pm (punching machine) | pm_1 only | /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing |
| hw (human workstation) | hw_1 only | /hw/human_review |

## 3. Variant Routings (from complete cases)

Variant mix (all 38 released cases): WF_101 15.8%, WF_102 13.2%, WF_103 13.2%, WF_104 13.2%, WF_105 10.5%, WF_109 10.5%, WF_1106 10.5%, WF_108 7.9%, WF_1107 5.3%.

Common skeleton: `/hbw/unload` → `/vgr/pick_up_and_transport` → (optional `/hbw/store_empty_bucket`) → `/ov/burn` → … variant-specific machining … → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`.

| Variant | p | Steps | Main sequence (machining core) | Early-exit p |
|---|---|---|---|---|
| WF_101 | 0.158 | 16 | burn → temper → mill → deburr → sort | 0.667 (after 12 steps: 75%, after 15: 25%) |
| WF_102 | 0.132 | 13 | burn → drill → sm/transport → lower | 0.60 |
| WF_103 | 0.132 | 13* | burn → temper → mill → deburr → sm/transport → punch_recesses | 1.0 (no complete case; *longest partial) |
| WF_104 | 0.132 | 19 | burn → mill → sort → deburr → sm/transport → punch_gill | 0.60 |
| WF_105 | 0.105 | 14 | burn → deburr → sort | 0.50 (after /sm/sort success) |
| WF_108 | 0.079 | 15 | burn → drill → deburr → sort | 0.333 |
| WF_109 | 0.105 | 13* | burn → temper → mill → deburr → sm/transport → punch_ribbing | 1.0 (no complete case; *longest partial) |
| WF_1106 | 0.105 | 14 | burn → mill → sm/transport → cylindrical_drill | 0.50 |
| WF_1107 | 0.053 | 15 | burn → mm/transport_from_to → sm/transport → punch_ribbing | 0.0 |

Variant-specific differences:
- **Bucket handling:** `/hbw/store_empty_bucket` (after the first vgr transport) is present in most variants but absent in WF_102/WF_104 in one complete case each (50% presence) — modelled as a variant step with the observed presence probability.
- **Machining core** differs per variant (mill vs drill vs punch combinations; temper only in WF_101/103/109; sort only in WF_101/104/105/108).
- **WF_103 and WF_109 have no complete case** in the window; their sequences are the longest observed partial sequences (all 5 and 4 cases respectively exit early), with the tail (get_empty_bucket → vgr → store) inferred from sibling variants.

## 4. Early Exits / Conditional Branches

24 of 38 cases (63%) stop mid-process, well inside the window. Exit points:

| Exit after (state) | Cases | Interpretation |
|---|---|---|
| /hw/human_review (success) | 14 | **Quality gate**: human review rejects the part after successful inspection → scrap/rework outside the log. Dominant exit mode. |
| /sm/sort (success) | 2 (WF_105) | Conditional termination after sorting |
| /ov/burn (success) | 1 (WF_103) | Early termination after burn |
| /dm/cylindrical_drill (success) | 1 (WF_1106) | Conditional termination after drilling |
| /vgr/pick_up_and_transport (failure) | 1 (WF_102) | Abandonment after failed transport |
| /hbw/unload (failure) | 2 (WF_102, WF_104) | Abandonment after failed first unload |

Modelled as per-variant `early_exit_probability` / `early_exit_after_n_steps` in the spec.

## 5. Failure / Retry Behaviour

- 9 failed completions: 7 × HTTP 418 (precondition not met), 2 × HTTP 401 (not authorised).
- A retry appears as a **new activity instance of the same case** (same case + activity, new `identifier:id`); up to 6 instances of the same case+activity observed (`/vgr/pick_up_and_transport` on WF_101_13).
- Modelled as a retry loop until success or case abandonment (abandonment probability taken from the observed early-exit-after-failure cases).

## 6. Queue Disciplines (dispatching)

| Class | Decisions | FIFO | Best rule | Verdict |
|---|---|---|---|---|
| hbw | 66 | 50% | case_age 98.5% (≈ activity_priority 97%) | **FIFO rejected** → priority queue |
| vgr | 21 | 100% | FIFO | FIFO |

- **hbw is NOT FIFO.** Later-enabled steps overtake earlier ones (top overtake: `/hbw/store_empty_bucket` over waiting `/hbw/unload`, 110 times). The learned activity priority order is `[/hbw/store, /hbw/get_empty_bucket, /hbw/store_empty_bucket, /hbw/unload]` — i.e. finishing a case (store) and bucket logistics are served before new unloads. Modelled with `simpy.PriorityResource` using this order (case_age and activity_priority are near-equivalent; the priority order is the implementable form).
- **vgr is FIFO** (100% agreement over 21 decision points).
- All other classes (dm, hw, mm, ov, pm, sm, wt) show no overtaking and negligible contention → FIFO assumed.

## 7. Waiting-Time Causes

Overall mean wait 41.0 s (p90 66.6 s). By resource class:

| Class | n | Mean wait | Contention | Prioritization | Extraneous (idle) |
|---|---|---|---|---|---|
| hbw | 104 | 144.8 s | 27.5% | 28.3% | 44.2% |
| vgr | 127 | 23.0 s | 49.5% | 0% | 50.5% |
| all others | 230 | ≤ 6.3 s | 0% | 0% | 100% |

- **hbw** is the bottleneck: 28% of its waiting is caused by later-enabled steps overtaking (non-FIFO discipline, see §6) and 28% by genuine contention; 44% while the machine is idle (hand-off/release delay).
- **vgr** waits are half contention (real queueing), half extraneous (resource idle while the case waits — hand-off/transport/release delay).
- All other machines are essentially never the bottleneck: waiting occurs while they are idle → delays are upstream (hand-off, transport, release control), not queueing.

## 8. Release Control

- **Verdict: open (bursty releases).** No WIP cap (WIP at release: mean 5.0, max 8, max WIP 9, time-avg 5.91) and no completion trigger (release within 5 s of a completion: lift 0.86; within 30 s: lift 1.39 — no significant coupling).
- **Arrivals are bursty (two-regime):** 14 bursts, mean burst size 2.7 (values 1–9), burst IAT mean 2.44 s (median 1.44 s), gap IAT mean 394.7 s (median 294.1 s), gap-to-burst ratio 161.5. Model as a burst/gap process — never the mixed mean IAT (140.3 s).
- `/hw/human_review` is event-driven (green-button): 6 of 30 instances have zero observed service time; review is modelled as an event, not a fixed duration.

## 9. Intra-Case Concurrency

- **68.4% of cases** have at least one pair of overlapping steps; completed cases average **1.57 overlapping step pairs** → the model must NOT be a strictly sequential chain.
- Top overlapping (previous → next) pairs:

| Previous | Next | Count | Mean overlap |
|---|---|---|---|
| /hbw/store_empty_bucket | /ov/burn | 12 | 34.5 s |
| /hbw/store_empty_bucket | /vgr/pick_up_and_transport | 11 | 25.3 s |
| /hbw/get_empty_bucket | /vgr/pick_up_and_transport | 6 | 31.4 s |
| /vgr/pick_up_and_transport | /hbw/get_empty_bucket | 5 | 20.7 s |
| /hbw/store_empty_bucket | /wt/pick_up_and_transport | 3 | 21.7 s |

Interpretation: the **next resource is requested before the previous one releases** — bucket handling (store/get empty bucket) runs concurrently with part transport (vgr/ov/wt). Physically plausible: the bucket is stowed while the part is already being moved to the next machine. All five pairs are modelled as concurrent steps in the spec.

## 10. Spec Sections Written

- `window` — t0, horizon 5943.7 s, first `/hbw/unload`, terminal `/hbw/store`.
- `resources` — 15 machines, capacity 1, 9 classes.
- `variants` — 9 variants with probabilities, step sequences (incl. per-step resources), concurrent-step flags, early-exit probabilities/points.
- `control_policies` — hbw priority queue (order above), vgr FIFO, open bursty release, 5 concurrent pairs.
- `initial_state` — WIP 0, no excluded cases.
- `assumptions` — 12 recorded modelling assumptions (quality-gate interpretation of post-review exits, retry loop, partial sequences for WF_103/WF_109, event-driven human review, etc.).

`check_spec_against_evidence`: **0 deviations** — the spec matches the discovery evidence exactly.

## 11. Open Questions

1. **Post-review exits:** 14 cases stop right after a *successful* `/hw/human_review`. Assumed to be a quality-gate rejection (scrap or rework outside the log). Is the part scrapped, reworked (and re-entering the system), or shipped to a downstream process not in this log?
2. **WF_103 / WF_109 have no complete case** (all 5 and 4 cases exit early). Their tails (get_empty_bucket → vgr → store) are inferred from sibling variants. Is the inferred tail correct, or do these variants genuinely terminate at `/hw/human_review`?
3. **hbw priority order** `[/hbw/store, /hbw/get_empty_bucket, /hbw/store_empty_bucket, /hbw/unload]` is learned from overtaking data (case_age and activity_priority are near-equivalent at 98.5%/97%). Is this a deliberate dispatching rule (e.g. "finish in-progress cases first") or an emergent effect of case age?
4. **Bursty releases:** 14 bursts of 1–9 cases with long gaps (mean 395 s). Is this a human batch-release behaviour (e.g. an operator releasing a batch of orders) that should be modelled explicitly, or is an open arrival stream with burst/gap statistics sufficient?
5. **Failure semantics:** 7 × HTTP 418 (precondition not met) and 2 × HTTP 401 (not authorised) failures are retried as new instances. Are 418/401 failures deterministic (same precondition → same failure) or stochastic? The retry loop is currently modelled as stochastic until success/abandonment.
6. **Zero-duration human reviews:** 6 of 30 `/hw/human_review` instances have zero observed service time. Is review purely event-driven (instant green-button), or do the zero-time instances represent an unlogged delay?
