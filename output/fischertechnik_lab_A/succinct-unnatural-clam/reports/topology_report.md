# Topology Report — Fischertechnik Lab A

## 1. Dataset Overview

| Property | Value |
|----------|-------|
| Source | `eventlog.parquet` |
| Rows | 576 (lifecycle layout: scheduled/start/complete) |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Observation window | 2021-07-06 15:08:27 → 16:01:31 (~53 min, 3183 s) |
| Success rate | 184/192 (95.8%) |
| Failures | 8 (418: precondition not met, 401: not authorised) |

## 2. Observation Window & Censoring

| Metric | Value |
|--------|-------|
| Window start (t₀) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3183.2 s (~53 min) |
| Inferred first activity | `/hbw/unload` |
| Inferred terminal activity | `/hbw/store` |
| Complete cases | 3 / 18 |
| Right-censored (cut by window end) | 3: `WF_104_21`, `WF_108_18`, `WF_109_16` |
| Left-censored | 0 |
| Incomplete interior (early exits) | 12 cases |
| Initial WIP at window start | 0 |

**Key finding:** Only 3/18 cases reach `/hbw/store` (completion). 12 cases stop mid-process well inside the window — these are **early exits** (scrap/abandonment after quality review or other conditions), not window truncation. 3 cases are right-censored by the window end and excluded from routing estimation.

**⚠️ Low confidence warning:** With only 3 complete cases, per-variant routing estimates for incomplete variants are based on longest observed partial sequences and should be treated as low confidence.

## 3. Resource Topology

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Capacity | Shop Floor | Role |
|----------|-------|----------|------------|------|
| `hbw_1` | hbw | 1 | 1 | Bucket handling (late-stage) |
| `hbw_2` | hbw | 1 | 2 | Bucket handling (early-stage) |
| `vgr_1` | vgr | 1 | 1 | Transport robot (late-stage) |
| `vgr_2` | vgr | 1 | 2 | Transport robot (early-stage) |
| `ov_1` | ov | 1 | 1 | Oven (burn/temper) |
| `ov_2` | ov | 1 | 2 | Oven (burn) |
| `mm_1` | mm | 1 | 1 | Milling machine (late-stage) |
| `mm_2` | mm | 1 | 2 | Milling/drilling machine |
| `sm_1` | sm | 1 | 1 | Sorting/transport machine |
| `sm_2` | sm | 1 | 2 | Sorting/transport machine |
| `wt_1` | wt | 1 | 1 | Water treatment |
| `wt_2` | wt | 1 | 2 | Water treatment |
| `pm_1` | pm | 1 | 1 | Punching machine |
| `dm_2` | dm | 1 | 2 | Drilling machine |
| `hw_1` | hw | 1 | 1 | Human workstation (review) |

**Shop floor partitioning:** Resources with suffix `_2` handle early processing (unload, initial transport, first machining). Resources with suffix `_1` handle later processing (final transport, review, storage). The human workstation (`hw_1`) exists only on shop floor 1.

## 4. Variant Routing

9 product variants, each with a distinct activity sequence. All variants share a common pattern:

1. **Entry:** `/hbw/unload` (except WF_104 which enters via `/vgr/pick_up_and_transport`)
2. **Early transport:** `/vgr/pick_up_and_transport` (vgr_2)
3. **Processing:** Variant-specific machining (burn, temper, mill, drill, punch, sort, etc.)
4. **Quality gate:** `/hw/human_review` (hw_1)
5. **Exit:** `/hbw/store` (complete) or early exit after review

### Variant Summary

| Variant | Cases | Share | Steps | Completed | Early Exit Prob. | Early Exit After |
|---------|-------|-------|-------|-----------|------------------|------------------|
| WF_101 | 2 | 13.3% | 15 | 1 | 50% | /hw/human_review (step 12) |
| WF_102 | 2 | 13.3% | 13 | 1 | 50% | /hw/human_review (step 10) |
| WF_103 | 2 | 13.3% | 14 | 0 | 100% | /vgr (step 13), /hbw/get_empty_bucket (step 14) |
| WF_104 | 1 | 6.7% | 15 | 0 | 100% | /vgr (step 15) |
| WF_105 | 2 | 13.3% | 12 | 0 | 100% | /vgr (step 9), /hw/human_review (step 12) |
| WF_108 | 1 | 6.7% | 13 | 0 | 100% | /hbw/get_empty_bucket (step 13) |
| WF_109 | 1 | 6.7% | 14 | 0 | 100% | /hbw/get_empty_bucket (step 14) |
| WF_1106 | 2 | 13.3% | 14 | 1 | 50% | /vgr (step 9) |
| WF_1107 | 2 | 13.3% | 13 | 0 | 100% | /hbw/store_empty_bucket (step 3), /hbw/get_empty_bucket (step 13) |

### Detailed Routing (Complete Variants Only)

