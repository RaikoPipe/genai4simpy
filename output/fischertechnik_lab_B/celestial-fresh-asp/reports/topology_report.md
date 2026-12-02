# Topology & Control-Logic Report — fischertechnik_lab_B / celestial-fresh-asp

**Phase 2 deliverable.** Source: `eventlog_cleaned.parquet` (1,383 rows × 12 cols, 461 activity instances, 38 cases, 20 activities, 15 resources, 452 success / 9 failure). All numbers below are copied verbatim from the deterministic discovery tools (evidence files under `reports/evidence/`).

---

## 1. Observation window

| Field | Value |
|---|---|
| t0 | 2021-06-30T15:24:34.013477+00:00 |
| horizon | 5943.712523 s (≈ 99.1 min) |
| first activity | `/hbw/unload` |
| terminal activity | `/hbw/store` |

---

## 2. Censoring / window edges (`detect_censoring`)

- **38 cases** total. **14 complete** (reached `/hbw/store`), **0 right-censored**, **0 left-censored**, **24 incomplete-interior**.
- **Initial WIP at window start = 0** — no case started before the window; the simulation starts empty.
- The 24 interior cases end **inside** the window without the terminal activity. This is **not** window truncation (edge tolerance 72.2 s; none overlap the window edges) — they are **early exits** (scrap / abandonment / failure-terminated) and are modelled, not dropped.
- Step-presence on complete cases is used for routing so truncation cannot make always-present steps look optional.

> **Note on WF_102_16:** the context file describes it as a "single-event truncation artifact", but the data shows **27 rows** ending in a `/vgr/pick_up_and_transport` **failure** at 16:10:46 (well inside the window). The data is treated as authoritative: it is a **failure-terminated case**, not a truncation artifact.

---

## 3. Resources (15, all capacity 1)

| Resource | Class | Capacity | Role in process |
|---|---|---|---|
| hbw_1 | hbw | 1 | store / get_empty_bucket (terminal storage) |
| hbw_2 | hbw | 1 | unload / store_empty_bucket (intake) |
| vgr_1 | vgr | 1 | pick_up_and_transport (many positions) |
| vgr_2 | vgr | 1 | pick_up_and_transport (intake) |
| ov_1 | ov | 1 | burn / temper |
| ov_2 | ov | 1 | burn |
| wt_1 | wt | 1 | pick_up_and_transport |
| wt_2 | wt | 1 | pick_up_and_transport |
| mm_1 | mm | 1 | mill / deburr / transport_from_to |
| mm_2 | mm | 1 | mill / drill / deburr |
| sm_1 | sm | 1 | sort / transport |
| sm_2 | sm | 1 | sort / transport |
| dm_2 | dm | 1 | lower / cylindrical_drill |
| pm_1 | pm | 1 | punch_gill / punch_recesses / punch_ribbing |
| hw_1 | hw | 1 | human_review |

Per-step resource assignment is **deterministic per variant** (each step maps to a single concrete resource with share 1.0 in the evidence), so no probabilistic resource choice is needed.

---

## 4. Variant routing (9 variants, `discover_variant_routings`)

Variant mix estimated over **all 38 released cases**. Main sequence from **complete cases**; early exits from interior cases.

| Variant | p (share) | Steps | Early-exit p | Early-exit point(s) |
|---|---|---|---|---|
| WF_101 | 0.1579 | 16 | 0.667 | /hw/human_review (0.75, after 12), /vgr (0.25, after 15) |
| WF_102 | 0.1316 | 13 | **0.3333** | /hw/human_review (after 10) |
| WF_103 | 0.1316 | 13 | 1.0 | /hw/human_review (0.8, after 13), /ov/burn (0.2, after 5) |
| WF_104 | 0.1316 | 19 | **0.5** | /ov/burn (0.5, after 4), /hw/human_review (0.5, after 14) |
| WF_105 | 0.1053 | 14 | 0.5 | /sm/sort (after 8) |
| WF_108 | 0.0789 | 15 | 0.333 | /hw/human_review (after 10) |
| WF_109 | 0.1053 | 13 | 1.0 | /hw/human_review (after 13) |
| WF_1106 | 0.1053 | 14 | 0.5 | /dm/cylindrical_drill (0.5, after 8), /hw/human_review (0.5, after 10) |
| WF_1107 | 0.0526 | 15 | 0.0 | — |

