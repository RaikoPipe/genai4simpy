# Topology & Control-Logic Report — fischertechnik_lab_C

**Window:** t0 = 2021-07-01T18:48:23.227456+00:00, T = 5461.5 s (end 2021-07-01T20:19:24.734+00:00)
**Data:** 379 activity instances (3 lifecycle rows each), 37 cases, 21 activities, 15 resources, 9 variants. Outcomes: 374 success / 5 failure.

---

## 1. Censoring & Window Edges

| Item | Value |
|---|---|
| First activity (case start) | `/hbw/unload` |
| Terminal activity (case completion) | `/hbw/store` |
| Complete cases | 13 / 37 |
| Left-censored (in progress at t0) | 0 — **initial WIP = 0** |
| Right-censored (cut at window end) | 0 |
| Incomplete interior cases | 24 |

No case overlaps a window edge, so **no case is window-truncated**. All 24 incomplete cases started and ended their last activity well inside the window. **CORRECTED (Phase 2):** because `detect_censoring` reports **0 censored cases** and `check_spec_against_evidence` flags all 8 affected variants as *"stop mid-process inside the window — NOT censored"*, the deterministic evidence is binding: **all 24 incomplete interior cases are REAL early exits (abandonment/scrap), not window truncation.** The earlier context hypothesis that the 19 success-state incomplete cases were missing data is superseded — that drop rule only covered 1–2 activity stubs, not these longer partial cases. Early-exit probabilities are therefore the **observed values on the full released-case base** (see §4.5).

- **5 cases end on a FAILURE state** → real scrap, included as early exits:
  - 2× `/hbw/unload` failure (HTTP 401, "HBW does not contain workpiece") — WF_101_26, WF_101_28 (both at step 0, i.e. the workpiece was never in the bucket).
  - 3× `/vgr/pick_up_and_transport` failure (HTTP 418, NFC precondition unsatisfied) — WF_103_27 (step 3), WF_104_17 (step 15), WF_1107_13 (step 3).
- **19 cases end on a SUCCESS state at a non-terminal activity** (e.g. after `/sm/sort`, `/mm/drill`, `/dm/drill`, `/hw/human_review`). **CORRECTED (Phase 2): these are REAL early exits (abandonment), not missing data.** They are **included** in the observed early-exit probabilities.

**Variant mix (all 37 released cases):** WF_1106 0.162, WF_102 0.135, WF_103 0.135, WF_101 0.108, WF_105 0.108, WF_1107 0.108, WF_104 0.081, WF_108 0.081, WF_109 0.081.

---

## 2. Resources

15 concrete resources, all capacity 1. Two parallel production lines (confirmed in context) plus shared single-instance resources:

| Resource | Class | Role | Track |
|---|---|---|---|
| `hbw_2` | hbw | Infeed: `/hbw/unload` (37), `/hbw/store_empty_bucket` (34) | **shared** (both tracks) |
| `hbw_1` | hbw | Outfeed: `/hbw/get_empty_bucket` (14), `/hbw/store` (13) | **shared** (both tracks) |
| `vgr_2` | vgr | Infeed transport (step 1, 36 uses) | **shared** (both tracks) |
| `vgr_1` | vgr | Main transport (68 uses) | **shared** (both tracks) |
| `ov_1` / `ov_2` | ov | `/ov/burn`, `/ov/temper` | track 1 / track 2 |
| `mm_1` / `mm_2` | mm | `/mm/mill`, `/mm/drill`, `/mm/deburr`, `/mm/transport_from_to` | track 1 / track 2 |
| `wt_1` / `wt_2` | wt | `/wt/pick_up_and_transport` | track 1 / track 2 |
| `sm_1` / `sm_2` | sm | `/sm/sort`, `/sm/transport` | track 1 / track 2 |
| `pm_1` | pm | `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` | **single-instance** (shop-floor-1 only) |
| `dm_2` | dm | `/dm/drill`, `/dm/lower`, `/dm/cylindrical_drill` | **single-instance** (shop-floor-2 only) |
| `hw_1` | hw | `/hw/human_review` | **shared** (single instance) |

