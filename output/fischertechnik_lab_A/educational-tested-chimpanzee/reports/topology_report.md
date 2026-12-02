# Topology & Control-Logic Report — fischertechnik_lab_A / educational-tested-chimpanzee

**Observation window:** 2021-07-06 15:08:27.914751 → 16:01:31.117 UTC (T ≈ 3183.2 s ≈ 53.1 min)
**Entities:** 18 cases (workpieces/orders) · 9 process models (variants) · 20 activities · 15 resources (machines)
**Outcomes:** 184 success / 8 failure (7× HTTP 418 precondition-not-met, 1× HTTP 401 not-authorised). A retry of a failed operation is a new activity instance of the same case.

---

## 1. Resources (machines & floors)

15 concrete machines, each capacity 1. The `_1`/`_2` suffix denotes the shop floor; machines of the same class on different floors are **distinct** machines.

| Resource | Class | Floor | Activities served | n steps |
|---|---|---|---|---|
| hbw_1 | hbw | 1 | /hbw/get_empty_bucket, /hbw/store | 14 |
| hbw_2 | hbw | 2 | /hbw/unload, /hbw/store_empty_bucket | 32 |
| vgr_1 | vgr | 1 | /vgr/pick_up_and_transport | 37 |
| vgr_2 | vgr | 2 | /vgr/pick_up_and_transport | 18 |
| ov_1 | ov | 1 | /ov/burn, /ov/temper | 13 |
| ov_2 | ov | 2 | /ov/burn | 5 |
| mm_1 | mm | 1 | /mm/mill, /mm/deburr, /mm/drill | 14 |
| mm_2 | mm | 2 | /mm/mill, /mm/deburr, /mm/drill, /mm/transport_from_to | 7 |
| sm_1 | sm | 1 | /sm/sort, /sm/transport | 9 |
| sm_2 | sm | 2 | /sm/sort, /sm/transport | 6 |
| wt_1 | wt | 1 | /wt/pick_up_and_transport | 8 |
| wt_2 | wt | 2 | /wt/pick_up_and_transport | 6 |
| pm_1 | pm | 1 | /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing | 5 |
| dm_2 | dm | 2 | /dm/lower, /dm/cylindrical_drill | 4 |
| hw_1 | hw | 1 | /hw/human_review | 14 |

**Structural note:** `hbw_2` is dedicated to the *start* of a case (`/hbw/unload`, `/hbw/store_empty_bucket`) while `hbw_1` is dedicated to the *end* (`/hbw/get_empty_bucket`, `/hbw/store`). The two hbw machines therefore rarely contend with each other; the queueing that matters is *within* each machine.

---

## 2. Variant routings (per process_model_id)

Routing is estimated from **complete cases only** (3 of 18: WF_101_30, WF_102_31, WF_1106_22). For the 6 variants with no complete case, the routing is the **longest observed partial sequence** (truncated at the early-exit point) and is low-confidence.

