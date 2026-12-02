# Topology & Control-Logic Report — Fischertechnik Lab A

**Phase 2 output.** Source: cleaned event log `work_files/eventlog_cleaned.parquet` (576 rows × 23 cols; 192 activity instances × 3 lifecycle rows; 18 cases; 20 activities; 15 resources). Observation window 2021-07-06 15:08:27.914 → 16:01:31.117 UTC (T ≈ 3183.2 s ≈ 53.1 min). All numbers below are copied verbatim from the deterministic discovery tools (evidence files under `reports/evidence/`).

---

## 1. Resources

15 concrete resources across 9 classes. All capacity 1.

| Resource | Class | Capacity | Activities served |
|---|---|---|---|
| hbw_1 | hbw | 1 | /hbw/get_empty_bucket, /hbw/store |
| hbw_2 | hbw | 1 | /hbw/unload, /hbw/store_empty_bucket |
| vgr_1 | vgr | 1 | /vgr/pick_up_and_transport (all but first transport) |
| vgr_2 | vgr | 1 | /vgr/pick_up_and_transport (first transport; WF_104 cross-line) |
| ov_1 | ov | 1 | /ov/burn, /ov/temper |
| ov_2 | ov | 1 | /ov/burn |
| mm_1 | mm | 1 | /mm/mill, /mm/deburr |
| mm_2 | mm | 1 | /mm/drill, /mm/deburr, /mm/transport_from_to |
| sm_1 | sm | 1 | /sm/sort, /sm/transport |
| sm_2 | sm | 1 | /sm/sort, /sm/transport |
| wt_1 | wt | 1 | /wt/pick_up_and_transport |
| wt_2 | wt | 1 | /wt/pick_up_and_transport |
| pm_1 | pm | 1 | /pm/punch_recesses, /pm/punch_ribbing, /pm/punch_gill |
| dm_2 | dm | 1 | /dm/lower, /dm/cylindrical_drill |
| hw_1 | hw | 1 | /hw/human_review |

**Two-line structure.** Line 1 = {hbw_1, vgr_1, ov_1, mm_1, sm_1, wt_1, pm_1, hw_1}; Line 2 = {hbw_2, vgr_2, ov_2, mm_2, sm_2, wt_2, dm_2}. `hbw_2` is the shared entry (unload) and `hbw_1` the shared exit (store). Role-based VGR assignment: **vgr_2 does the first transport, vgr_1 the rest** (documented exceptions honored: WF_104 step 7 and WF_108 step 9 re-use vgr_2).

---

## 2. Variant routings

9 variants. Variant mix (share of the 15 non-excluded released cases): WF_101/102/103/105/1106/1107 = 0.1333 each; WF_104/108/109 = 0.0667 each.

Every variant follows the same skeleton:
`/hbw/unload (hbw_2) → /vgr (vgr_2) → [bucket swap] → /vgr (vgr_1) → <variant-specific machining> → /vgr (vgr_1) → /hw/human_review (hw_1) → /vgr (vgr_1) → /hbw/get_empty_bucket (hbw_1) → /vgr (vgr_1) → /hbw/store (hbw_1)`.

The **canonical terminal tail** `/hw/human_review → /vgr → /hbw/get_empty_bucket → /vgr → /hbw/store` is present in all 3 complete cases (WF_101_30, WF_102_31, WF_1106_22) and is treated as canonical for every variant (see §4, decision D1).

| Variant | p | n cases | complete | Steps | Variant-specific core (between first /vgr and /hw/human_review) |
|---|---|---|---|---|---|
| WF_101 | 0.1333 | 2 | 1 | 15 | /hbw/store_empty_bucket → /ov/burn → /ov/temper → /mm/mill → /mm/deburr → /sm/sort |
| WF_102 | 0.1333 | 2 | 1 | 13 | /wt → /mm/drill → /sm/transport → /dm/lower → /hbw/store_empty_bucket |
| WF_103 | 0.1333 | 2 | 0 | 16* | /hbw/store_empty_bucket → /ov/burn → /ov/temper → /wt → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_recesses |
| WF_104 | 0.0667 | 1 | 0 | 17* | **cross-line**: /vgr(vgr_2) start → /hbw/store_empty_bucket → /ov/burn → /wt → /mm/mill → /sm/sort → /vgr(vgr_2) → /vgr(vgr_1) → /wt → /mm/deburr → /sm/transport → /pm/punch_gill |
| WF_105 | 0.1333 | 2 | 0 | 13* | /hbw/store_empty_bucket → /ov/burn → /wt → /mm/deburr → /sm/sort |
| WF_108 | 0.0667 | 1 | 0 | 15* | /hbw/store_empty_bucket → /ov/burn → /wt → /mm/drill → /mm/deburr → /sm/sort → /vgr(vgr_2) |
| WF_109 | 0.0667 | 1 | 0 | 16* | /hbw/store_empty_bucket → /ov/burn → /ov/temper → /wt → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_ribbing |
| WF_1106 | 0.1333 | 2 | 1 | 14 | /ov/burn → /wt → /hbw/get_empty_bucket → /mm/transport_from_to → /sm/transport → /dm/cylindrical_drill |
| WF_1107 | 0.1333 | 2 | 0 | 15* | /hbw/store_empty_bucket → /ov/burn → /wt → /mm/drill → /sm/transport → /pm/punch_ribbing |

