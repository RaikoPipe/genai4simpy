# Variants

9 product variants, each with probability ~1/9. Only 3 variants have complete cases observed.

## Complete Variants (verified end-to-end)

### WF_101 (p=0.1333, 15 steps)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/mm/mill` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

- Early exit: 50% after `/hw/human_review` (step 12)
- Concurrent pairs: `store_empty_bucket || vgr`, `vgr || get_empty_bucket`

### WF_102 (p=0.1333, 13 steps)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/wt/pick_up_and_transport` → `/mm/drill` → `/sm/transport` → `/dm/lower` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

- Early exit: 50% after `/hw/human_review` (step 10)
- Concurrent pairs: `store_empty_bucket || vgr`, `vgr || get_empty_bucket`

### WF_1106 (p=0.1333, 14 steps)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/mm/transport_from_to` → `/sm/transport` → `/dm/cylindrical_drill` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

- Early exit: 50% after `/vgr/pick_up_and_transport` (step 9)
- Concurrent pairs: `vgr || get_empty_bucket`

## Partial Variants (no complete case observed)

### WF_103 (p=0.1333, 14 steps observed)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/transport` → `/pm/punch_recesses` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket`

- Early exit: 100% (after step 13 or 14)
- Features: `/pm/punch_recesses`

### WF_104 (p=0.0667, 15 steps observed)
`/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/mill` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/wt/pick_up_and_transport` → `/mm/deburr` → `/sm/transport` → `/pm/punch_gill` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket`

- Early exit: 100% (after step 15)
- Features: `/pm/punch_gill`; starts mid-process (no `/hbw/unload`)

### WF_105 (p=0.1333, 12 steps observed)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport`

- Early exit: 100% (after step 9 or 12)

### WF_108 (p=0.0667, 13 steps observed)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/drill` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket`

- Early exit: 100% (after step 13)
- Concurrent pairs: `store_empty_bucket || burn`, `vgr || get_empty_bucket`

### WF_109 (p=0.0667, 14 steps observed)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/transport` → `/pm/punch_ribbing` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket`

- Early exit: 100% (after step 14)
- Features: `/pm/punch_ribbing`

### WF_1107 (p=0.1333, 13 steps observed)
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/drill` → `/sm/transport` → `/pm/punch_ribbing` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket`

- Early exit: 100% (after step 3 or 13)
- Features: `/pm/punch_ribbing`

## Common Pattern
All variants follow: unload (shop floor 2) → processing → transition → finishing (shop floor 1) → store. Differentiating activities are milling operations (mill vs. drill), punching variants (recesses, gill, ribbing), and optional tempering.
