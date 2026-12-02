# Topology & Control-Logic Report — fischertechnik_lab_C

**Run dir:** `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_C/magnificent-mantis-of-poetry`
**Window:** `t0 = 2021-07-01T18:48:23.227456+00:00`, horizon `5461.5 s` (~91 min), end `20:19:24.734`.
**Case key:** `case` (work order). **First activity:** `/hbw/unload`. **Terminal activity:** `/hbw/store`.
**Cases:** 37 total → **13 complete** (reach `/hbw/store`), **5 scrap** (end on failure), **19 missing-data** (end on success at a non-terminal activity). **0 right-censored, 0 left-censored.**

---

## 1. Censoring & case classification

`detect_censoring` found **no window-edge truncation**: no case starts before `t0` and none is cut at the window end. All 24 non-complete cases stop *inside* the window, so they are **not** right/left-censored. Per the context file, `lifecycle:state` disambiguates them:

| Class | Count | Definition | Handling |
|---|---|---|---|
| **Complete** | 13 | last activity = `/hbw/store`, state `success` | used for routing & variant mix |
| **Scrap (real early exit)** | 5 | last activity state = `failure`, no further activity | modelled as early exits |
| **Missing data** | 19 | last activity state = `success` but non-terminal, gap to window end 146–4840 s | **excluded** from early-exit estimation (partial log, not scrap) |

> **Key reconciliation:** the deterministic `discover_variant_routings` early-exit rates count *every* mid-window stop, so they are inflated by the 19 missing-data cases. The spec therefore uses **failure-only** scrap rates (see §5). This is the single largest deviation from the raw tool output and is justified by the context file's explicit rule ("keep short sequences ending on a failure state (real scrap); drop … stubs ending on non-terminal activity with no complete/failure (missing data)").

---

## 2. Resources (15 instances, 9 classes)

| Class | Instances | Capacity | Pairing / sharing | Activities |
|---|---|---|---|---|
| `ov` | `ov_1`, `ov_2` | 1 each | **Paired** (line 1 / line 2) | `/ov/burn`, `/ov/temper` |
| `mm` | `mm_1`, `mm_2` | 1 each | **Paired** | `/mm/mill`, `/mm/deburr`, `/mm/drill`, `/mm/transport_from_to` |
| `wt` | `wt_1`, `wt_2` | 1 each | **Paired** | `/wt/pick_up_and_transport` |
| `sm` | `sm_1`, `sm_2` | 1 each | **Paired** | `/sm/sort`, `/sm/transport` |
| `hbw` | `hbw_1`, `hbw_2` | 1 each | **Shared** across both lines | `hbw_2`: `/hbw/unload`, `/hbw/store_empty_bucket`; `hbw_1`: `/hbw/get_empty_bucket`, `/hbw/store` |
| `vgr` | `vgr_1`, `vgr_2` | 1 each | **Shared** across both lines | both: `/vgr/pick_up_and_transport` |
| `pm` | `pm_1` | 1 | **Single-instance** (shop-floor 1 only) | `/pm/punch_ribbing`, `/pm/punch_gill`, `/pm/punch_recesses` |
| `hw` | `hw_1` | 1 | **Single shared** human workstation | `/hw/human_review` |
| `dm` | `dm_2` | 1 | **Single-instance** (shop-floor 2 only) | `/dm/drill`, `/dm/cylindrical_drill`, `/dm/lower` |

**hbw / vgr sharing (resolved from data):** both classes are used by **all 9 variants** on both lines — they are *not* paired per line. `hbw_2` (unload / store_empty_bucket) and `hbw_1` (get_empty_bucket / store) form the shared bucket-handling pair; `vgr_1`/`vgr_2` are two shared transport robots. This matches the context's "shared at the exchange point" hypothesis.

**Line assignment:** each variant is routed to one line's `ov/mm/wt/sm` machines — line 1 (`*_1`): WF_101, WF_103, WF_105, WF_109, WF_1107; line 2 (`*_2`): WF_102, WF_108, WF_1106. **WF_104 and WF_108 use both lines** (workpiece exchange between the two lines).

---

## 3. Variant routing (9 process models)

All variants share the same **front end** (`/hbw/unload` → `/vgr` → `/hbw/store_empty_bucket`) and **back end** (`/hw/human_review` → … → `/hbw/store`). Divergence is in the middle (line + machining ops).

