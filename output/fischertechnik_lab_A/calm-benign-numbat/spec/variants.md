# Variants — Fischertechnik Lab A

9 workflow variants with equal probability (1/9 ≈ 0.111). All variants share the canonical warehouse-return terminal sequence: `hbw_1/get_empty_bucket` → `vgr/pick_up_and_transport` → `hbw_1/store`.

## Variant Summary

| Variant | Probability | Steps | Primary Line | Key Processing Activities |
|---|---|---|---|---|
| WF_101 | 0.1333 | 15 | Line 1 | burn, temper, mill, deburr, sort, review |
| WF_102 | 0.1333 | 13 | Line 2 | wt transport, drill, sm transport, dm lower, review |
| WF_103 | 0.1333 | 16 | Line 1 | burn, temper, wt transport, mill, deburr, sm transport, punch_recesses, review |
| WF_104 | 0.0667 | 18 | Cross-line | burn (L2), mill (L2), sort (L2), deburr (L1), sm transport (L1), punch_gill (L1), review |
| WF_105 | 0.1333 | 13 | Line 1 | burn, wt transport, deburr, sort, review |
| WF_108 | 0.0667 | 15 | Line 2 | burn, wt transport, drill, deburr, sort, review |
| WF_109 | 0.0667 | 16 | Line 1 | burn, temper, wt transport, mill, deburr, sm transport, punch_ribbing, review |
| WF_1106 | 0.1333 | 14 | Line 2 | burn, wt transport, mm transport, sm transport, dm cylindrical_drill, review |
| WF_1107 | 0.1333 | 15 | Line 1 | burn, wt transport, drill, sm transport, punch_ribbing, review |

## Detailed Routing Sequences

### WF_101 (Line 1 — Full Process)
| Step | Activity | Resource | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✓ |
| 5 | /ov/burn | ov_1 | — |
| 6 | /ov/temper | ov_1 | — |
| 7 | /mm/mill | mm_1 | — |
| 8 | /mm/deburr | mm_1 | — |
| 9 | /sm/sort | sm_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/get_empty_bucket | hbw_1 | — |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

### WF_102 (Line 2 — Drill & Lower)
| Step | Activity | Resource | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /wt/pick_up_and_transport | wt_2 | — |
| 4 | /mm/drill | mm_2 | — |
| 5 | /sm/transport | sm_2 | — |
| 6 | /dm/lower | dm_2 | — |
| 7 | /hbw/store_empty_bucket | hbw_2 | — |
| 8 | /vgr/pick_up_and_transport | vgr_1 | ✓ |
| 9 | /hw/human_review | hw_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hbw/get_empty_bucket | hbw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/store | hbw_1 | — |

### WF_103 (Line 1 — Burn, Temper, Mill, Punch Recesses)
| Step | Activity | Resource | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✓ |
| 5 | /ov/burn | ov_1 | — |
| 6 | /ov/temper | ov_1 | — |
| 7 | /wt/pick_up_and_transport | wt_1 | — |
| 8 | /mm/mill | mm_1 | — |
| 9 | /mm/deburr | mm_1 | — |
| 10 | /sm/transport | sm_1 | — |
| 11 | /pm/punch_recesses | pm_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hw/human_review | hw_1 | — |
| 14 | /hbw/get_empty_bucket | hbw_1 | — |
| 15 | /vgr/pick_up_and_transport | vgr_1 | — |
| 16 | /hbw/store | hbw_1 | — |

### WF_104 (Cross-line — Two-Stage Design)
| Step | Activity | Resource | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /ov/burn | ov_2 | ✓ |
| 5 | /wt/pick_up_and_transport | wt_2 | — |
| 6 | /mm/mill | mm_2 | — |
| 7 | /sm/sort | sm_2 | — |
| 8 | /vgr/pick_up_and_transport | vgr_2 | — |
| 9 | /vgr/pick_up_and_transport | vgr_1 | — |
| 10 | /wt/pick_up_and_transport | wt_1 | — |
| 11 | /mm/deburr | mm_1 | — |
| 12 | /sm/transport | sm_1 | — |
| 13 | /pm/punch_gill | pm_1 | — |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hw/human_review | hw_1 | — |
| 16 | /hbw/get_empty_bucket | hbw_1 | — |
| 17 | /vgr/pick_up_and_transport | vgr_1 | — |
| 18 | /hbw/store | hbw_1 | — |

