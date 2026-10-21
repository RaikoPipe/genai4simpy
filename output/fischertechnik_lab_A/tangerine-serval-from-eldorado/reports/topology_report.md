# Topology Report — Fischertechnik Lab Manufacturing System

## 1. System Overview

| Attribute | Value |
|-----------|-------|
| Observation window | 2021-07-06 15:08:27 → 15:61:51 UTC (~53 min, 3183 s) |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Success rate | 95.8% (184/192) |
| Failure count | 8 (HTTP 418/401, modeled as retryable) |
| Terminal activity | `/hbw/store` |
| First activity | `/hbw/unload` |

The system is a two-line laser cutting and post-processing lab with automated guided vehicles (VGRs), high-bay warehouses (HBWs), and shared finishing resources. Workpieces follow variant-specific routings through burning, milling, drilling, sorting, punching, and human review before final storage.

---

## 2. System Resources

### 2.1 Resource Inventory

| Resource | Class | Capacity | Role |
|----------|-------|----------|------|
| `ov_1` | ov | 1 | Laser cutter (line 1) — burning |
| `ov_2` | ov | 1 | Laser cutter (line 2) — burning |
| `mm_1` | mm | 1 | Milling machine (line 1) — milling, deburring, drilling |
| `mm_2` | mm | 1 | Milling machine (line 2) — milling, deburring, drilling |
| `sm_1` | sm | 1 | Sorting/transport machine (line 1) |
| `sm_2` | sm | 1 | Sorting/transport machine (line 2) |
| `pm_1` | pm | 1 | Punching machine — recesses, gill, ribbing |
| `wt_1` | wt | 1 | Workpiece transporter (line 1) |
| `wt_2` | wt | 1 | Workpiece transporter (line 2) |
| `dm_2` | dm | 1 | Drilling machine — lowering, cylindrical drilling |
| `hw_1` | hw | 1 | Human workstation — quality review |
| `vgr_1` | vgr | 1 | Automated guided vehicle (line 1, general transport) |
| `vgr_2` | vgr | 1 | Automated guided vehicle (line 2, initial pickup) |
| `hbw_1` | hbw | 1 | High-bay warehouse (line 1) — final storage, empty bucket retrieval |
| `hbw_2` | hbw | 2 | High-bay warehouse (line 2) — raw material unloading, empty bucket storage |

### 2.2 Resource Classes

| Class | Count | Description |
|-------|-------|-------------|
| `ov` | 2 | Laser cutters (burning) |
| `mm` | 2 | Milling machines (multi-purpose: mill, deburr, drill, transport) |
| `sm` | 2 | Sorting/transport machines |
| `pm` | 1 | Punching machine (shared across lines) |
| `wt` | 2 | Workpiece transporters |
| `dm` | 1 | Drilling machine |
| `hw` | 1 | Human workstation (shared bottleneck) |
| `vgr` | 2 | Automated guided vehicles |
| `hbw` | 2 | High-bay warehouses |

### 2.3 Shared Resources

- **`pm_1`** (punching machine): Single shared resource used by WF_103, WF_104, and WF_1107 for different punching operations (recesses, gill, ribbing).
- **`hw_1`** (human workstation): Universal quality review station used by ALL variants. This is a shared bottleneck.
- **`hbw_1`** (warehouse line 1): Final storage destination for all variants.
- **`hbw_2`** (warehouse line 2): Raw material source for all variants.

---

## 3. Variant Routing

### 3.1 Variant Mix

All 9 variants have equal probability (1/9 ≈ 11.11%) based on 2 cases per variant in the observation window.

| Variant | Probability | Steps | Primary Line | Special Features |
|---------|-------------|-------|-------------|------------------|
| WF_101 | 11.11% | 15 | Line 1 | Burn → temper → mill → deburr → sort → review |
| WF_102 | 11.11% | 13 | Line 2 → 1 | Drill (mm_2), dm_2 lowering, no burn |
| WF_103 | 11.11% | 16 | Line 1 | Burn → temper → mill → deburr → punch recesses |
| WF_104 | 11.11% | 18 | Cross-line | Two-stage: line 2 → line 1 hand-off |
| WF_105 | 11.11% | 13 | Line 1 | Burn → deburr → sort (shortest line 1 flow) |
| WF_108 | 11.11% | 15 | Line 2 → 1 | Burn (ov_2), drill (mm_2), cross-line to review |
| WF_109 | 11.11% | 16 | Line 1 | Burn → temper → mill → deburr → punch ribbing |
| WF_1106 | 11.11% | 14 | Line 2 → 1 | Burn (ov_2), cylindrical drill (dm_2), no bucket ops |
| WF_1107 | 11.11% | 15 | Line 1 | Burn → drill → punch ribbing |

