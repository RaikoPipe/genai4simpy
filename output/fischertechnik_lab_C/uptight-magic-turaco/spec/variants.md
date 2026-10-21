# Variants Spec

## WF_101 (probability: 0.1081)

- Early exit probability: 0.5
- Early exit after n steps: {'0': 1.0}

| Step | Activity | Resources | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2: 1.0 | no |
| 2 | /vgr/pick_up_and_transport | vgr_2: 1.0 | no |
| 3 | /hbw/store_empty_bucket | hbw_2: 1.0 | no |
| 4 | /vgr/pick_up_and_transport | vgr_1: 1.0 | yes |
| 5 | /ov/burn | ov_1: 1.0 | no |
| 6 | /ov/temper | ov_1: 1.0 | no |
| 7 | /wt/pick_up_and_transport | wt_1: 1.0 | no |
| 8 | /mm/mill | mm_1: 1.0 | no |
| 9 | /mm/deburr | mm_1: 1.0 | no |
| 10 | /sm/sort | sm_1: 1.0 | no |
| 11 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 12 | /hw/human_review | hw_1: 1.0 | no |
| 13 | /hbw/get_empty_bucket | hbw_1: 1.0 | no |
| 14 | /vgr/pick_up_and_transport | vgr_1: 1.0 | yes |
| 15 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 16 | /hbw/store | hbw_1: 1.0 | no |

## WF_102 (probability: 0.1351)

- Early exit probability: 0.6
- Early exit after n steps: {'6': 0.333, '8': 0.333, '12': 0.333}

| Step | Activity | Resources | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2: 1.0 | no |
| 2 | /vgr/pick_up_and_transport | vgr_2: 0.6, vgr_1: 0.4 | no |
| 3 | /hbw/store_empty_bucket | hbw_2: 1.0 | no |
| 4 | /ov/burn | ov_2: 1.0 | yes |
| 5 | /wt/pick_up_and_transport | wt_2: 1.0 | no |
| 6 | /mm/drill | mm_2: 1.0 | no |
| 7 | /sm/transport | sm_2: 1.0 | no |
| 8 | /dm/lower | dm_2: 1.0 | no |
| 9 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 10 | /hw/human_review | hw_1: 1.0 | no |
| 11 | /hbw/get_empty_bucket | hbw_1: 1.0 | no |
| 12 | /vgr/pick_up_and_transport | vgr_1: 1.0 | yes |
| 13 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 14 | /hbw/store | hbw_1: 1.0 | no |

## WF_103 (probability: 0.1351)

- Early exit probability: 0.6
- Early exit after n steps: {'3': 0.333, '4': 0.333, '12': 0.333}

| Step | Activity | Resources | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2: 1.0 | no |
| 2 | /vgr/pick_up_and_transport | vgr_2: 1.0 | no |
| 3 | /hbw/store_empty_bucket | hbw_2: 1.0 | no |
| 4 | /vgr/pick_up_and_transport | vgr_1: 1.0 | yes |
| 5 | /ov/burn | ov_1: 1.0 | no |
| 6 | /ov/temper | ov_1: 1.0 | no |
| 7 | /wt/pick_up_and_transport | wt_1: 1.0 | no |
| 8 | /mm/mill | mm_1: 1.0 | no |
| 9 | /mm/deburr | mm_1: 1.0 | no |
| 10 | /sm/transport | sm_1: 1.0 | no |
| 11 | /pm/punch_recesses | pm_1: 1.0 | no |
| 12 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 13 | /hw/human_review | hw_1: 1.0 | no |
| 14 | /hbw/get_empty_bucket | hbw_1: 1.0 | no |
| 15 | /vgr/pick_up_and_transport | vgr_1: 1.0 | yes |
| 16 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 17 | /hbw/store | hbw_1: 1.0 | no |

## WF_104 (probability: 0.0811)

- Early exit probability: 1.0
- Early exit after n steps: {'6': 0.333, '15': 0.333, '23': 0.333}

| Step | Activity | Resources | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2: 1.0 | no |
| 2 | /vgr/pick_up_and_transport | vgr_2: 1.0 | no |
| 3 | /hbw/store_empty_bucket | hbw_2: 1.0 | no |
| 4 | /ov/burn | ov_2: 1.0 | yes |
| 5 | /wt/pick_up_and_transport | wt_2: 1.0 | no |
| 6 | /sm/sort | sm_2: 1.0 | no |
| 7 | /vgr/pick_up_and_transport | vgr_1: 0.5, vgr_2: 0.5 | no |
| 8 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 9 | /wt/pick_up_and_transport | wt_1: 1.0 | no |
| 10 | /mm/deburr | mm_1: 1.0 | no |
| 11 | /sm/transport | sm_1: 1.0 | no |
| 12 | /pm/punch_gill | pm_1: 1.0 | no |
| 13 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 14 | /hw/human_review | hw_1: 1.0 | no |
| 15 | /vgr/pick_up_and_transport | vgr_2: 1.0 | no |
| 16 | /hbw/store_empty_bucket | hbw_2: 1.0 | no |
| 17 | /ov/burn | ov_2: 1.0 | yes |
| 18 | /wt/pick_up_and_transport | wt_2: 1.0 | no |
| 19 | /mm/mill | mm_2: 1.0 | no |
| 20 | /sm/sort | sm_2: 1.0 | no |
| 21 | /vgr/pick_up_and_transport | vgr_2: 1.0 | no |
| 22 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 23 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |

## WF_105 (probability: 0.1081)

- Early exit probability: 0.5
- Early exit after n steps: {'8': 1.0}