**WF_101** (15 steps, complete):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /mm/mill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```

**WF_102** (13 steps, complete):
```
/hbw/unload → /vgr/pick_up_and_transport → /wt/pick_up_and_transport → /mm/drill
→ /sm/transport → /dm/lower → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```

**WF_1106** (14 steps, complete):
```
/hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport
→ /hbw/get_empty_bucket → /mm/transport_from_to → /sm/transport → /dm/cylindrical_drill
→ /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```

### Early Exit Pattern

Early exits cluster around `/hw/human_review` — suggesting a **quality gate** where cases that fail review are scrapped/abandoned rather than stored. This is consistent with the manufacturing context: defective parts are removed from the flow after human inspection.

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Decision Points | Best Rule | Agreement | FIFO Rejected? |
|---------------|-----------------|-----------|-----------|----------------|
| **hbw** | 34 | activity_priority | 97.1% | **Yes** (FIFO: 55.9%) |
| **vgr** | 10 | FIFO | 100% | No |
| Other classes | — | FIFO (default) | — | No contention |

**hbw priority order** (highest → lowest):
1. `/hbw/store` — completed workpieces stored first
2. `/hbw/store_empty_bucket` — empty buckets returned
3. `/hbw/get_empty_bucket` — fetch empty buckets
4. `/hbw/unload` — new workpieces loaded last

This priority ensures that outgoing completed workpieces are cleared before accepting new ones, preventing bottlenecks at the bucket handling station.

### 5.2 Waiting Time Decomposition

| Resource Class | Steps | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|-------|---------------|------------|----------------|------------|
| hbw | 46 | 289.0 | 18.1% | 17.6% | **64.3%** |
| vgr | 55 | 26.4 | 45.6% | 0% | 54.4% |
| mm | 21 | 6.2 | 0% | 0% | 100% |
| ov | 18 | 6.2 | 0% | 0% | 100% |
| wt | 14 | 5.5 | 0% | 0% | 100% |
| hw | 14 | 3.9 | 0% | 0% | 100% |
| sm | 15 | 2.7 | 0% | 0% | 100% |
| pm | 5 | 3.2 | 0% | 0% | 100% |
| dm | 4 | 4.1 | 0% | 0% | 100% |

**Key findings:**
- **hbw:** 64% of waiting is extraneous (resource idle while case waits) — delays are caused by hand-off/transport, not resource contention. 17.6% prioritization share confirms non-FIFO queue discipline.
- **vgr:** 45.6% contention (actual queueing), 54.4% extraneous. FIFO-consistent.
- **All other resources:** 100% extraneous waiting — no contention, delays are purely transport/hand-off related.

### 5.3 Release Control

| Metric | Value |
|--------|-------|
| Verdict | **Open (bursty releases)** |
| Total releases | 18 |
| Max WIP | 12 |
| Time-averaged WIP | 7.09 |
| WIP at release (mean ± std) | 5.5 ± 3.0 |
| Completion-triggered | 0% (no lift over chance) |

**Burst pattern:**
- 7 bursts, mean size 2.57 (range: 1–8)
- Gap between bursts: mean 377.5 s (range: 93–800 s)
- Spacing within bursts: mean 1.6 s (range: 0.5–5.5 s)

New cases are released in bursts (likely batch production orders), not triggered by completions. Model with a burst/gap arrival process.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|--------|-------|
| Cases with overlap | 50% (9/18) |
| Steps with overlap | 6.8% |
| Overlapping steps per completed case | 1.67 |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|-------------------|---------------|-------|------------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 3 | 35.1 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 2 | 26.5 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 1 | 27.4 |
| `/hbw/get_empty_bucket` | `/mm/transport_from_to` | 1 | 31.2 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 1 | 30.1 |

**Interpretation:** The next step is requested before the previous one fully releases its resource. The dominant pattern is `/hbw/store_empty_bucket` overlapping with downstream activities — the bucket is being stored while the next processing step is already being prepared. Model these as concurrent steps in the simulation.

**Modelled concurrent pairs:**
- `/hbw/store_empty_bucket` || `/ov/burn`
- `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`

## 6. Failure Handling

8 failures observed (4.2% of instances):
- **418 (precondition not met):** Resource not ready or prerequisites unmet
- **401 (not authorised):** Permission/access issue

Failed operations are retried as new activity instances of the same case (different `identifier:id`). The routing sequences above include only successful completions; retries appear as additional instances of the same activity type.

## 7. Spec Sections Written

The following sections have been written to `simulation_spec.yaml`:

| Section | Description |
|---------|-------------|
| `window` | t₀, horizon, terminal/first activities |
| `resources` | 15 resources, 9 classes, all capacity 1 |
| `variants` | 9 variants with routing, resources, early exits, concurrency |
| `control_policies` | hbw priority queue, vgr FIFO, bursty release, intra-case concurrency |
| `initial_state` | WIP=0, 3 right-censored cases excluded |
| `assumptions` | 12 modelling assumptions documented |

## 8. Deviations from Evidence

None. The spec is fully consistent with discovery tool evidence (`check_spec_against_evidence` returned 0 deviations).

## 9. Confidence Notes

- **High confidence:** Resource topology (15 machines, 9 classes), queue disciplines (hbw priority, vgr FIFO), release pattern (bursty), intra-case concurrency pairs.
- **Medium confidence:** Variant routing for complete variants (WF_101, WF_102, WF_1106), early exit probabilities for variants with ≥2 cases.
- **Low confidence:** Variant routing for incomplete variants (WF_103, WF_104, WF_105, WF_108, WF_109, WF_1107) — based on longest observed partial sequences with 0 complete cases. The true routing may include additional steps after the observed endpoint.