### 3.2 Detailed Process Flows

#### WF_101 — Standard Line 1 Processing (15 steps)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [vgr_1/transport || concurrent] → ov_1/burn → ov_1/temper
  → mm_1/mill → mm_1/deburr → sm_1/sort
  → vgr_1/transport → hw_1/human_review
  → vgr_1/transport → [hbw_1/get_empty_bucket || concurrent]
  → vgr_1/transport → hbw_1/store
```

#### WF_102 — Drill & Lower (13 steps)
```
hbw_2/unload → vgr_2/transport → wt_2/transport → mm_2/drill
  → sm_2/transport → dm_2/lower → hbw_2/store_empty_bucket
  → [vgr_1/transport || concurrent] → hw_1/human_review
  → vgr_1/transport → [hbw_1/get_empty_bucket || concurrent]
  → vgr_1/transport → hbw_1/store
```

#### WF_103 — Burn, Temper, Mill & Punch Recesses (16 steps)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [vgr_1/transport || concurrent] → ov_1/burn → ov_1/temper
  → wt_1/transport → mm_1/mill → mm_1/deburr
  → sm_1/transport → pm_1/punch_recesses
  → vgr_1/transport → hw_1/human_review
  → vgr_1/transport → hbw_1/get_empty_bucket
  → vgr_1/transport → hbw_1/store
```

#### WF_104 — Cross-Line Two-Stage Processing (18 steps)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [ov_2/burn || concurrent] → wt_2/transport → mm_2/mill
  → sm_2/sort → vgr_2/transport → vgr_1/transport (hand-off)
  → wt_1/transport → mm_1/deburr → sm_1/transport
  → pm_1/punch_gill → vgr_1/transport → hw_1/human_review
  → vgr_1/transport → hbw_1/get_empty_bucket
  → vgr_1/transport → hbw_1/store
```
**Key feature:** First half processes on line 2 resources (ov_2, wt_2, mm_2, sm_2), then transfers via dual VGR hand-off (vgr_2 → vgr_1) to line 1 resources (mm_1, sm_1, pm_1). This is the only variant with explicit cross-line routing.

#### WF_105 — Short Line 1 Flow (13 steps)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [vgr_1/transport || concurrent] → ov_1/burn
  → wt_1/transport → mm_1/deburr → sm_1/sort
  → vgr_1/transport → hw_1/human_review
  → vgr_1/transport → hbw_1/get_empty_bucket
  → vgr_1/transport → hbw_1/store
```

#### WF_108 — Line 2 Burn & Drill with Cross-Line (15 steps)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [ov_2/burn || concurrent] → wt_2/transport → mm_2/drill
  → mm_2/deburr → sm_2/sort → vgr_2/transport → vgr_1/transport
  → hw_1/human_review → vgr_1/transport
  → [hbw_1/get_empty_bucket || concurrent]
  → vgr_1/transport → hbw_1/store
```

#### WF_109 — Burn, Temper, Mill & Punch Ribbing (16 steps)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [vgr_1/transport || concurrent] → ov_1/burn → ov_1/temper
  → wt_1/transport → mm_1/mill → mm_1/deburr
  → sm_1/transport → pm_1/punch_ribbing
  → vgr_1/transport → hw_1/human_review
  → vgr_1/transport → hbw_1/get_empty_bucket
  → vgr_1/transport → hbw_1/store
```

#### WF_1106 — Burn & Cylindrical Drill (14 steps)
```
hbw_2/unload → vgr_2/transport → ov_2/burn
  → wt_2/transport → hbw_1/get_empty_bucket
  → mm_2/transport_from_to → sm_2/transport → dm_2/cylindrical_drill
  → vgr_1/transport → hw_1/human_review
  → vgr_1/transport → [hbw_1/get_empty_bucket || concurrent]
  → vgr_1/transport → hbw_1/store
```
**Note:** Skips `hbw_2/store_empty_bucket` after initial unload; uses `mm_2/transport_from_to` instead of standard milling activities.