| Step | Activity | Resources | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2: 1.0 | no |
| 2 | /vgr/pick_up_and_transport | vgr_2: 1.0 | no |
| 3 | /hbw/store_empty_bucket | hbw_2: 1.0 | no |
| 4 | /vgr/pick_up_and_transport | vgr_1: 1.0 | yes |
| 5 | /ov/burn | ov_1: 1.0 | no |
| 6 | /wt/pick_up_and_transport | wt_1: 1.0 | no |
| 7 | /mm/deburr | mm_1: 1.0 | no |
| 8 | /sm/sort | sm_1: 1.0 | no |
| 9 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 10 | /hw/human_review | hw_1: 1.0 | no |
| 11 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 12 | /hbw/get_empty_bucket | hbw_1: 1.0 | yes |
| 13 | /vgr/pick_up_and_transport | vgr_1: 1.0 | yes |
| 14 | /hbw/store | hbw_1: 1.0 | no |

## WF_108 (probability: 0.0811)

- Early exit probability: 0.667
- Early exit after n steps: {'7': 0.5, '9': 0.5}

| Step | Activity | Resources | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2: 1.0 | no |
| 2 | /vgr/pick_up_and_transport | vgr_2: 1.0 | no |
| 3 | /hbw/store_empty_bucket | hbw_2: 1.0 | no |
| 4 | /ov/burn | ov_2: 1.0 | yes |
| 5 | /wt/pick_up_and_transport | wt_2: 1.0 | no |
| 6 | /mm/drill | mm_2: 1.0 | no |
| 7 | /mm/deburr | mm_2: 1.0 | no |
| 8 | /sm/sort | sm_2: 1.0 | no |
| 9 | /vgr/pick_up_and_transport | vgr_2: 1.0 | no |
| 10 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 11 | /hw/human_review | hw_1: 1.0 | no |
| 12 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 13 | /hbw/get_empty_bucket | hbw_1: 1.0 | yes |
| 14 | /vgr/pick_up_and_transport | vgr_1: 1.0 | yes |
| 15 | /hbw/store | hbw_1: 1.0 | no |

## WF_109 (probability: 0.0811)

- Early exit probability: 0.333
- Early exit after n steps: {'8': 1.0}

| Step | Activity | Resources | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2: 1.0 | no |
| 2 | /vgr/pick_up_and_transport | vgr_2: 1.0 | no |
| 3 | /hbw/store_empty_bucket | hbw_2: 1.0 | no |
| 4 | /vgr/pick_up_and_transport | vgr_1: 1.0 | yes |
| 5 | /ov/burn | ov_1: 1.0 | no |
| 6 | /ov/temper | ov_1: 1.0 | no |
| 7 | /wt/pick_up_and_transport | wt_1: 1.0 | no |
| 8 | /mm/mill | mm_1: 1.0 | no |
| 9 | /mm/deburr | mm_1: 1.0 | no |
| 10 | /sm/transport | sm_1: 1.0 | no |
| 11 | /pm/punch_ribbing | pm_1: 1.0 | no |
| 12 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 13 | /hw/human_review | hw_1: 1.0 | no |
| 14 | /hbw/get_empty_bucket | hbw_1: 1.0 | no |
| 15 | /vgr/pick_up_and_transport | vgr_1: 1.0 | yes |
| 16 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 17 | /hbw/store | hbw_1: 1.0 | no |

## WF_1106 (probability: 0.1622)

- Early exit probability: 0.833
- Early exit after n steps: {'7': 0.4, '8': 0.6}

| Step | Activity | Resources | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2: 1.0 | no |
| 2 | /vgr/pick_up_and_transport | vgr_2: 1.0 | no |
| 3 | /hbw/store_empty_bucket | hbw_2: 1.0 | no |
| 4 | /ov/burn | ov_2: 1.0 | yes |
| 5 | /wt/pick_up_and_transport | wt_2: 1.0 | no |
| 6 | /mm/transport_from_to | mm_2: 1.0 | no |
| 7 | /sm/transport | sm_2: 1.0 | no |
| 8 | /dm/drill | dm_2: 1.0 | no |
| 9 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 10 | /hw/human_review | hw_1: 1.0 | no |
| 11 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 12 | /hbw/get_empty_bucket | hbw_1: 1.0 | yes |
| 13 | /vgr/pick_up_and_transport | vgr_1: 1.0 | yes |
| 14 | /hbw/store | hbw_1: 1.0 | no |

## WF_1107 (probability: 0.1081)

- Early exit probability: 0.75
- Early exit after n steps: {'1': 0.333, '3': 0.333, '8': 0.333}

| Step | Activity | Resources | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2: 1.0 | no |
| 2 | /vgr/pick_up_and_transport | vgr_2: 1.0 | no |
| 3 | /hbw/store_empty_bucket | hbw_2: 1.0 | no |
| 4 | /vgr/pick_up_and_transport | vgr_1: 1.0 | yes |
| 5 | /ov/burn | ov_1: 1.0 | no |
| 6 | /mm/transport_from_to | mm_1: 1.0 | no |
| 7 | /sm/transport | sm_1: 1.0 | no |
| 8 | /pm/punch_gill | pm_1: 1.0 | no |
| 9 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 10 | /hw/human_review | hw_1: 1.0 | no |
| 11 | /hbw/get_empty_bucket | hbw_1: 1.0 | no |
| 12 | /vgr/pick_up_and_transport | vgr_1: 1.0 | yes |
| 13 | /vgr/pick_up_and_transport | vgr_1: 1.0 | no |
| 14 | /hbw/store | hbw_1: 1.0 | no |
