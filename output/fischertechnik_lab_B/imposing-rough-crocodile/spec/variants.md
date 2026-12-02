# Variants Specification

## Overview

9 product variants observed across 38 cases. Routing is derived from 14 complete cases (that reach `/hbw/store`). 24 incomplete cases are genuine early exits (scrap/abandonment), not window truncation.

## Variant Mix

| Variant | Cases | Share | Completed | Early Exit Prob. | Line |
|---------|-------|-------|-----------|------------------|------|
| WF_101 | 6 | 15.8% | 2 | 66.7% | Line 1 |
| WF_102 | 5 | 13.2% | 2 | 60.0% | Line 2 |
| WF_103 | 5 | 13.2% | 0 | 100% | Line 1 |
| WF_104 | 5 | 13.2% | 2 | 60.0% | Line 2 |
| WF_105 | 4 | 10.5% | 2 | 50.0% | Line 1 |
| WF_108 | 3 | 7.9% | 2 | 33.3% | Line 2 |
| WF_109 | 4 | 10.5% | 0 | 100% | Line 1 |
| WF_1106 | 4 | 10.5% | 2 | 50.0% | Line 2 |
| WF_1107 | 2 | 5.3% | 2 | 0% | Mixed |

## Common Routing Pattern

All variants follow a 4-phase structure:

1. **Initial phase** (hbw_2 line): `/hbw/unload` → `/vgr/pick_up_and_transport` (vgr_2) → optional `/hbw/store_empty_bucket`
2. **Processing phase** (line-specific machines): milling, burning, drilling, sorting, punching
3. **Quality gate** (shared): `/hw/human_review` (hw_1)
4. **Final phase** (hbw_1 line): `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` (vgr_1) → `/hbw/store`

## Variant-Specific Routing

### WF_101 (Line 1, 16 steps)

**Main sequence (100% of complete cases):**
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```

**Resources:** hbw_2, vgr_2, hbw_2, vgr_1, ov_1, ov_1, wt_1, mm_1, mm_1, sm_1, vgr_1, hw_1, hbw_1, vgr_1, vgr_1, hbw_1

**Early exits:** 66.7% probability
- After `/hw/human_review` (step 12): 75% of exits
- After `/vgr/pick_up_and_transport` (step 15): 25% of exits

---

### WF_102 (Line 2, 13 steps)

**Main sequence (50% of complete cases):**
```
/hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport
→ /mm/drill → /sm/transport → /dm/lower → /vgr/pick_up_and_transport
→ /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket
→ /vgr/pick_up_and_transport → /hbw/store
```

**Alternative sequence (50% of complete cases):** Includes `/hbw/store_empty_bucket` after initial vgr:
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → ...
```

**Resources:** hbw_2, vgr_2, ov_2, wt_2, mm_2, sm_2, dm_2, vgr_1, hw_1, vgr_1, hbw_1, vgr_1, hbw_1

**Early exits:** 60.0% probability
- After `/hbw/unload` failure (step 0): 33% of exits
- After `/hw/human_review` (step 8): 33% of exits
- After `/vgr/pick_up_and_transport` failure (step 10): 33% of exits

---

### WF_103 (Line 1, 13 steps, NO complete cases)

**Longest observed sequence (partial):**
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review
```

**Resources:** hbw_2, vgr_2, hbw_2, vgr_1, ov_1, ov_1, wt_1, mm_1, mm_1, sm_1, pm_1, vgr_1, hw_1

**Early exits:** 100% probability (all cases exit before `/hbw/store`)
- After `/ov/burn` (step 5): 20% of exits
- After `/hw/human_review` (step 13): 80% of exits

**Note:** No complete cases. Routing inferred from longest partial sequence.

---

### WF_104 (Line 2, 19 steps)

**Main sequence (50% of complete cases):**
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn
→ /wt/pick_up_and_transport → /mm/mill → /sm/sort → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /wt/pick_up_and_transport → /mm/deburr → /sm/transport
→ /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```

**Alternative sequence (50% of complete cases):** Omits `/hbw/store_empty_bucket`:
```
/hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → ...
```

**Resources:** hbw_2, vgr_2, hbw_2, ov_2, wt_2, mm_2, sm_2, vgr_2, vgr_1, wt_1, mm_1, sm_1, pm_1, vgr_1, hw_1, vgr_1, hbw_1, vgr_1, hbw_1