\* = no complete case; sequence is the longest observed (partial) sequence **plus the canonical terminal tail appended** (decision D1). Lower confidence than the 3 complete variants.

**WF_104 cross-line routing** is intentional (two-stage design, per context): it is the only variant that starts with `/vgr/pick_up_and_transport@vgr_2` (no `/hbw/unload`) and re-uses vgr_2 mid-route before crossing to line-1 resources. Cross-line routing is allowed for WF_104 only.

**Early exits: none modelled** (`early_exit_probability = 0` for all variants). See §4 decision D1.

---

## 3. Censoring summary

From `detect_censoring` (terminal = `/hbw/store`, first = `/hbw/unload`, edge_tol 56.5 s):

- **n_cases = 18, n_complete = 3** (WF_101_30, WF_102_31, WF_1106_22).
- **Right-censored (cut by window end): 3** — WF_104_21, WF_108_18, WF_109_16.
- **Left-censored: 0.** **Initial WIP at window start: 0.**
- **Incomplete-interior (end inside window without terminal): 12** — WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17.
- **Excluded from routing/variant-mix estimation (4):** WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (the 3 right-censored + WF_1107_17, which ends at `/hbw/store_empty_bucket` 175 s before window end). Retained for arrival-rate and service-time estimation.

**Reconciliation (decision D1).** `detect_censoring` reads the 12 incomplete-interior cases as "not window truncation" and would flag them as early exits. The authoritative context explicitly decides otherwise: the warehouse-return terminal sequence is **canonical for every variant** and any absence is **time-window truncation, not optionality**. The data do not contradict this — the 12 cases all terminate cleanly at a *successful* step (e.g. `/hw/human_review`, `/hbw/get_empty_bucket`) with no scrap/failure marker, and the 3 complete cases prove the tail is always present when the log runs long enough. Therefore the missing tail events are absent from the log, not skipped by the case. **Consequence: no early exits are modelled; the canonical tail is appended to the 6 non-complete variants.** This is the single spec deviation from the deterministic evidence and is logged as a justified override (source: context_file).

---

## 4. Control-logic findings

### 4.1 Queue discipline (`test_dispatching_rules`, group_by=resource)
- **hbw: FIFO rejected.** 34 decision points (15 mixed-activity). Agreement: activity_priority **0.971**, case_age 0.824, most_progressed 0.583, FIFO **0.559**, LIFO 0.441. Learned priority order: **`/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`**. Dominant overtake: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (55×). → Model hbw as `simpy.PriorityResource` with this order.
- **vgr: FIFO consistent.** 10 decision points, FIFO agreement **1.0** (activity_priority also 1.0, equivalent). → FIFO.
- All other classes (dm, hw, mm, ov, pm, sm, wt) have ≤1 concurrent request in the window → no observable contention, default FIFO.

### 4.2 Waiting-time causes (`decompose_waiting_times`, n=192)
- Overall mean wait 79.1 s, p90 139.4 s. Share: contention 0.202, prioritization 0.154, **extraneous 0.644**.
- **hbw** is the dominant bottleneck: mean wait 289.0 s, p90 923.6 s; 64% extraneous (resource idle while case waits → hand-off/transport/release delay, not hbw queueing), 18% contention, 18% prioritization. `/hbw/unload` alone: mean wait 609.2 s, p90 1131.3 s.
- **vgr**: mean wait 26.4 s, 46% contention (real FIFO queueing), 54% extraneous.
- All other classes: 100% extraneous, mean wait 2.7–6.8 s (negligible).
- **Interpretation:** the system is not resource-saturated; most waiting is upstream hand-off/transport/release latency concentrated at hbw (entry) and vgr. The 18% hbw prioritization share is consistent with the non-FIFO hbw discipline in §4.1.