#### WF_1107 — Burn, Drill & Punch Ribbing (15 steps)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [vgr_1/transport || concurrent] → ov_1/burn
  → wt_1/transport → mm_1/drill → sm_1/transport
  → pm_1/punch_ribbing → vgr_1/transport → hw_1/human_review
  → vgr_1/transport → [hbw_1/get_empty_bucket || concurrent]
  → vgr_1/transport → hbw_1/store
```

### 3.3 Common Structural Patterns

All variants share:
1. **Ingress:** `hbw_2/unload` → `vgr_2/transport` (raw material pickup)
2. **Processing:** Variant-specific sequence of burning, milling, drilling, sorting, punching
3. **Quality gate:** `hw_1/human_review` (universal, shared bottleneck)
4. **Egress:** `hbw_1/get_empty_bucket` → `vgr_1/transport` → `hbw_1/store` (final storage)

---

## 4. Early Exits and Truncation Handling

### 4.1 Censoring Analysis

| Category | Count | Cases |
|----------|-------|-------|
| Complete cases | 14 | — |
| Left-censored (started before window) | 0 | — |
| Right-censored (cut by window end) | 4 | WF_104_21, WF_108_18, WF_109_16, WF_1107_17 |
| Early exits (mid-process scrap) | 0 | — |

### 4.2 Truncation Handling

- **4 incomplete cases** are excluded from routing inference only. They are retained for arrival/service time estimation.
- The terminal warehouse-return sequence (`hbw_1/get_empty_bucket` → `vgr_1/transport` → `hbw_1/store`) is canonical for every variant. Its absence in the 4 censored cases is attributed to window truncation, not process optionality.
- **No early exits** (scrap/abandonment) were detected in the data. All complete cases reach `/hbw/store`.

### 4.3 Excluded Cases

| Case ID | Variant | Last Observed Activity | Reason |
|---------|---------|----------------------|--------|
| WF_104_21 | WF_104 | — | Right-censored (window end) |
| WF_108_18 | WF_108 | — | Right-censored (window end) |
| WF_109_16 | WF_109 | — | Right-censored (window end) |
| WF_1107_17 | WF_1107 | — | Right-censored (window end) |

---

## 5. Queue Disciplines

### 5.1 Dispatching Rules by Resource Class

| Resource Class | Best Rule | FIFO Agreement | Verdict |
|---------------|-----------|---------------|---------|
| `hbw` | activity_priority | 55.9% | **Non-FIFO** — priority-based |
| `vgr` | FIFO | 100.0% | FIFO confirmed |

### 5.2 HBW Priority Order

The high-bay warehouses use activity-based priority (not FIFO):

| Priority | Activity | Rationale |
|----------|----------|-----------|
| 1 (highest) | `/hbw/store` | Final storage takes precedence |
| 2 | `/hbw/store_empty_bucket` | Bucket management |
| 3 | `/hbw/get_empty_bucket` | Empty bucket retrieval |
| 4 (lowest) | `/hbw/unload` | Raw material unloading |

### 5.3 VGR Queue Discipline

VGRs operate under strict FIFO. No overtaking was observed in the data.

---

## 6. Release Control

### 6.1 Release Pattern

| Attribute | Value |
|-----------|-------|
| Release rule | **Open (bursty releases)** |
| Pattern | 7 bursts, mean size 2.6 cases |
| Burst IAT | ~1.6 s (inter-arrival within burst) |
| Gap IAT | ~377 s (inter-arrival between bursts) |

### 6.2 Interpretation

New cases are released in bursts rather than at a steady rate. There is no WIP cap or completion-triggered release mechanism detected. The bursty pattern suggests batch-oriented production planning (e.g., releasing a set of workpieces at once, then waiting for the next batch).

---

## 7. Intra-Case Concurrency

### 7.1 Overlapping Step Pairs

Three concurrency patterns were detected where steps of the same case overlap in time:

| Concurrency Pair | Cases Observed | Typical Overlap | Description |
|-----------------|----------------|-----------------|-------------|
| `/hbw/store_empty_bucket` ∥ `/ov/burn` | 4 | ~40 s | Bucket storage overlaps with burning start |
| `/hbw/store_empty_bucket` ∥ `/vgr/pick_up_and_transport` | 3 | ~36 s | Bucket storage overlaps with VGR transport |
| `/vgr/pick_up_and_transport` ∥ `/hbw/get_empty_bucket` | 2 | ~31 s | VGR transport overlaps with bucket retrieval |

### 7.2 Physical Interpretation

These overlaps represent parallel operations at the warehouse boundary:
- After the VGR drops off a workpiece, the HBW can store the empty bucket while the next processing station (e.g., laser cutter) begins its operation.
- At the end of the process, the VGR can begin transporting while the HBW retrieves an empty bucket for final storage.

These are modeled as `concurrent_with_previous: true` in the variant specifications.

---

## 8. Control Policies

### 8.1 VGR Role-Based Assignment

| VGR | Primary Role | Activities |
|-----|-------------|------------|
| `vgr_2` | Initial pickup | First transport from `hbw_2` for all variants |
| `vgr_1` | General transport | All subsequent transports, line 1 operations |

**Exceptions (cross-line hand-offs):**
- **WF_104:** `vgr_2` transports within line 2, then hands off to `vgr_1` for line 1 processing.
- **WF_108:** `vgr_2` transports within line 2, then hands off to `vgr_1` for review and storage.

### 8.2 Cross-Line Routing (WF_104)

WF_104 is the only variant that explicitly crosses between production lines:

1. **Line 2 phase:** `ov_2/burn` → `wt_2/transport` → `mm_2/mill` → `sm_2/sort`
2. **Hand-off:** `vgr_2/transport` → `vgr_1/transport` (dual VGR transfer)
3. **Line 1 phase:** `wt_1/transport` → `mm_1/deburr` → `sm_1/transport` → `pm_1/punch_gill`

This design allows WF_104 to leverage both lines' specialized equipment (line 2 for burning/milling, line 1 for deburring/punching).

### 8.3 Shared Resource Contention

| Resource | Contending Variants | Contention Type |
|----------|-------------------|-----------------|
| `pm_1` | WF_103, WF_104, WF_1107 | Different punching operations |
| `hw_1` | All 9 variants | Universal quality review |
| `hbw_1` | All 9 variants | Final storage |
| `hbw_2` | All 9 variants | Raw material source |

---

## 9. Modelling Assumptions

1. **Terminal sequence canonicality:** The warehouse-return sequence (`hbw_1/get_empty_bucket` → `vgr_1/transport` → `hbw_1/store`) is mandatory for every variant. Absence in observed data is window truncation, not optionality.

2. **Cross-line routing:** WF_104 uses a two-stage design with explicit line 2 → line 1 hand-off via dual VGR transfer.

3. **Role-based VGR assignment:** `vgr_2` performs the first transport from `hbw_2`; `vgr_1` performs all subsequent transports (with documented exceptions for cross-line hand-offs in WF_104/WF_108).

4. **Stochastic sorting:** Sorting machine ejection position is uniform over {1, 2, 3}.

5. **Retryable failures:** 8 failure events (HTTP 418/401) are modeled as retryable — the operation retries and eventually succeeds, and the workpiece continues.

6. **Censored cases:** 4 incomplete cases are excluded from routing inference only; retained for arrival/service time estimation.

7. **Uniform variant mix:** 1/9 probability per variant, based on 2 cases per variant in the 18-case observation window.

8. **Bursty arrivals:** 7 bursts with mean size 2.6, burst IAT ~1.6 s, gap IAT ~377 s.

9. **Intra-case concurrency:** Three overlapping pairs modeled with `concurrent_with_previous: true`.

---

## 10. Summary Statistics

| Metric | Value |
|--------|-------|
| Total resources | 15 (11 classes) |
| Total variants | 9 |
| Steps per variant | 13–18 (mean: 15) |
| Shared resources | 4 (pm_1, hw_1, hbw_1, hbw_2) |
| FIFO resources | 10 classes (all except hbw) |
| Priority resources | 1 class (hbw, 4-level activity priority) |
| Concurrent step pairs | 3 |
| Cross-line variants | 1 (WF_104) |
| Early exit probability | 0.0 (no scrap/abandonment detected) |
| Right-censored cases | 4/18 (22.2%) |
