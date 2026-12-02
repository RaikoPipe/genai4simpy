# Topology Report — Fischertechnik Lab A

**Generated from:** `work_files/eventlog_cleaned.parquet` (576 rows × 20 cols, 192 activity instances, 18 cases)
**Observation window:** 2021-07-06 15:08:27 → 16:00:49 UTC (~53.7 min, 3183.2 s)

---

## 1 Resource Inventory

| Resource | Class | Capacity | Description | Activities Served |
|----------|-------|----------|-------------|-------------------|
| `hbw_1` | hbw | 1 | High-Bay Warehouse 1 (finished goods) | /hbw/get_empty_bucket, /hbw/store |
| `hbw_2` | hbw | 1 | High-Bay Warehouse 2 (raw materials) | /hbw/unload, /hbw/store_empty_bucket |
| `vgr_1` | vgr | 1 | VGR 1 (primary transporter) | /vgr/pick_up_and_transport (post-first transport) |
| `vgr_2` | vgr | 1 | VGR 2 (initial transporter) | /vgr/pick_up_and_transport (first transport) |
| `ov_1` | ov | 1 | Oven 1 (Line 1) | /ov/burn, /ov/temper |
| `ov_2` | ov | 1 | Oven 2 (Line 2) | /ov/burn |
| `mm_1` | mm | 1 | Milling Machine 1 (Line 1) | /mm/mill, /mm/deburr |
| `mm_2` | mm | 1 | Milling Machine 2 (Line 2) | /mm/drill, /mm/deburr, /mm/transport_from_to |
| `sm_1` | sm | 1 | Sorting Machine 1 (Line 1) | /sm/sort, /sm/transport |
| `sm_2` | sm | 1 | Sorting Machine 2 (Line 2) | /sm/sort, /sm/transport |
| `pm_1` | pm | 1 | Punching Machine 1 (Line 1) | /pm/punch_recesses, /pm/punch_gill, /pm/punch_ribbing |
| `dm_2` | dm | 1 | Drilling Machine 2 (Line 2) | /dm/lower, /dm/cylindrical_drill |
| `wt_1` | wt | 1 | Water Tank 1 (Line 1) | /wt/pick_up_and_transport |
| `wt_2` | wt | 1 | Water Tank 2 (Line 2) | /wt/pick_up_and_transport |
| `hw_1` | hw | 1 | Human Workstation 1 | /hw/human_review |

**Total:** 15 resources across 9 resource classes. All single-capacity.

### Resource Class Summary

| Class | Count | Role |
|-------|-------|------|
| hbw | 2 | Warehousing (raw materials + finished goods) |
| vgr | 2 | Automated guided vehicles (transport) |
| ov | 2 | Ovens (burning, tempering) |
| mm | 2 | Milling machines (milling, drilling, deburring) |
| sm | 2 | Sorting machines (sorting, transporting) |
| pm | 1 | Punching machine (punching operations) |
| dm | 1 | Drilling machine (lowering, cylindrical drilling) |
| wt | 2 | Water tanks (cooling/transport) |
| hw | 1 | Human workstation (quality review) |

---

## 2 Variant Routing

**9 variants** identified, each with probability **1/9 ≈ 0.1111**. All variants follow a canonical structure:

1. **Entry:** Raw material retrieval from `hbw_2` (except WF_104 which starts mid-process)
2. **Processing:** Variant-specific sequence of machining operations
3. **Exit:** Canonical warehouse-return via `hbw_1` (`/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`)

### Variant Routing Table