| Variant | p (released) | n cases | completed | Main sequence (complete-case) | Early-exit prob |
|---|---|---|---|---|---|
| WF_101 | 0.133 | 2 | 1 | unload → vgr → store_empty_bucket → vgr → **ov/burn → ov/temper** → mm/mill → mm/deburr → sm/sort → vgr → **hw/human_review** → vgr → get_empty_bucket → vgr → **store** | 0.5 (after step 12, /hw/human_review) |
| WF_102 | 0.133 | 2 | 1 | unload → vgr → **wt** → mm/drill → sm/transport → **dm/lower** → store_empty_bucket → vgr → **hw/human_review** → vgr → get_empty_bucket → vgr → **store** | 0.5 (after step 10, /hw/human_review) |
| WF_103 | 0.133 | 2 | 0 | unload → vgr → store_empty_bucket → vgr → ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/transport → **pm/punch_recesses** → vgr → hw/human_review → get_empty_bucket *(partial)* | 1.0 (after 13/14) |
| WF_104 | 0.067 | 1 | 0 | vgr → store_empty_bucket → ov/burn → wt → mm/mill → sm/sort → vgr → vgr → wt → mm/deburr → sm/transport → **pm/punch_gill** → vgr → hw/human_review → get_empty_bucket *(partial)* | 1.0 (after 15) |
| WF_105 | 0.133 | 2 | 0 | unload → vgr → store_empty_bucket → vgr → ov/burn → wt → mm/deburr → sm/sort → vgr → hw/human_review → get_empty_bucket → vgr *(partial)* | 1.0 (after 9/12) |
| WF_108 | 0.067 | 1 | 0 | unload → vgr → store_empty_bucket → ov/burn → wt → mm/drill → mm/deburr → sm/sort → vgr → vgr → hw/human_review → vgr → get_empty_bucket *(partial)* | 1.0 (after 13) |
| WF_109 | 0.067 | 1 | 0 | unload → vgr → store_empty_bucket → vgr → ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/transport → **pm/punch_ribbing** → vgr → hw/human_review → get_empty_bucket *(partial)* | 1.0 (after 14) |
| WF_1106 | 0.133 | 2 | 1 | unload → vgr → ov/burn → wt → get_empty_bucket → **mm/transport_from_to** → sm/transport → **dm/cylindrical_drill** → vgr → hw/human_review → vgr → get_empty_bucket → vgr → **store** | 0.5 (after step 9, /vgr) |
| WF_1107 | 0.133 | 2 | 0 | unload → vgr → store_empty_bucket → vgr → ov/burn → wt → mm/drill → sm/transport → **pm/punch_ribbing** → vgr → hw/human_review → vgr → get_empty_bucket *(partial)* | 1.0 (after 3/13) |

**Common skeleton:** every variant starts with `/hbw/unload` (hbw_2) and ends with `/hbw/store` (hbw_1) when complete. The middle is a variant-specific machining chain (burn/temper, mill/deburr/drill, sort/transport, punch, lower/cylindrical-drill) interleaved with `/vgr/pick_up_and_transport` moves and a `/hw/human_review` quality gate near the end.

**Early exits / branches:** 12 of 18 cases (67%) stop mid-process **well inside the window** (gaps of 175 s to 2100 s before window end) — these are genuine early exits (scrap/abandonment), **not** window truncation. The dominant exit point is right after `/hw/human_review` (the quality gate) or after a failed `/vgr/pick_up_and_transport`. The 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) are cut by the window end and are excluded from routing/mix estimation.

---

## 3. Censoring summary

| Category | Count | Cases |
|---|---|---|
| Complete (first + terminal activity) | 3 | WF_101_30, WF_102_31, WF_1106_22 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Left-censored (started before window) | 0 | — |
| Incomplete-interior (early exit, **not** truncation) | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |

- **Initial WIP at window start = 0** (no case in progress at t0).
- All 192 instances are fully observed (each has scheduled + start + complete rows); no censored *instances*.
- Routing, step-presence and variant-mix are estimated from the 3 complete cases only; arrival and service-time estimates may use all cases.

---

## 4. Control-logic findings