### 4.3 Release control (`detect_release_control`)
- **Verdict: open (bursty releases).** 18 releases; max WIP 12, time-avg WIP 7.09 (4.1% of time at max). WIP at release: mean 5.5, median 5.5, range 0–11.
- **No completion trigger:** 0% of releases within 5 s / 30 s of a completion (lift 0.0).
- **Burst/gap structure (two-regime):** 7 bursts (mean size 2.57; values [8,1,1,2,2,3,1]) with burst IAT mean 1.59 s, separated by 6 gaps (mean 377.5 s, median 299.4 s). Gap-to-burst ratio 237.5.
- **Modeling:** open arrival stream with a burst process — do **not** use the mixed mean IAT (134.2 s); use burst IAT (1.59 s) within bursts and gap IAT (377.5 s) between bursts.

### 4.4 Intra-case concurrency (`detect_intra_case_concurrency`)
- **Material:** 0.72 overlapping steps/case (all cases), 1.67 (completed cases); 50% of cases have ≥1 overlap; 6.8% of steps overlap.
- **Dominant pair: `/hbw/store_empty_bucket → /ov/burn`** (4 cases, mean overlap 38.7 s) — the burn oven is called while the bucket is still being stored. Other minor pairs: `/hbw/store_empty_bucket → /vgr` (3×, 35.1 s), `/vgr → /hbw/get_empty_bucket` (2×, 26.5 s).
- **Modeling:** the next step is requested before the previous releases its resource. Modelled as `concurrent_with_previous=true` for the `/hbw/store_empty_bucket → /ov/burn` pair (present in WF_104 and WF_108, the two variants that go store_empty_bucket → burn on line 2). All other pairs sequential.

### 4.5 Failures
8 failure events (7× HTTP 418 precondition, 1× HTTP 401 auth) at completion. Modelled as **retryable**: the operation retries and eventually succeeds; the workpiece continues (no case dropped). This is a parameter/behavioral assumption, not a topology branch.

### 4.6 Sorting ejection position
Modelled as **stochastic, uniform over {1,2,3}** (per context). Parameter-level stochasticity, not a routing branch.

---

## 5. Decisions & assumptions (logged in spec `assumptions`)

- **D1 (justified override, source: context_file):** No early exits; canonical terminal tail appended to the 6 non-complete variants. Overrides `detect_censoring`'s incomplete-interior reading. Data do not contradict (clean successful terminations; tail always present in complete cases).
- **D2:** 4 incomplete cases excluded from routing/variant-mix only (WF_104_21, WF_108_18, WF_109_16, WF_1107_17); retained for arrival/service-time estimation.
- **D3:** WF_104 cross-line routing intentional; allowed for WF_104 only.
- **D4:** Role-based VGR assignment (vgr_2 first, vgr_1 rest), documented exceptions honored.
- **D5:** 8 failures retryable → eventual success.
- **D6:** hbw = activity-priority queue; vgr = FIFO; others FIFO (no observable contention).
- **D7:** Release = open, bursty (burst/gap process, not mixed mean IAT).
- **D8:** Intra-case concurrency for `/hbw/store_empty_bucket → /ov/burn`.
- **D9:** All resources capacity 1.
- **D10:** Sorting ejection position uniform {1,2,3}.
- **D11:** Variant mix from 15 non-excluded cases; 6 non-complete variants are lower-confidence (partial sequence + canonical tail).

---

## 6. Open questions

None are unresolvable from the data — all findings above are either directly evidenced or decided by the authoritative context and logged. Two items are flagged for downstream (Phase 3) attention rather than blocking this phase:

1. **Per-variant routing confidence:** only 3 of 18 cases are complete, so the 6 non-complete variants' routings rest on a single partial case each plus the canonical tail. If a longer observation window is available, re-run `discover_variant_routings` to confirm the variant-specific cores (especially WF_104's cross-line core and WF_1106's unusual `/hbw/get_empty_bucket` mid-route).
2. **hbw priority order robustness:** the learned hbw priority (`/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`) is driven largely by the 55× `store_empty_bucket`-over-`unload` overtake. Confirm in Phase 3 that this ordering reproduces the observed hbw wait distribution (p90 923.6 s).