| Variant | p (of released) | Line | Middle sequence (after store_empty_bucket) | Conditional / branch |
|---|---|---|---|---|
| **WF_101** | 0.1081 | 1 | burn, temper, wt, mill, deburr, sort, vgr | — |
| **WF_102** | 0.1351 | 2 | burn, **wt (0.5)**, drill, sm-transport, dm/lower, vgr | optional `/wt/pick_up_and_transport` (1/2 complete) |
| **WF_103** | 0.1351 | 1 | burn, temper, wt, mill, deburr, sm-transport, **pm/punch_recesses (0.5)**, vgr | optional `/pm/punch_recesses` (1/2 complete) |
| **WF_104** | 0.0811 | 1+2 | burn, wt, sort, vgr, vgr, wt, deburr, sm-transport, pm/punch_gill, vgr, **human_review → rework pass** (vgr, store_empty_bucket, burn, wt, mill, sort, vgr, vgr, vgr) | **rework loop** after review (see §5) |
| **WF_105** | 0.1081 | 1 | burn, wt, deburr, sort, vgr | optional `/hbw/get_empty_bucket` (1/2 complete) |
| **WF_108** | 0.0811 | 2 | burn, wt, drill, deburr, sort, vgr, vgr | — |
| **WF_109** | 0.0811 | 1 | burn, temper, wt, mill, deburr, sm-transport, pm/punch_ribbing, vgr | — |
| **WF_1106** | 0.1622 | 2 | burn, wt, mm-transport, sm-transport, **XOR: dm/drill (0.667) \| dm/cylindrical_drill (0.333)**, vgr | **XOR branch** at dm step (see §5) |
| **WF_1107** | 0.1081 | 1 | burn, mm-transport, sm-transport, pm/punch_gill, vgr | — |

**WF_1106 variability** (context: "single process model with conditional routing") is modelled as a **mutually-exclusive (XOR) choice** at the dm step: exactly one of `/dm/drill` (4/6 = 0.667) or `/dm/cylindrical_drill` (2/6 = 0.333) executes per case. It is *not* two sequential optional steps.

**Optional steps** (present in ~1/2 of *complete* cases → real conditional routing, not truncation): WF_102 `/wt/pick_up_and_transport` (0.5), WF_103 `/pm/punch_recesses` (0.5), WF_105 `/hbw/get_empty_bucket` (0.5).

---

## 4. Control logic

### 4.1 Queue discipline (`test_dispatching_rules`)
| Class | Best rule | FIFO agreement | Decision points | Verdict |
|---|---|---|---|---|
| **hbw** | `case_age` (oldest case first) | **50.8 %** | 65 | **NOT FIFO** → priority queue |
| **vgr** | `FIFO` | **100 %** | 15 | FIFO |
| ov, mm, wt, sm, pm, hw, dm | — | — | 0 | no observable queueing (waiting is hand-off, not contention) |

**hbw is served by activity priority, not FIFO.** The learned priority order is **`/hbw/store_empty_bucket` > `/hbw/unload`** (store_empty_bucket overtakes unload 122 times). `case_age` (100 %) is the best *case-level* rule, but the activity-level priority explains the overtaking. Modelled as `simpy.PriorityResource` with `priority_order = ["/hbw/store_empty_bucket", "/hbw/unload"]`.

### 4.2 Waiting-time causes (`decompose_waiting_times`)
Waiting at `hbw` is dominated by **prioritization** (later-enabled cases overtaking) — consistent with the non-FIFO finding. Waiting at the other classes is **extraneous** (resource idle while the case waits: hand-off / transport / release), not FIFO contention. No class shows a material *contention* share, so no additional priority classes are needed.

### 4.3 Release control (`detect_release_control`)
**Verdict: OPEN with bursty releases.** 37 releases in **12 bursts** (mean burst size 3.1, range 1–9); burst IAT ≈ 2.0 s, gap IAT ≈ 419 s (two-regime). Max WIP 9, time-averaged WIP 6.07. **No WIP cap and no completion-triggered release** detected (share of releases within 5 s / 30 s of a completion is not elevated over chance). Modelled as `release_rule = "open (bursty releases)"`.