### 4.1 Queue discipline / dispatching
- **hbw: FIFO rejected.** Over 34 decision points, FIFO agrees only **56%** of the time, while a learned **activity-priority** rule agrees **97%**. Priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`. The dominant overtaking is `/hbw/store_empty_bucket` chosen over a waiting `/hbw/unload` (55 overtakes). → Model hbw as a **priority queue** (simpy.PriorityResource).
- **vgr: FIFO consistent** (100% over 10 decisions).
- All other classes (dm, hw, mm, ov, pm, sm, wt) have too few decision points to reject FIFO; default to FIFO.

### 4.2 Waiting-time decomposition (enabled → start)
Overall mean wait 79.1 s (p90 139.4 s). Share of waiting by cause:

| Class | n | mean wait (s) | contention | prioritization | extraneous (idle) |
|---|---|---|---|---|---|
| hbw | 46 | 289.0 | 0.181 | 0.176 | **0.643** |
| vgr | 55 | 26.4 | 0.456 | 0.0 | 0.544 |
| mm | 21 | 6.2 | 0.0 | 0.0 | 1.0 |
| ov | 18 | 6.2 | 0.0 | 0.0 | 1.0 |
| wt | 14 | 5.5 | 0.0 | 0.0 | 1.0 |
| hw | 14 | 3.9 | 0.0 | 0.0 | 1.0 |
| sm | 15 | 2.7 | 0.0 | 0.0 | 1.0 |
| pm | 5 | 3.2 | 0.0 | 0.0 | 1.0 |
| dm | 4 | 4.1 | 0.0 | 0.0 | 1.0 |

**Interpretation:** the bottleneck is **hbw** (mean wait 289 s, p90 924 s), but **64% of that waiting occurs while the hbw machine is idle** — i.e. the delay is *not* caused by hbw being busy. It is hand-off / transport / release latency (the case is not yet at the machine when it is requested). vgr shows real contention (46% of its wait is queueing behind earlier cases). The prioritization share (18% at hbw) is the fingerprint of the non-FIFO priority rule above.

### 4.3 Release control
- **Verdict: open (bursty releases).** 18 releases, max WIP 12, time-avg WIP 7.09.
- **Not completion-triggered:** 0% of releases fall within 30 s of a case completion (chance 15.6%, lift 0.0).
- **No WIP cap:** WIP at release ranges 0–11 (mean 5.5, cv 0.545) — no consistent ceiling.
- **Two-regime arrivals:** releases come in **bursts** (mean IAT 1.59 s, mean burst size 2.6, 7 bursts) separated by **gaps** (mean 377 s, 6 gaps). Model the gap process and burst size separately — do **not** use the mixed mean IAT (134 s) and do not drop the gaps as outliers.

### 4.4 Intra-case concurrency
- **0.72 overlapping step-transitions per case** (50% of cases have ≥1 overlap; 6.8% of steps overlap) — material, so the model is **not** a strictly sequential chain.
- Dominant concurrent pair: **`/hbw/store_empty_bucket` ∥ `/ov/burn`** (4 overlaps, mean 38.7 s) — the next oven step is requested while the bucket is still being stored. Modelled as `concurrent_with_previous` for WF_104 and WF_108 (the variants where this pair appears in ≥20% of cases).
- Secondary (below the 20% threshold, modelled sequential): store_empty_bucket→vgr (3), vgr→get_empty_bucket (2), get_empty_bucket→vgr (1), unload→vgr (1), store_empty_bucket→wt (1), wt→get_empty_bucket (1), get_empty_bucket→mm/transport_from_to (1).

---

## 5. Spec written

Sections written to the simulation spec: `window`, `resources` (15 machines, capacity 1), `variants` (9, with per-step resources, early-exit probabilities and the one concurrent pair), `control_policies` (hbw priority / vgr FIFO / open-bursty release / intra-case concurrency), `initial_state` (WIP 0, 3 censored cases excluded), and `assumptions`. `check_spec_against_evidence` reports **no deviations**.

---

## 6. Open questions

1. **Early exits (67% of cases):** Are the 12 mid-process stops genuine scrap/abandonment (e.g. rejected at `/hw/human_review`), or is some of it missing data? The dominant exit right after the human-review gate suggests a quality-rejection branch — should that be modelled as an explicit reject probability at `/hw/human_review`?
2. **Variant mix & routing confidence:** each variant has only 1–2 cases and only 3 complete cases exist. Is the near-uniform mix (≈0.13 each) expected, or should variants be pooled / the mix re-estimated from a larger log?
3. **hbw priority rule:** the learned order `/hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload` fits 97% of decisions. Is this a deliberate dispatching policy (e.g. "finish work before starting new work") that should be kept, or an artefact of the small sample?
4. **Bursty releases:** the two-regime arrival pattern (bursts of ~2.6 cases every ~377 s) — is this a scheduled batch release (e.g. a kanban/batch trigger) that should be modelled explicitly, or just open arrivals with clumping?
5. **hbw idle-wait (64% extraneous):** most hbw waiting happens while the machine is idle (hand-off/transport/release latency). Should this be modelled as a fixed transport/setup delay before each hbw step, or is it captured by the arrival/release process?