| Variant | Steps | Line | Key Activities | Special Features |
|---------|-------|------|----------------|------------------|
| **WF_101** | 15 | Line 1 | burn → temper → mill → deburr → sort → review | Complete case observed |
| **WF_102** | 13 | Line 2 | wt → drill → transport → lower → review | Complete case observed |
| **WF_103** | 16 | Line 1 | burn → temper → wt → mill → deburr → transport → punch_recesses → review | — |
| **WF_104** | 17 | Cross-line | burn(L2) → wt(L2) → mill(L2) → sort(L2) → cross to L1 → wt(L1) → deburr(L1) → transport → punch_gill → review | Two-stage design, intra-case concurrency at /ov/burn |
| **WF_105** | 13 | Line 1 | burn → wt → deburr → sort → review | — |
| **WF_108** | 15 | Line 2 | burn(L2) → wt(L2) → drill(L2) → deburr(L2) → sort(L2) → review | Intra-case concurrency at /ov/burn |
| **WF_109** | 16 | Line 1 | burn → temper → wt → mill → deburr → transport → punch_ribbing → review | — |
| **WF_1106** | 14 | Line 2 | burn(L2) → wt(L2) → transport(L2) → cylindrical_drill(L2) → review | Complete case observed |
| **WF_1107** | 15 | Line 1 | burn → wt → drill → transport → punch_ribbing → review | — |

### Detailed Routing Sequences