### 4.4 Intra-case concurrency (`detect_intra_case_concurrency`)
A case **can occupy multiple resources at once**. The material overlap is `/hbw/store_empty_bucket` running concurrently with the *next* step:
- with `/ov/burn` — 17 cases, mean overlap 35.5 s
- with `/vgr/pick_up_and_transport` — 13 cases, mean overlap 28.8 s

The follow-up resource is requested before the bucket-store step releases, so these pairs are modelled with `concurrent_with_previous = true` (the model is **not** a strictly sequential step chain).

---

## 5. Early exits (scrap) — failure-only

5 cases end on a **failed** activity and abort (no subsequent activity in the same case). These are **precondition violations**, not service failures:

| Case | Variant | Failed activity | Error | Scrap rate (failure-only) |
|---|---|---|---|---|
| WF_101_26, WF_101_28 | WF_101 | `/hbw/unload` | HTTP 401 "workpiece not in warehouse" | 2/4 = **0.50** |
| WF_103_27 | WF_103 | `/vgr/pick_up_and_transport` | HTTP 418 unsatisfied NFC precondition | 1/5 = **0.20** |
| WF_104_17 | WF_104 | `/vgr/pick_up_and_transport` | HTTP 418 unsatisfied NFC precondition | 1/3 = **0.33** |
| WF_1107_13 | WF_1107 | `/vgr/pick_up_and_transport` | HTTP 418 unsatisfied NFC precondition | 1/4 = **0.25** |

- **After a failure the case is scrapped** (aborts); there is **no retry** and **no rework** on these paths.
- **WF_104 rework loop** (context: "failed human review → reprocessed") is a *separate* mechanism from scrap: WF_104_18 (the longest observed case, 23 steps) shows a **second processing pass after `/hw/human_review`** (steps 15–23: vgr → store_empty_bucket → burn → wt → mill → sort → vgr → vgr → vgr). This is a quality rework pass, modelled inline in the WF_104 sequence. Note WF_104 has **no complete case** in the window, so its terminal `/hbw/store` is not directly observed.
- **Contradiction with the column-mapping report:** that report states the 3 vgr failures were "retried successfully later in the same case." **Verified in the data that all 5 failures are terminal** (no subsequent activity in the same case). The data is binding; the failures are scrap.

---

## 6. Initial state

`wip_at_start = 0` — no case has activity before `t0`. No cases excluded from estimation (0 censored). `cases_in_progress = []`, `excluded_from_estimation = []`.

---

## 7. DECISIONS (assumptions made under ambiguity)

1. **Early exits = failure-only.** The tool's `early_exit_probability` counts all mid-window stops; per the context file, the 19 success-ending non-terminal cases are missing data, not scrap. Spec uses failure-only rates (WF_101 0.50, WF_103 0.20, WF_104 0.33, WF_1107 0.25; others 0). *This is the main deviation from raw tool output and is logged as a justified override (source: context_file).*
2. **hbw / vgr are shared, not paired.** Data shows both classes used by all 9 variants on both lines → shared handling/transport resources at the exchange points.
3. **WF_1106 = XOR branch** at the dm step (drill 0.667 / cylindrical_drill 0.333), not two sequential optional steps.
4. **Optional steps** WF_102 `/wt` (0.5), WF_103 `/pm/punch_recesses` (0.5), WF_105 `/hbw/get_empty_bucket` (0.5) are real conditional routing (present in ~1/2 of *complete* cases).
5. **WF_104 rework** modelled inline (schema has no branch node; only one case exhibits the rework pass). WF_104's terminal `/hbw/store` is unobserved (no complete WF_104 case).
6. **hbw priority order** = `[store_empty_bucket, unload]` from the learned activity-priority rule (FIFO rejected at 50.8 %).
7. **Release = open (bursty)**; no WIP cap / completion trigger detected.
8. **Concurrency** limited to the two `store_empty_bucket` overlap pairs; all other steps sequential.
9. **Failures are precondition violations (HTTP 401/418)** that scrap the case; no retry/rework on the failure path (contradicts the mapping report's "retried successfully" note — data is binding).

---

## 8. Open questions

None that block the topology. The only residual uncertainty is **WF_104's terminal step** (no complete WF_104 case in the window) — its sequence is taken from the longest observed case (WF_104_18) and ends with the rework pass; the final `/hbw/store` is assumed by analogy with all other variants.