**Early exits:** 60.0% probability
- After `/hbw/unload` failure (step 0): 33% of exits
- After `/ov/burn` (step 4): 33% of exits
- After `/hw/human_review` (step 14): 33% of exits

---

### WF_105 (Line 1, 14 steps)

**Main sequence (50% of complete cases):**
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```

**Alternative sequence (50% of complete cases):** Different vgr sequence at end:
```
... → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```

**Resources:** hbw_2, vgr_2, hbw_2, vgr_1, ov_1, wt_1, mm_1, sm_1, vgr_1, hw_1, vgr_1, hbw_1, vgr_1, hbw_1

**Early exits:** 50.0% probability
- After `/sm/sort` (step 8): 100% of exits

---

### WF_108 (Line 2, 15 steps)

**Main sequence (100% of complete cases):**
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn
→ /wt/pick_up_and_transport → /mm/drill → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```

**Resources:** hbw_2, vgr_2, hbw_2, ov_2, wt_2, mm_2, mm_2, sm_2, vgr_2, vgr_1, hw_1, hbw_1, vgr_1, vgr_1, hbw_1

**Early exits:** 33.3% probability
- After `/hw/human_review` (step 10): 100% of exits

---

### WF_109 (Line 1, 13 steps, NO complete cases)

**Longest observed sequence (partial):**
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review
```

**Resources:** hbw_2, vgr_2, hbw_2, vgr_1, ov_1, ov_1, wt_1, mm_1, mm_1, sm_1, pm_1, vgr_1, hw_1

**Early exits:** 100% probability (all cases exit before `/hbw/store`)
- After `/hw/human_review` (step 13): 100% of exits

**Note:** No complete cases. Routing inferred from longest partial sequence.

---

### WF_1106 (Line 2, 14 steps)

**Main sequence (50% of complete cases):**
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn
→ /wt/pick_up_and_transport → /mm/mill → /sm/transport → /dm/cylindrical_drill
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket
→ /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```

**Alternative sequence (50% of complete cases):** Uses `/mm/transport_from_to` instead of `/mm/mill`:
```
... → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → ...
```

**Resources:** hbw_2, vgr_2, hbw_2, ov_2, wt_2, mm_2, sm_2, dm_2, vgr_1, hw_1, hbw_1, vgr_1, vgr_1, hbw_1

**Early exits:** 50.0% probability
- After `/dm/cylindrical_drill` (step 8): 50% of exits
- After `/hw/human_review` (step 10): 50% of exits

---

### WF_1107 (Mixed, 15 steps)

**Main sequence (50% of complete cases):**
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport
→ /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```

**Alternative sequence (50% of complete cases):** Uses `/mm/mill` + `/pm/punch_recesses`:
```
... → /wt/pick_up_and_transport → /mm/mill → /sm/transport → /pm/punch_recesses → ...
```

**Resources:** hbw_2, vgr_2, hbw_2, vgr_1, ov_1, wt_1, mm_1, sm_1, pm_1, vgr_1, hw_1, hbw_1, vgr_1, vgr_1, hbw_1

**Early exits:** 0% (all cases complete)

## Optional/Conditional Steps

| Step | Variants | Presence Rate | Notes |
|------|----------|---------------|-------|
| `/hbw/store_empty_bucket` | WF_102, WF_104 | 50% | Conditional step; absent in some cases |
| `/mm/transport_from_to` | WF_1106, WF_1107 | 50% | Alternative to `/mm/mill` |
| `/pm/punch_ribbing` | WF_109, WF_1107 | Variant-specific | Alternative to `/pm/punch_recesses`, `/pm/punch_gill` |
| `/pm/punch_recesses` | WF_103, WF_1107 | Variant-specific | Alternative to `/pm/punch_ribbing`, `/pm/punch_gill` |
| `/pm/punch_gill` | WF_104 | Variant-specific | Only in WF_104 |

## Failure Patterns

9 failures observed across the dataset:
- `/hbw/store_empty_bucket`: 2 failures
- `/wt/pick_up_and_transport`: 4 failures
- `/hbw/unload`: 2 failures
- `/vgr/pick_up_and_transport`: 1 failure

Per modelling context, failures should be modelled as retry-on-same-resource with a delay.

## Evidence Source
- `discover_variant_routings` (routing, resources, early exits)
- `detect_censoring` (complete vs incomplete case classification)
