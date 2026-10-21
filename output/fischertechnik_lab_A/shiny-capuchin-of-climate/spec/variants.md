# Variants Spec

9 product variants observed. Each variant has ~11.1% share of released cases.
Only 3 variants (WF_101, WF_102, WF_1106) have complete cases reaching `/hbw/store`.

## Variant Mix

| Variant | Probability | Cases | Complete | Early Exit Prob. |
|---------|-------------|-------|----------|-----------------|
| WF_101 | 0.1333 | 2 | 1 | 0.5 (after step 12) |
| WF_102 | 0.1333 | 2 | 1 | 0.5 (after step 10) |
| WF_103 | 0.1333 | 2 | 0 | 1.0 (after step 13/14) |
| WF_104 | 0.0667 | 1 | 0 | 1.0 (after step 15) |
| WF_105 | 0.1333 | 2 | 0 | 1.0 (after step 9/12) |
| WF_108 | 0.0667 | 1 | 0 | 1.0 (after step 13) |
| WF_109 | 0.0667 | 1 | 0 | 1.0 (after step 14) |
| WF_1106 | 0.1333 | 2 | 1 | 0.5 (after step 9) |
| WF_1107 | 0.1333 | 2 | 0 | 1.0 (after step 3/13) |

## Complete Variant Routings

### WF_101 (15 steps, probability: 0.1333)
```
/hbw/unload (hbw_2)
→ /vgr/pick_up_and_transport (vgr_2)
→ /hbw/store_empty_bucket (hbw_2)
→ /vgr/pick_up_and_transport (vgr_1) [concurrent with previous]
→ /ov/burn (ov_1)
→ /ov/temper (ov_1)
→ /mm/mill (mm_1)
→ /mm/deburr (mm_1)
→ /sm/sort (sm_1)
→ /vgr/pick_up_and_transport (vgr_1)
→ /hw/human_review (hw_1)
→ /vgr/pick_up_and_transport (vgr_1)
→ /hbw/get_empty_bucket (hbw_1)
→ /vgr/pick_up_and_transport (vgr_1)
→ /hbw/store (hbw_1) [TERMINAL]
```
Early exit: 50% probability after `/hw/human_review` (step 12)

### WF_102 (13 steps, probability: 0.1333)
```
/hbw/unload (hbw_2)
→ /vgr/pick_up_and_transport (vgr_2)
→ /wt/pick_up_and_transport (wt_2)
→ /mm/drill (mm_2)
→ /sm/transport (sm_2)
→ /dm/lower (dm_2)
→ /hbw/store_empty_bucket (hbw_2)
→ /vgr/pick_up_and_transport (vgr_1) [concurrent with previous]
→ /hw/human_review (hw_1)
→ /vgr/pick_up_and_transport (vgr_1)
→ /hbw/get_empty_bucket (hbw_1)
→ /vgr/pick_up_and_transport (vgr_1)
→ /hbw/store (hbw_1) [TERMINAL]
```
Early exit: 50% probability after `/hw/human_review` (step 10)

### WF_1106 (14 steps, probability: 0.1333)
```
/hbw/unload (hbw_2)
→ /vgr/pick_up_and_transport (vgr_2)
→ /ov/burn (ov_2)
→ /wt/pick_up_and_transport (wt_2)
→ /hbw/get_empty_bucket (hbw_1)
→ /mm/transport_from_to (mm_2)
→ /sm/transport (sm_2)
→ /dm/cylindrical_drill (dm_2)
→ /vgr/pick_up_and_transport (vgr_1)
→ /hw/human_review (hw_1)
→ /vgr/pick_up_and_transport (vgr_1)
→ /hbw/get_empty_bucket (hbw_1)
→ /vgr/pick_up_and_transport (vgr_1)
→ /hbw/store (hbw_1) [TERMINAL]
```
Early exit: 50% probability after `/vgr/pick_up_and_transport` (step 9)

## Partial Variant Routings (no complete cases — low confidence)

### WF_103 (14 steps, probability: 0.1333)
```
/hbw/unload (hbw_2) → /vgr/pick_up_and_transport (vgr_2) → /hbw/store_empty_bucket (hbw_2)
→ /vgr/pick_up_and_transport (vgr_1) [concurrent] → /ov/burn (ov_1) → /ov/temper (ov_1)
→ /wt/pick_up_and_transport (wt_1) → /mm/mill (mm_1) → /mm/deburr (mm_1)
→ /sm/transport (sm_1) → /pm/punch_recesses (pm_1) → /vgr/pick_up_and_transport (vgr_1)
→ /hw/human_review (hw_1) → /hbw/get_empty_bucket (hbw_1)
```
Early exit: 100% — after `/vgr/pick_up_and_transport` (step 13) or `/hbw/get_empty_bucket` (step 14)

