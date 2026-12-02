# Variants

## Overview

9 product variants discovered from the event log. Routing sequences are derived from complete cases only (14/38 cases reach `/hbw/store`). Early exits are modeled per variant.

## Variant Mix

| Variant | Probability | Cases | Completed | Early Exit Prob. | Main Steps |
|---|---|---|---|---|---|
| WF_101 | 0.1579 | 6 | 2 | 66.7% | 16 |
| WF_102 | 0.1316 | 5 | 2 | 60.0% | 13 |
| WF_103 | 0.1316 | 5 | 0 | 100% | 13 |
| WF_104 | 0.1316 | 5 | 2 | 60.0% | 19 |
| WF_105 | 0.1053 | 4 | 2 | 50.0% | 14 |
| WF_108 | 0.0789 | 3 | 2 | 33.3% | 15 |
| WF_109 | 0.1053 | 4 | 0 | 100% | 13 |
| WF_1106 | 0.1053 | 4 | 2 | 50.0% | 14 |
| WF_1107 | 0.0526 | 2 | 2 | 0% | 15 |

## Routing Sequences

### WF_101 (16 steps, 100% main sequence)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
**Early exits:** After `/hw/human_review` (75%), after `/vgr/pick_up_and_transport` (25%)
**Concurrency:** `/hbw/store_empty_bucket || /vgr/pick_up_and_transport`, `/hbw/get_empty_bucket || /vgr/pick_up_and_transport`

### WF_102 (13 steps, 50% main; 1 alternative)
```
/hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport
→ /mm/drill → /sm/transport → /dm/lower → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
**Alternative:** Includes `/hbw/store_empty_bucket` after first transport (1 case)
**Early exits:** After `/hw/human_review` (33%), after `/vgr/pick_up_and_transport` failure (33%), after `/hbw/unload` failure (33%)
**Concurrency:** `/hbw/get_empty_bucket || /vgr/pick_up_and_transport`

### WF_103 (13 steps, no complete cases)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review
```
**Note:** No complete cases; sequence is longest observed partial path
**Early exits:** After `/hw/human_review` (80%), after `/ov/burn` (20%)
**Concurrency:** `/hbw/store_empty_bucket || /vgr/pick_up_and_transport`

### WF_104 (19 steps, 50% main; 1 alternative)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn
→ /wt/pick_up_and_transport → /mm/mill → /sm/sort → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /wt/pick_up_and_transport → /mm/deburr → /sm/transport
→ /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
**Alternative:** Without `/hbw/store_empty_bucket` (1 case)
**Early exits:** After `/hw/human_review` (33%), after `/ov/burn` (33%), after `/hbw/unload` failure (33%)
**Concurrency:** `/hbw/store_empty_bucket || /ov/burn`, `/hbw/get_empty_bucket || /vgr/pick_up_and_transport`

### WF_105 (14 steps, 50% main; 1 alternative)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /hbw/store
```
**Alternative:** Different vgr sequence near end (1 case)
**Early exits:** After `/sm/sort` (100%)
**Concurrency:** `/hbw/store_empty_bucket || /vgr/pick_up_and_transport`, `/hbw/get_empty_bucket || /vgr/pick_up_and_transport`

### WF_108 (15 steps, 100% main)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn
→ /wt/pick_up_and_transport → /mm/drill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
**Early exits:** After `/hw/human_review` (100%)
**Concurrency:** `/hbw/store_empty_bucket || /ov/burn`, `/hbw/get_empty_bucket || /vgr/pick_up_and_transport`

### WF_109 (13 steps, no complete cases)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review
```
**Note:** No complete cases; sequence is longest observed partial path
**Early exits:** After `/hw/human_review` (100%)
**Concurrency:** `/hbw/store_empty_bucket || /vgr/pick_up_and_transport`

### WF_1106 (14 steps, 50% main; 1 alternative)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn
→ /wt/pick_up_and_transport → /mm/mill → /sm/transport → /dm/cylindrical_drill
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
**Alternative:** `/mm/transport_from_to` instead of `/mm/mill` (1 case)
**Early exits:** After `/hw/human_review` (50%), after `/dm/cylindrical_drill` (50%)
**Concurrency:** `/hbw/store_empty_bucket || /ov/burn`, `/hbw/get_empty_bucket || /vgr/pick_up_and_transport`

### WF_1107 (15 steps, 50% main; 1 alternative)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → /pm/punch_ribbing
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
**Alternative:** `/mm/mill` + `/pm/punch_recesses` instead of `/mm/transport_from_to` + `/pm/punch_ribbing` (1 case)
**Early exits:** None (all cases complete)
**Concurrency:** `/hbw/store_empty_bucket || /vgr/pick_up_and_transport`, `/hbw/get_empty_bucket || /vgr/pick_up_and_transport`

## Optional Steps

- `/hbw/store_empty_bucket`: Conditional in WF_102 (50%) and WF_104 (50%); always present in other variants
- `/mm/mill` vs `/mm/transport_from_to`: Routing alternative in WF_1106 and WF_1107
- `/pm/punch_ribbing` vs `/pm/punch_recesses`: Routing alternative in WF_1107

## Evidence

- Source: `discover_variant_routings` (terminal_activity=`/hbw/store`)
- Complete cases used: 14; censored excluded: 0
- Variant probabilities from all 38 cases (not just complete)