#### WF_101 (Line 1 — Complete)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport
→ ov_1/burn → ov_1/temper → mm_1/mill → mm_1/deburr → sm_1/sort
→ vgr_1/transport → hw_1/human_review → vgr_1/transport
→ hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_102 (Line 2 — Complete)
```
hbw_2/unload → vgr_2/transport → wt_2/transport → mm_2/drill → sm_2/transport
→ dm_2/lower → hbw_2/store_empty_bucket → vgr_1/transport
→ hw_1/human_review → vgr_1/transport
→ hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_103 (Line 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport
→ ov_1/burn → ov_1/temper → wt_1/transport → mm_1/mill → mm_1/deburr
→ sm_1/transport → pm_1/punch_recesses → vgr_1/transport
→ hw_1/human_review → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_104 (Cross-line — Two-stage design)
```
vgr_2/transport → hbw_2/store_empty_bucket → ov_2/burn [concurrent]
→ wt_2/transport → mm_2/mill → sm_2/sort → vgr_2/transport → vgr_1/transport
→ wt_1/transport → mm_1/deburr → sm_1/transport → pm_1/punch_gill
→ vgr_1/transport → hw_1/human_review
→ hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_105 (Line 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport
→ ov_1/burn → wt_1/transport → mm_1/deburr → sm_1/sort
→ vgr_1/transport → hw_1/human_review
→ hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_108 (Line 2)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → ov_2/burn [concurrent]
→ wt_2/transport → mm_2/drill → mm_2/deburr → sm_2/sort
→ vgr_2/transport → vgr_1/transport → hw_1/human_review
→ vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_109 (Line 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport
→ ov_1/burn → ov_1/temper → wt_1/transport → mm_1/mill → mm_1/deburr
→ sm_1/transport → pm_1/punch_ribbing → vgr_1/transport
→ hw_1/human_review → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_1106 (Line 2 — Complete)
```
hbw_2/unload → vgr_2/transport → ov_2/burn → wt_2/transport
→ hbw_1/get_empty_bucket → mm_2/transport_from_to → sm_2/transport → dm_2/cylindrical_drill
→ vgr_1/transport → hw_1/human_review → vgr_1/transport
→ hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_1107 (Line 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport
→ ov_1/burn → wt_1/transport → mm_1/drill → sm_1/transport → pm_1/punch_ribbing
→ vgr_1/transport → hw_1/human_review → vgr_1/transport
→ hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

---

## 3 Censoring and Data Quality

### Window Edge Effects

| Category | Count | Cases |
|----------|-------|-------|
| **Complete** (full lifecycle) | 3 | WF_101_31, WF_102_32, WF_1106_21 |
| **Right-censored** (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| **Incomplete interior** (stopped mid-process) | 12 | All remaining cases |
| **Left-censored** (started before window) | 0 | — |

### Key Findings

- **Only 3/18 cases are complete** in the observation window.
- **12 cases end inside the window** without reaching `/hbw/store`. Per user context, the warehouse-return sequence (`/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`) is canonical for every variant. Absence is attributed to **time-window truncation**, not process optionality.
- **3 right-censored cases** (WF_104_21, WF_108_18, WF_109_16) are excluded from routing inference.
- **Initial WIP at window start: 0** — no cases were in progress when observation began.

### Failure Events

- **8/192 activity instances (4.2%)** failed (HTTP 418 precondition / 401 auth error).
- Per user context: failures are **retryable** — the operation retries and eventually succeeds; the workpiece continues through the process.
- These are NOT early exits or scrap events.

---

## 4 Control Logic

### 4.1 Queue Disciplines

| Resource Class | Discipline | Evidence |
|---------------|------------|----------|
| **hbw** | **Activity Priority** | FIFO agreement: 55.9% (rejected). Activity priority: 97.1% (best). Priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| **vgr** | **FIFO** | FIFO agreement: 100% over 10 decision points |
| All others | FIFO (default) | No contention observed (0 decision points with multiple waiting steps) |

#### HBW Priority Queue Details
- 34 decision points at HBW resources, 15 with mixed activities waiting.
- Top overtaking pattern: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (55 occurrences).
- `/hbw/store` chosen over waiting `/hbw/get_empty_bucket` (1 occurrence).
- **Modeling:** Use `simpy.PriorityResource` for hbw class with priority order: store(1) > store_empty_bucket(2) > get_empty_bucket(3) > unload(4).

### 4.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------------|------------|----------------|------------|
| hbw | 289.0 | 19.1% | 18.1% | **62.8%** |
| vgr | 26.4 | **51.6%** | 0.0% | 48.4% |
| mm | 6.2 | 0.0% | 0.0% | 100.0% |
| ov | 6.2 | 0.0% | 0.0% | 100.0% |
| wt | 5.5 | 0.0% | 0.0% | 100.0% |
| sm | 2.7 | 0.0% | 0.0% | 100.0% |
| hw | 3.9 | 0.0% | 0.0% | 100.0% |
| dm | 4.1 | 0.0% | 0.0% | 100.0% |
| pm | 3.2 | 0.0% | 0.0% | 100.0% |

**Key findings:**
- **HBW:** 63% of waiting is "extraneous" — the resource is idle while cases wait. This delay is caused by hand-off/transport/release control, not resource contention.
- **VGR:** 52% contention (resource busy with earlier cases), 48% extraneous. VGR is the primary bottleneck resource.
- **All other resources:** 100% extraneous waiting — delays are purely hand-off/transport related, not resource contention.

### 4.3 Release Control

| Metric | Value |
|--------|-------|
| Verdict | **Open (bursty releases)** |
| Max WIP | 12 |
| Time-averaged WIP | 7.1 |
| Mean WIP at release | 5.5 (std: 3.0) |
| Burst size (mean) | 2.57 (range: 1–8) |
| Burst IAT (mean) | 1.59 s |
| Gap IAT (mean) | 377.46 s |
| Completion-triggered | 0% (no lift over chance) |

**Interpretation:** Arrivals come in bursts (7 bursts observed), with short inter-arrival times within bursts (~1.6 s) and long gaps between bursts (~377 s). No evidence of completion-triggered release or WIP cap control. Model as an open arrival stream with burst/gap structure.

### 4.4 Intra-Case Concurrency

| Metric | Value |
|--------|-------|
| Cases with overlap | 50% (9/18) |
| Steps with overlap | 6.8% (13/192) |
| Overlapping steps per completed case | 1.67 |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|-------------------|---------------|-------|------------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 4 | 39.8 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 3 | 35.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 2 | 30.5 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 1 | 28.2 |
| `/hbw/get_empty_bucket` | `/mm/transport_from_to` | 1 | 34.4 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 1 | 31.3 |

**Modeling decision:** The dominant overlap is `/hbw/store_empty_bucket` → `/ov/burn` (4 cases, 39.8s mean overlap). This is physically plausible: the oven is requested while the warehouse is still storing the empty bucket. Modeled as `concurrent_with_previous: true` for `/ov/burn` in variants WF_104 and WF_108.

---

## 5 VGR Assignment Pattern

| Transport Position | VGR Used | Variants |
|-------------------|----------|----------|
| First transport | `vgr_2` | All variants (role-based) |
| Subsequent transports | `vgr_1` | All variants (role-based) |
| Cross-line handoff (WF_104, WF_108) | `vgr_2` then `vgr_1` | Line 2 → Line 1 transition |

**Rule:** `vgr_2` performs the first transport from raw materials. `vgr_1` handles all subsequent transports. For cross-line variants (WF_104, WF_108), `vgr_2` may perform additional transports on Line 2 before handing off to `vgr_1`.

---

## 6 Activities Inventory (20 unique)

| Activity | Resource Class | Description |
|----------|---------------|-------------|
| `/hbw/unload` | hbw | Unload raw material from warehouse |
| `/hbw/store_empty_bucket` | hbw | Store empty bucket in warehouse |
| `/hbw/get_empty_bucket` | hbw | Retrieve empty bucket from warehouse |
| `/hbw/store` | hbw | Store finished product in warehouse |
| `/vgr/pick_up_and_transport` | vgr | VGR transport between stations |
| `/ov/burn` | ov | Oven burning operation |
| `/ov/temper` | ov | Oven tempering operation |
| `/mm/mill` | mm | Milling operation |
| `/mm/drill` | mm | Drilling operation |
| `/mm/deburr` | mm | Deburring operation |
| `/mm/transport_from_to` | mm | Mill transport operation |
| `/sm/sort` | sm | Sorting machine sorting |
| `/sm/transport` | sm | Sorting machine transport |
| `/pm/punch_recesses` | pm | Punch recesses |
| `/pm/punch_gill` | pm | Punch gill |
| `/pm/punch_ribbing` | pm | Punch ribbing |
| `/dm/lower` | dm | Lower operation |
| `/dm/cylindrical_drill` | dm | Cylindrical drilling |
| `/wt/pick_up_and_transport` | wt | Water tank transport |
| `/hw/human_review` | hw | Human quality review |

---

## 7 Spec Sections Written

| Section | File | Status |
|---------|------|--------|
| `window` | simulation_spec.json | Written (t0, horizon, terminal/first activity) |
| `resources` | simulation_spec.json | Written (15 resources, 9 classes) |
| `variants` | simulation_spec.json | Written (9 variants, canonical endings) |
| `control_policies` | simulation_spec.json | Written (priority queues, FIFO, bursty release, concurrency) |
| `initial_state` | simulation_spec.json | Written (WIP=0, 3 excluded cases) |
| `assumptions` | simulation_spec.json | Written (11 assumptions) |

---

## 8 Deviations from Raw Evidence

The following spec decisions deviate from the raw tool evidence but are justified by user context:

| Deviation | Evidence | Spec Decision | Justification |
|-----------|----------|---------------|---------------|
| Early exit probability = 0 for all variants | 12/18 cases end mid-process | No early exits modeled | Warehouse-return sequence is canonical; absence is window truncation |
| Canonical ending added to 6 variants | Only 3 variants have complete endings in data | All 9 variants end with `/hbw/store` | User context: warehouse-return is canonical for every variant |
| WF_104 starts without `/hbw/unload` | Observed data starts at `/vgr/pick_up_and_transport` | Preserved as-is | WF_104 is a two-stage cross-line design; first stage may start mid-process |
| Intra-case concurrency at `/ov/burn` | Overlap observed in 4 cases (39.8s mean) | `concurrent_with_previous: true` for WF_104, WF_108 | Physically plausible: oven requested while warehouse still storing bucket |

---

## 9 Open Questions / Notes

1. **Low completeness:** Only 3/18 cases are complete. Routing for 6 variants is inferred from partial sequences + canonical ending. Validate with additional data if available.
2. **WF_104 missing first activity:** The single WF_104 case starts at `/vgr/pick_up_and_transport` rather than `/hbw/unload`. This may be intentional (two-stage design) or data artifact.
3. **Sorting ejection position:** Stochastic parameter (uniform over {1,2,3}) per user context. Not directly observable in routing but affects downstream resource assignment.
4. **Bursty arrivals:** The gap IAT (377s) is much larger than burst IAT (1.6s). Consider whether this reflects real production batching or data collection artifacts.