**Routing structure (common skeleton):** every variant starts `/hbw/unload` → `/vgr/pick_up_and_transport` → (optional `/hbw/store_empty_bucket`) → `/ov/burn` → … machine operations (mm/ov/wt/sm/dm/pm) … → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`.

**Non-deterministic routing captured:**
- **Optional storage step** `/hbw/store_empty_bucket` — present in the main sequence of most variants but with presence 0.5 on complete cases for WF_102 / WF_104 (conditional, captured per context).
- **Alternate sequences** (minority routings) observed for WF_102, WF_104, WF_105, WF_1106, WF_1107 (e.g. WF_1106 uses `/mm/transport_from_to` instead of `/mm/mill` in one case; WF_1107 uses `/mm/transport_from_to`+`/pm/punch_ribbing` vs `/mm/mill`+`/pm/punch_recesses`). These are retained as sub-types.
- **WF_103 and WF_109 have no complete case** in the window — their `main_sequence` is the longest observed **partial** sequence and `early_exit_probability = 1.0` (no case of these variants reached `/hbw/store`; all stopped mid-process, mostly after `/hw/human_review`).

**Early-exit correction (context-file rule):** cases that terminate **immediately after a failure with no recovery** (WF_102_16, WF_102_17, WF_104_9) are **failure artifacts, not process early-exits** (failures are modelled as retry-on-same-resource). They are excluded from early-exit estimation, giving WF_102 = 0.3333 and WF_104 = 0.5 (vs the raw 0.6 each). They remain in the variant mix (all 38 were genuinely released).

---

## 5. Control logic

### 5.1 Queue discipline (`test_dispatching_rules`, by resource)

| Class | Decision pts | FIFO | Best rule | Best agreement | FIFO rejected? |
|---|---|---|---|---|---|
| **hbw** | 66 | 0.50 | **case_age** | 0.985 (activity_priority 0.97) | **Yes** |
| **vgr** | 21 | 1.00 | FIFO | 1.00 | No |

- **hbw is NOT FIFO.** Best rule is `case_age` (oldest case first, 98.5%), statistically equivalent to a learned **activity priority** `[/hbw/store, /hbw/get_empty_bucket, /hbw/store_empty_bucket, /hbw/unload]`. Dominant overtake: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (count 110). → Modelled as a **priority queue** (`simpy.PriorityResource`) with that activity order.
- **vgr is FIFO** (100% over 21 decisions).
- All other classes (dm, hw, mm, ov, pm, sm, wt) show **no contention** (100% extraneous waiting, §5.2) → modelled as **FIFO single-server**.

### 5.2 Waiting-time causes (`decompose_waiting_times`)

Overall: mean wait 41.0 s, p90 66.6 s; contention 0.295, prioritization 0.226, extraneous 0.479.

| Class | n | mean wait | p90 | contention | prioritization | extraneous |
|---|---|---|---|---|---|---|
| **hbw** | 104 | 144.8 s | 525.3 s | 0.275 | **0.283** | 0.442 |
| **vgr** | 127 | 23.0 s | 65.0 s | 0.495 | 0.0 | 0.505 |
| ov | 47 | 5.0 s | 6.3 s | 0.0 | 0.0 | 1.0 |
| mm | 54 | 4.9 s | 5.9 s | 0.0 | 0.0 | 1.0 |
| wt | 41 | 4.7 s | 5.7 s | 0.0 | 0.0 | 1.0 |
| hw | 30 | 2.9 s | 4.7 s | 0.0 | 0.0 | 1.0 |
| sm | 37 | 2.3 s | 3.0 s | 0.0 | 0.0 | 1.0 |
| dm | 8 | 2.3 s | 2.8 s | 0.0 | 0.0 | 1.0 |
| pm | 13 | 1.9 s | 2.4 s | 0.0 | 0.0 | 1.0 |

- **hbw** is the only class with material **prioritization** (28.3% of waiting = later-enabled steps overtaking) — consistent with the non-FIFO finding. `/hbw/unload` is the worst single activity (mean 385.6 s, p90 700 s).
- **vgr** waiting is split ~50/50 contention/extraneous (FIFO queueing + hand-off).
- All other classes: **100% extraneous** — the resource is idle while the case waits (hand-off / transport / release delay), not queueing.

### 5.3 Release / arrival control (`detect_release_control`)

- 38 releases; **max WIP 9**, time-averaged WIP 5.91 (15.2% of time at max).
- **Bursty two-regime arrivals:** 14 bursts (mean size 2.71, max 9), within-burst IAT mean 2.44 s, inter-burst gap mean 394.7 s (gap:burst ratio 161.5).
- **Not completion-triggered:** share of releases within 5 s of a completion = 0.026 (lift 0.859 < 1); within 30 s = 0.237 (lift 1.39, weak).
- **Verdict: `open (bursty releases)`** — no WIP cap, no completion trigger. Model an open arrival stream with a burst/gap process (do **not** use the mixed mean IAT).

### 5.4 Intra-case concurrency (`detect_intra_case_concurrency`)

- 0.974 overlapping steps/case (all cases), 1.571 (completed cases); 68.4% of cases have ≥1 overlap; 8% of steps overlap.
- Material (≥20% of cases) pairs, **modelled as concurrent**:
  - `/hbw/store_empty_bucket` → `/ov/burn` — 12/38 (32%), mean overlap 34.5 s
  - `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` — 11/38 (29%), mean overlap 25.3 s
- Below threshold (kept sequential): `/hbw/get_empty_bucket`→`/vgr` (16%), `/vgr`→`/hbw/get_empty_bucket` (13%), `/hbw/store_empty_bucket`→`/wt` (8%).
- Physically plausible: the follow-up resource is requested while the bucket-storage step still runs.

---

## 6. Control-policy summary (spec `control_policies`)

```yaml
queue_discipline:
  hbw: priority
  vgr: fifo
  # dm, hw, mm, ov, pm, sm, wt: fifo (default, no contention observed)