**Track structure (verified):** each case is assigned to exactly one track for ov/mm/wt/sm — the `ov` resource is constant per case (e.g. all WF_101/WF_103/WF_105/WF_109/WF_1107 cases → track 1; all WF_102/WF_104/WF_108/WF_1106 cases → track 2). The two lines are linked only for workpiece exchange: the rework loop (WF_104) crosses tracks (WF_104_17/18 use both mm_1/mm_2, wt_1/wt_2, sm_1/sm_2). `hbw`, `hw`, `pm`, `dm`, `vgr` are **not** paired per track — they are shared/single-instance, answering the context's open question for hbw and vgr: **both tracks share hbw_1/hbw_2 and vgr_1/vgr_2 at the exchange points.**

---

## 3. Variant Routing (complete cases)

Main sequence per variant (from complete cases; `resources_by_step` collapsed to the dominant resource). All variants share the skeleton: `/hbw/unload` → `/vgr/pick_up_and_transport` (vgr_2) → `/hbw/store_empty_bucket` → … → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`.

| Variant | p | Steps | Distinguishing middle section |
|---|---|---|---|
| WF_101 | 0.108 | 16 | ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/sort (track 1) |
| WF_102 | 0.135 | 14 | ov/burn → wt → mm/drill → sm/transport → dm/lower (track 2) |
| WF_103 | 0.135 | 17 | ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/transport → pm/punch_recesses (track 1) |
| WF_104 | 0.081 | 14 + rework* | base 14 steps + probabilistic rework loop after `/hw/human_review` (p=0.33) — see §4.5 |
| WF_105 | 0.108 | 14 | ov/burn → wt → mm/deburr → sm/sort (track 1) |
| WF_108 | 0.081 | 15 | ov/burn → wt → mm/drill → mm/deburr → sm/sort (track 2) |
| WF_109 | 0.081 | 17 | ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/transport → pm/punch_ribbing (track 1) |
| WF_1106 | 0.162 | 14 | ov/burn → wt → mm/transport_from_to → sm/transport → dm/drill (track 2); conditional routing (drill vs cylindrical_drill, ±wt, ±mm/transport_from_to) |
| WF_1107 | 0.108 | 14 | ov/burn → mm/transport_from_to → sm/transport → pm/punch_gill (track 1) |

\* **CONFIRMED (user answer #1):** WF_104 is modelled as a **base sequence (14 steps)** + a **probabilistic rework loop** after `/hw/human_review` (branch probability **0.33** = 1 of 3 observed WF_104 cases reworked). A failed review inserts re-burn/mill/sort (9 rework steps) before the common completion path. The old fixed 23-step linear chain with `early_exit_probability = 1.0` is **not** used.

**WF_1106 variability** (context): modelled as a single process with conditional routing, not separate variants — the 6 cases show `/dm/drill` vs `/dm/cylindrical_drill`, with/without `/wt/pick_up_and_transport` and `/mm/transport_from_to`.

---

## 4. Control Logic

### 4.1 Queue discipline (test_dispatching_rules, 80 decision points)

| Class | FIFO | Best rule | Verdict |
|---|---|---|---|
| **hbw** | 0.508 (65 decisions) | case_age / activity_priority (1.0) | **FIFO rejected** → priority queue |
| vgr | 1.0 (15 decisions) | FIFO | FIFO consistent |

- **hbw is NOT FIFO.** Learned activity priority: `[/hbw/store_empty_bucket, /hbw/unload]` — `/hbw/store_empty_bucket` overtakes a waiting `/hbw/unload` **122×**. Model with `simpy.PriorityResource`.
- **vgr is FIFO** (100% agreement).

### 4.2 Waiting-time causes (decompose_waiting_times, 379 steps)

Overall mean wait 53.3 s; contention 25.5%, prioritization 22.5%, extraneous 52%.

- **hbw** (mean wait 177.9 s, p90 643 s): 26% prioritization (overtaking → non-FIFO, consistent with §4.1), 50% extraneous (resource idle while waiting → hand-off/transport/release delay, not hbw capacity). `/hbw/unload` alone has mean wait 465 s.
- **vgr** (mean 19.4 s): 53% contention (genuine FIFO queueing), 47% extraneous.
- All other classes (dm, hw, mm, ov, pm, sm, wt): ~100% extraneous, negligible contention — no queueing bottleneck; waits are hand-off/transport/release delays.

### 4.3 Release control (detect_release_control, 37 releases)

**Verdict: open (bursty releases)** — not completion-triggered, not WIP-capped.

- Max WIP 9, time-averaged WIP 6.07 (10.8% of time at max).
- WIP at release: mean 5.03, median 5, range 0–8 (no cap).
- **Two-regime arrivals:** 12 bursts, mean burst size 3.08 (values 9,1,5,5,2,2,2,1,1,5,1,3); burst IAT mean 1.97 s; gap IAT mean 418.8 s (gap-to-burst ratio 212). Model the gap process between bursts, **not** the mixed mean IAT (129 s).
- Completion-triggered release rejected: only 10.8% of releases within 5 s of a completion (lift 3.3), 13.5% within 30 s (lift 0.75 < 1).

**CONFIRMED (user answer #4):** model the burst/gap arrival structure as observed — a **single global arrival process into hbw** with bursty inter-arrivals (12 bursts, mean size ~3, burst IAT ~2 s, gaps ~419 s). Reflected in `control_policies.release_rule`; detailed arrival fitting happens in **Phase 4**.

### 4.4 Intra-case concurrency (detect_intra_case_concurrency)

Material: **1.46 overlapping steps per completed case; 81% of cases have overlap.** The next step is requested before the previous one releases its resource. Top overlapping (previous → next) pairs:

| Previous | Next | Count | Mean overlap |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 s |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 s |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 s |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 s |

Physically plausible (a follow-up resource is called while the machine still works). Modelled as concurrent steps, not a strictly sequential chain.

### 4.5 Early exits & failures (observed, full released-case base)

**CORRECTED (Phase 2):** the earlier terminal-case-base re-estimation (user answer #2, "19 success-state incomplete cases = missing data") is **superseded**. `detect_censoring` shows **0 censored cases** and `check_spec_against_evidence` flags all 8 affected variants as *"stop mid-process inside the window — NOT censored"* — the deterministic evidence is binding: these are **REAL early exits**, not window truncation. The context drop rule only covered 1–2 activity stubs, not these longer partial cases. Early-exit probabilities are the **observed values on the full released-case base** (early exits / released cases, `discover_variant_routings`).

**CONFIRMED (user answer #1, unchanged):** WF_104 is modelled as a **base 14-step sequence + probabilistic rework loop** after `/hw/human_review` (branch p = 0.33 = 1 of 3 observed WF_104 cases reworked). The rework loop (re-burn/mill/sort, 9 steps) is a **branch, not an early exit**. The old fixed 23-step linear chain is **not** used.

Observed `early_exit_probability` (early exits / released cases):

| Variant | Released cases | Early exits | `early_exit_probability` | Exit points (activity, state) |
|---|---|---|---|---|
| WF_101 | 4 | 2 | **0.50** | step 0: `/hbw/unload` (failure) ×2 |
| WF_102 | 5 | 3 | **0.60** | step 6: `/vgr/pick_up_and_transport` (success) ×2; step 8: `/mm/drill` (success) ×1 |
| WF_103 | 5 | 3 | **0.60** | step 3: `/vgr/pick_up_and_transport` (failure) ×1; step 4: `/vgr/pick_up_and_transport` (success) ×1; step 12: `/hw/human_review` (success) ×1 |
| WF_104 | 3 | 3 | **1.00** | step 6: `/vgr/pick_up_and_transport` (success) ×1; step 15: `/vgr/pick_up_and_transport` (failure) ×1; step 23: `/sm/sort` (success) ×1 |
| WF_105 | 4 | 2 | **0.50** | step 8: `/sm/sort` (success) ×2 |
| WF_108 | 3 | 2 | **0.667** | step 7: `/vgr/pick_up_and_transport` (success) ×1; step 9: `/sm/sort` (success) ×1 |
| WF_109 | 3 | 1 | **0.333** | step 8: `/mm/deburr` (success) ×1 |
| WF_1106 | 6 | 5 | **0.833** | step 7: `/dm/drill` (success) ×3; step 8: `/dm/cylindrical_drill` (success) ×2 |
| WF_1107 | 4 | 3 | **0.75** | step 1: `/hbw/unload` (success) ×1; step 3: `/vgr/pick_up_and_transport` (failure) ×1; step 8: `/pm/punch_gill` (success) ×1 |

- **5 real scrap cases** (failure state): 2× `/hbw/unload` (401), 3× `/vgr/pick_up_and_transport` (418) — see §1.
- **19 success-state incomplete cases** — **CORRECTED (Phase 2): real early exits (abandonment), included in the observed probabilities above.**

---

## 5. Spec Sections Written

- `window`: t0, horizon 5461.5 s, first `/hbw/unload`, terminal `/hbw/store`.
- `resources`: 15 resources (table in §2), all capacity 1.
- `variants`: 9 variants with per-step resources, concurrency flags, and early-exit probabilities set to the **observed values on the full released-case base** (Phase 2 correction — real early exits, not truncation). WF_104 restructured as base 14 steps + probabilistic rework loop (user answer #1).
- `control_policies`: hbw priority queue (order `[/hbw/store_empty_bucket, /hbw/unload]`, user answer #3), vgr FIFO, release "open (bursty: single global arrival into hbw; 12 bursts, mean size 3.08, burst IAT 1.97 s, gap IAT 418.8 s; detailed fitting in Phase 4)" (user answer #4), 4 concurrent step pairs.
- `initial_state`: WIP at start = 0, no cases in progress, no excluded cases.
- `assumptions`: track structure, shared/single-instance resources, WF_104 rework-loop (confirmed), early-exit interpretation (Phase 2 corrected: all 24 incomplete interior cases = real early exits, observed probabilities on full released-case base), hbw priority queue (confirmed), bursty release (confirmed), concurrency evidence.

`check_spec_against_evidence`: **no deviations** (Phase 2 re-run) — the spec now matches the deterministic discovery evidence exactly, including the observed early-exit probabilities for all 8 affected variants.

---

## 6. Confirmed Answers (all 4 open questions resolved)

1. **WF_104 rework loop — CONFIRMED YES.** Modelled as a base sequence (14 steps) + a probabilistic rework loop after `/hw/human_review` (failed review → re-burn/mill/sort). Branch probability = **0.33** (1 of 3 observed WF_104 cases reworked). The fixed 23-step linear chain with `early_exit_probability = 1.0` is **not** used.
2. **19 success-state incomplete cases — CORRECTED (Phase 2): real early exits, NOT missing data.** The earlier "missing data (window truncation)" answer is superseded: `detect_censoring` shows 0 censored cases and `check_spec_against_evidence` flags all 8 affected variants as "stop mid-process inside the window — NOT censored", so the deterministic evidence is binding. Early-exit probabilities are the **observed values on the full released-case base**: WF_101 = 0.50, WF_102 = 0.60, WF_103 = 0.60, WF_104 = 1.00, WF_105 = 0.50, WF_108 = 0.667, WF_109 = 0.333, WF_1106 = 0.833, WF_1107 = 0.75 (see §4.5).
3. **hbw priority queue — CONFIRMED.** Modelled as a priority queue with order `[/hbw/store_empty_bucket, /hbw/unload]` (simpy.PriorityResource). FIFO rejected (51% agreement); priority rule 100% agreement.
4. **Bursty releases — CONFIRMED: model the burst/gap structure as observed.** Single global arrival process into hbw with bursty inter-arrivals: 12 bursts, mean size ~3, burst IAT ~2 s, gaps ~419 s. Reflected in `control_policies.release_rule`; detailed fitting in Phase 4.