### WF_104 (15 steps, probability: 0.0667)
```
/vgr/pick_up_and_transport (vgr_2) → /hbw/store_empty_bucket (hbw_2)
→ /ov/burn (ov_2) [concurrent] → /wt/pick_up_and_transport (wt_2) → /mm/mill (mm_2)
→ /sm/sort (sm_2) → /vgr/pick_up_and_transport (vgr_2) → /vgr/pick_up_and_transport (vgr_1)
→ /wt/pick_up_and_transport (wt_1) → /mm/deburr (mm_1) → /sm/transport (sm_1)
→ /pm/punch_gill (pm_1) → /vgr/pick_up_and_transport (vgr_1) → /hw/human_review (hw_1)
→ /hbw/get_empty_bucket (hbw_1)
```
Early exit: 100% — after `/vgr/pick_up_and_transport` (step 15)
Note: Missing initial `/hbw/unload` (left-censored or data gap)

### WF_105 (12 steps, probability: 0.1333)
```
/hbw/unload (hbw_2) → /vgr/pick_up_and_transport (vgr_2) → /hbw/store_empty_bucket (hbw_2)
→ /vgr/pick_up_and_transport (vgr_1) [concurrent] → /ov/burn (ov_1)
→ /wt/pick_up_and_transport (wt_1) → /mm/deburr (mm_1) → /sm/sort (sm_1)
→ /vgr/pick_up_and_transport (vgr_1) → /hw/human_review (hw_1)
→ /hbw/get_empty_bucket (hbw_1) → /vgr/pick_up_and_transport (vgr_1)
```
Early exit: 100% — after `/vgr/pick_up_and_transport` (step 9) or `/hw/human_review` (step 12)

### WF_108 (13 steps, probability: 0.0667)
```
/hbw/unload (hbw_2) → /vgr/pick_up_and_transport (vgr_2) → /hbw/store_empty_bucket (hbw_2)
→ /ov/burn (ov_2) [concurrent] → /wt/pick_up_and_transport (wt_2) → /mm/drill (mm_2)
→ /mm/deburr (mm_2) → /sm/sort (sm_2) → /vgr/pick_up_and_transport (vgr_2)
→ /vgr/pick_up_and_transport (vgr_1) → /hw/human_review (hw_1)
→ /vgr/pick_up_and_transport (vgr_1) → /hbw/get_empty_bucket (hbw_1)
```
Early exit: 100% — after `/hbw/get_empty_bucket` (step 13)

### WF_109 (14 steps, probability: 0.0667)
```
/hbw/unload (hbw_2) → /vgr/pick_up_and_transport (vgr_2) → /hbw/store_empty_bucket (hbw_2)
→ /vgr/pick_up_and_transport (vgr_1) [concurrent] → /ov/burn (ov_1) → /ov/temper (ov_1)
→ /wt/pick_up_and_transport (wt_1) → /mm/mill (mm_1) → /mm/deburr (mm_1)
→ /sm/transport (sm_1) → /pm/punch_ribbing (pm_1) → /vgr/pick_up_and_transport (vgr_1)
→ /hw/human_review (hw_1) → /hbw/get_empty_bucket (hbw_1)
```
Early exit: 100% — after `/hbw/get_empty_bucket` (step 14)

### WF_1107 (13 steps, probability: 0.1333)
```
/hbw/unload (hbw_2) → /vgr/pick_up_and_transport (vgr_2) → /hbw/store_empty_bucket (hbw_2)
→ /vgr/pick_up_and_transport (vgr_1) [concurrent] → /ov/burn (ov_1)
→ /wt/pick_up_and_transport (wt_1) → /mm/drill (mm_1) → /sm/transport (sm_1)
→ /pm/punch_ribbing (pm_1) → /vgr/pick_up_and_transport (vgr_1)
→ /hw/human_review (hw_1) → /vgr/pick_up_and_transport (vgr_1)
→ /hbw/get_empty_bucket (hbw_1)
```
Early exit: 100% — after `/hbw/get_empty_bucket` (step 13) or `/hbw/store_empty_bucket` (step 3)

## Common Structural Patterns

- **Start:** `/hbw/unload` on `hbw_2` (except WF_104)
- **Early phase:** `hbw_2` + `vgr_2` for unloading and initial transport
- **Mid phase:** Variant-specific processing (burn, temper, mill, deburr, drill, sort, punch)
- **Late phase:** `vgr_1` transport, `hw_1` human review, `hbw_1` bucket operations
- **End:** `/hbw/store` on `hbw_1` (terminal, only for complete cases)