priority_order:
  hbw: [/hbw/store, /hbw/get_empty_bucket, /hbw/store_empty_bucket, /hbw/unload]
release_rule: open (bursty releases)
intra_case_concurrency:
  - /hbw/store_empty_bucket || /ov/burn
  - /hbw/store_empty_bucket || /vgr/pick_up_and_transport
```

**Initial state:** `wip_at_start = 0`, no cases in progress, no cases excluded from estimation (the 3 failure-terminated cases stay in the mix; only early-exit estimation excludes them).

---

## 7. Findings that contradict default assumptions

| Default assumption | Evidence | Resolution |
|---|---|---|
| **FIFO queues** | hbw FIFO agreement only 0.50 vs case_age 0.985; 28.3% of hbw waiting is overtaking | hbw modelled as **priority** queue (activity order above); vgr + others FIFO |
| **Open (Poisson) release** | Arrivals are bursty (14 bursts, gap:burst 161.5); no WIP cap, no completion trigger | `open (bursty releases)` — burst/gap arrival process |
| **Strictly sequential steps** | 2 (prev,next) pairs overlap in ≥20% of cases (32%, 29%) | Model the two `store_empty_bucket` pairs as **concurrent** |
| **Every case completes** | 24/38 cases stop mid-process inside the window; WF_103 & WF_109 100% early-exit | Model **early exits** per variant (probabilities in §4) |

---

## 8. Open questions / assumptions (autonomous-mode resolutions)

1. **WF_102_16 semantics** — context says "single-event truncation artifact"; data shows a 27-row case ending in a mid-window failure. **Resolved:** treated as a failure-terminated case (data authoritative).
2. **Failure-terminated cases as early exits** — WF_102_16/17, WF_104_9 terminate right after an unrecovered failure. **Resolved:** excluded from early-exit estimation (failure artifact, not process exit) per context rule; kept in variant mix.
3. **WF_103 / WF_109 have no complete case** — main sequence is the longest partial sequence; early-exit p = 1.0. **Assumption:** these variants genuinely do not reach `/hbw/store` within the observed window (or the window is too short to observe completion); the partial sequence is used as the routing.
4. **Failure modelling** — 9 failures kept; modelled as **retry-on-same-resource with a delay** (context). Failure probabilities and retry delays are **out of scope** for Phase 2 (fitted later).
5. **Optional storage step** — `/hbw/store_empty_bucket` presence 0.5 on complete cases for WF_102/WF_104; captured as conditional per context.
6. **Resource capacity** — all 15 resources capacity 1 (no evidence of parallel servers).

---

*Spec sections written: `window`, `resources`, `variants`, `control_policies`, `initial_state`, `assumptions`. Deviation check (`check_spec_against_evidence`): 1 remaining deviation — WF_102 early-exit 0.33 vs raw 0.60 — justified by the context-file failure-exclusion rule and logged.*