### WF_105 (Line 1 — Burn, Deburr, Sort)
| Step | Activity | Resource | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✓ |
| 5 | /ov/burn | ov_1 | — |
| 6 | /wt/pick_up_and_transport | wt_1 | — |
| 7 | /mm/deburr | mm_1 | — |
| 8 | /sm/sort | sm_1 | — |
| 9 | /vgr/pick_up_and_transport | vgr_1 | — |
| 10 | /hw/human_review | hw_1 | — |
| 11 | /hbw/get_empty_bucket | hbw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/store | hbw_1 | — |

### WF_108 (Line 2 — Burn, Drill, Deburr, Sort)
| Step | Activity | Resource | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /ov/burn | ov_2 | ✓ |
| 5 | /wt/pick_up_and_transport | wt_2 | — |
| 6 | /mm/drill | mm_2 | — |
| 7 | /mm/deburr | mm_2 | — |
| 8 | /sm/sort | sm_2 | — |
| 9 | /vgr/pick_up_and_transport | vgr_2 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/get_empty_bucket | hbw_1 | — |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

### WF_109 (Line 1 — Burn, Temper, Mill, Punch Ribbing)
| Step | Activity | Resource | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✓ |
| 5 | /ov/burn | ov_1 | — |
| 6 | /ov/temper | ov_1 | — |
| 7 | /wt/pick_up_and_transport | wt_1 | — |
| 8 | /mm/mill | mm_1 | — |
| 9 | /mm/deburr | mm_1 | — |
| 10 | /sm/transport | sm_1 | — |
| 11 | /pm/punch_ribbing | pm_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hw/human_review | hw_1 | — |
| 14 | /hbw/get_empty_bucket | hbw_1 | — |
| 15 | /vgr/pick_up_and_transport | vgr_1 | — |
| 16 | /hbw/store | hbw_1 | — |

### WF_1106 (Line 2 — Burn, Transport, Cylindrical Drill)
| Step | Activity | Resource | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /ov/burn | ov_2 | — |
| 4 | /wt/pick_up_and_transport | wt_2 | — |
| 5 | /hbw/get_empty_bucket | hbw_1 | — |
| 6 | /mm/transport_from_to | mm_2 | — |
| 7 | /sm/transport | sm_2 | — |
| 8 | /dm/cylindrical_drill | dm_2 | — |
| 9 | /vgr/pick_up_and_transport | vgr_1 | — |
| 10 | /hw/human_review | hw_1 | — |
| 11 | /vgr/pick_up_and_transport | vgr_1 | — |
| 12 | /hbw/get_empty_bucket | hbw_1 | — |
| 13 | /vgr/pick_up_and_transport | vgr_1 | — |
| 14 | /hbw/store | hbw_1 | — |

### WF_1107 (Line 1 — Burn, Drill, Punch Ribbing)
| Step | Activity | Resource | Concurrent |
|---|---|---|---|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✓ |
| 5 | /ov/burn | ov_1 | — |
| 6 | /wt/pick_up_and_transport | wt_1 | — |
| 7 | /mm/drill | mm_1 | — |
| 8 | /sm/transport | sm_1 | — |
| 9 | /pm/punch_ribbing | pm_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/get_empty_bucket | hbw_1 | — |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

## Notes

- **Concurrent steps** (marked ✓): The next step is requested before the previous releases its resource. Modelled as `concurrent_with_previous: true` in the spec.
- **WF_104 cross-line routing**: Two-stage design — first stage on line 2 resources (ov_2, wt_2, mm_2, sm_2), handoff via vgr_2→vgr_1, second stage on line 1 resources (wt_1, mm_1, sm_1, pm_1).
- **VGR role assignment**: vgr_2 performs the first transport after hbw_2 unload; vgr_1 performs subsequent transports. Cross-line variants (WF_104, WF_108) have vgr_2 perform additional line-2 transports before handoff.
- **Canonical terminal sequence**: All variants end with `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`.
