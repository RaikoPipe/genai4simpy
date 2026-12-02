# Product Variants and Routing

9 variants discovered. Variant mix estimated from complete cases only (14/38 cases complete).

## Variant Summary

| Variant | Share | Steps | Early Exit Prob. | Primary Early Exit Point |
|---|---|---|---|---|
| WF_101 | 15.8% | 16 | 66.7% | /hw/human_review (75%), /vgr/pick_up_and_transport (25%) |
| WF_102 | 13.2% | 13 | 60.0% | /hw/human_review, /vgr (failure), /hbw/unload (failure) |
| WF_103 | 13.2% | 13 | 100% | /hw/human_review (80%), /ov/burn (20%) |
| WF_104 | 13.2% | 19 | 60.0% | /hw/human_review, /ov/burn, /hbw/unload (failure) |
| WF_105 | 10.5% | 14 | 50.0% | /sm/sort (100%) |
| WF_108 | 7.9% | 15 | 33.3% | /hw/human_review (100%) |
| WF_109 | 10.5% | 13 | 100% | /hw/human_review (100%) |
| WF_1106 | 10.5% | 14 | 50.0% | /hw/human_review (50%), /dm/cylindrical_drill (50%) |
| WF_1107 | 5.3% | 15 | 0.0% | — |

## Common Routing Pattern

All variants follow a similar macro-structure:
1. **Input:** `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket`
2. **Processing:** Variant-specific sequence through `ov`, `mm`, `sm`, `pm`, `dm`, `wt`
3. **Quality gate:** `/hw/human_review`
4. **Output:** `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

## Variant-Specific Routing

### WF_101 (16 steps)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /ov/temper
→ /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
→ /hbw/store
```

### WF_102 (13 steps)
```
/hbw/unload → /vgr/pick_up_and_transport → /ov/burn
→ /wt/pick_up_and_transport → /mm/drill → /sm/transport → /dm/lower
→ /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket
→ /vgr/pick_up_and_transport → /hbw/store
```
*Alternative (1 case): includes /hbw/store_empty_bucket after first /vgr step*

### WF_103 (13 steps, no complete cases)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /ov/temper
→ /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review
```

### WF_104 (19 steps, longest)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /ov/burn → /wt/pick_up_and_transport → /mm/mill → /sm/sort
→ /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
→ /wt/pick_up_and_transport → /mm/deburr → /sm/transport → /pm/punch_gill
→ /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket
→ /vgr/pick_up_and_transport → /hbw/store
```
*Alternative (1 case): omits /hbw/store_empty_bucket*

### WF_105 (14 steps)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport
→ /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket
→ /vgr/pick_up_and_transport → /hbw/store
```
*Alternative (1 case): different vgr sequence before /hbw/get_empty_bucket*

### WF_108 (15 steps)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /ov/burn → /wt/pick_up_and_transport → /mm/drill → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
→ /hbw/store
```

### WF_109 (13 steps, no complete cases)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /ov/temper
→ /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review
```

### WF_1106 (14 steps)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /ov/burn → /wt/pick_up_and_transport → /mm/mill → /sm/transport
→ /dm/cylindrical_drill → /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
→ /hbw/store
```
*Alternative (1 case): /mm/transport_from_to instead of /mm/mill*

### WF_1107 (15 steps)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport
→ /mm/transport_from_to → /sm/transport → /pm/punch_ribbing
→ /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
→ /hbw/store
```
*Alternative (1 case): /mm/mill + /pm/punch_recesses instead of /mm/transport_from_to + /pm/punch_ribbing*

## Early Exit Details

Early exits represent cases that stop mid-process (scrap, quality rejection, or failure).

| Variant | Exit Prob. | Exit After N Steps | Exit Activity |
|---|---|---|---|
| WF_101 | 66.7% | 12 (75%), 15 (25%) | /hw/human_review, /vgr/pick_up_and_transport |
| WF_102 | 60.0% | 0 (33%), 8 (33%), 10 (33%) | /hbw/unload (failure), /vgr (failure), /hw/human_review |
| WF_103 | 100% | 5 (20%), 13 (80%) | /ov/burn, /hw/human_review |
| WF_104 | 60.0% | 0 (33%), 4 (33%), 14 (33%) | /hbw/unload (failure), /ov/burn, /hw/human_review |
| WF_105 | 50.0% | 8 (100%) | /sm/sort |
| WF_108 | 33.3% | 10 (100%) | /hw/human_review |
| WF_109 | 100% | 13 (100%) | /hw/human_review |
| WF_1106 | 50.0% | 8 (50%), 10 (50%) | /dm/cylindrical_drill, /hw/human_review |
| WF_1107 | 0.0% | — | — |
