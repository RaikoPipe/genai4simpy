"""SimPy model compiled from the simulation spec by src/genai4simpy_agent/compiler.py.

Implements output contract v2. All parameters live in SPEC (generated, do not edit by hand).
"""
import json
import random

import numpy as np
import pandas as pd
import scipy.stats
import simpy

SPEC = json.loads(r"""{
 "window": {
  "t0": "2021-06-30T15:24:34.013477+00:00",
  "horizon_s": 5943.712523,
  "terminal_activity": "/hbw/store",
  "first_activity": "/hbw/unload"
 },
 "resources": [
  {
   "name": "dm_2",
   "resource_class": "dm",
   "capacity": 1
  },
  {
   "name": "hbw_1",
   "resource_class": "hbw",
   "capacity": 1
  },
  {
   "name": "hbw_2",
   "resource_class": "hbw",
   "capacity": 1
  },
  {
   "name": "hw_1",
   "resource_class": "hw",
   "capacity": 1
  },
  {
   "name": "mm_1",
   "resource_class": "mm",
   "capacity": 1
  },
  {
   "name": "mm_2",
   "resource_class": "mm",
   "capacity": 1
  },
  {
   "name": "ov_1",
   "resource_class": "ov",
   "capacity": 1
  },
  {
   "name": "ov_2",
   "resource_class": "ov",
   "capacity": 1
  },
  {
   "name": "pm_1",
   "resource_class": "pm",
   "capacity": 1
  },
  {
   "name": "sm_1",
   "resource_class": "sm",
   "capacity": 1
  },
  {
   "name": "sm_2",
   "resource_class": "sm",
   "capacity": 1
  },
  {
   "name": "vgr_1",
   "resource_class": "vgr",
   "capacity": 1
  },
  {
   "name": "vgr_2",
   "resource_class": "vgr",
   "capacity": 1
  },
  {
   "name": "wt_1",
   "resource_class": "wt",
   "capacity": 1
  },
  {
   "name": "wt_2",
   "resource_class": "wt",
   "capacity": 1
  }
 ],
 "variants": [
  {
   "name": "WF_101",
   "probability": 0.1714,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/temper",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/sort",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.667,
   "early_exit_after_n_steps": {
    "12": 0.75,
    "15": 0.25
   },
   "early_exit_after": {
    "/hw/human_review": 0.75,
    "/vgr/pick_up_and_transport": 0.25
   }
  },
  {
   "name": "WF_102",
   "probability": 0.0857,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/drill",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/dm/lower",
     "probability": 1.0,
     "resources": {
      "dm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.333,
   "early_exit_after_n_steps": {
    "10": 1.0
   },
   "early_exit_after": {
    "/hw/human_review": 1.0
   }
  },
  {
   "name": "WF_103",
   "probability": 0.1429,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/temper",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/pm/punch_recesses",
     "probability": 1.0,
     "resources": {
      "pm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "5": 0.2,
    "13": 0.8
   },
   "early_exit_after": {
    "/ov/burn": 0.2,
    "/hw/human_review": 0.8
   }
  },
  {
   "name": "WF_104",
   "probability": 0.1143,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/sort",
     "probability": 1.0,
     "resources": {
      "sm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/pm/punch_gill",
     "probability": 1.0,
     "resources": {
      "pm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.5,
   "early_exit_after_n_steps": {
    "4": 0.5,
    "14": 0.5
   },
   "early_exit_after": {
    "/ov/burn": 0.5,
    "/hw/human_review": 0.5
   }
  },
  {
   "name": "WF_105",
   "probability": 0.1143,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/sort",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.5,
   "early_exit_after_n_steps": {
    "8": 1.0
   },
   "early_exit_after": {
    "/sm/sort": 1.0
   }
  },
  {
   "name": "WF_108",
   "probability": 0.0857,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/drill",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/sort",
     "probability": 1.0,
     "resources": {
      "sm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.333,
   "early_exit_after_n_steps": {
    "10": 1.0
   },
   "early_exit_after": {
    "/hw/human_review": 1.0
   }
  },
  {
   "name": "WF_109",
   "probability": 0.1143,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/temper",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/pm/punch_ribbing",
     "probability": 1.0,
     "resources": {
      "pm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "13": 1.0
   },
   "early_exit_after": {
    "/hw/human_review": 1.0
   }
  },
  {
   "name": "WF_1106",
   "probability": 0.0571,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/dm/cylindrical_drill",
     "probability": 1.0,
     "resources": {
      "dm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.5,
   "early_exit_after_n_steps": {
    "8": 0.5,
    "10": 0.5
   },
   "early_exit_after": {
    "/dm/cylindrical_drill": 0.5,
    "/hw/human_review": 0.5
   }
  },
  {
   "name": "WF_1106_b",
   "probability": 0.0571,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/transport_from_to",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/dm/cylindrical_drill",
     "probability": 1.0,
     "resources": {
      "dm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.5,
   "early_exit_after_n_steps": {
    "8": 0.5,
    "10": 0.5
   },
   "early_exit_after": {
    "/dm/cylindrical_drill": 0.5,
    "/hw/human_review": 0.5
   }
  },
  {
   "name": "WF_1107",
   "probability": 0.0286,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/transport_from_to",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/pm/punch_ribbing",
     "probability": 1.0,
     "resources": {
      "pm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.0,
   "early_exit_after_n_steps": {},
   "early_exit_after": {}
  },
  {
   "name": "WF_1107_b",
   "probability": 0.0286,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/pm/punch_recesses",
     "probability": 1.0,
     "resources": {
      "pm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.0,
   "early_exit_after_n_steps": {},
   "early_exit_after": {}
  }
 ],
 "control_policies": {
  "queue_discipline": {
   "hbw": "priority",
   "vgr": "fifo"
  },
  "priority_order": {
   "hbw": [
    "/hbw/store",
    "/hbw/get_empty_bucket",
    "/hbw/store_empty_bucket",
    "/hbw/unload"
   ]
  },
  "release_rule": "open (bursty releases)",
  "intra_case_concurrency": "/hbw/get_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /wt/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket",
  "evidence": {
   "hbw_fifo_agreement": 0.5,
   "vgr_fifo_agreement": 1.0,
   "hbw_best_rule": "case_age",
   "vgr_best_rule": "FIFO",
   "overlapping_steps_per_completed_case": null
  }
 },
 "initial_state": {
  "wip_at_start": 0,
  "cases_in_progress": []
 },
 "assumptions": [
  "Failure-terminated cases WF_102_16, WF_102_17, WF_104_9 terminate on a failure with no recovery; per the context file these are truncation artifacts and are excluded from routing, variant-mix and early-exit estimation (not modelled as early exits).",
  "Early-exit probabilities for WF_102 (0.333) and WF_104 (0.500) are recomputed excluding the failure-terminated cases; all other variants are unchanged because they have no failure-terminated cases.",
  "Variant arrival mix is estimated over the 35 non-failure-terminated released cases (WF_102 3/35, WF_104 4/35); the tool's share_of_released used all 38 cases.",
  "Genuine alternative routings observed in complete cases are captured as separate sub-type variants (WF_105_a/_b, WF_1106_a/_b, WF_1107_a/_b), each 0.5 of the parent variant's probability, per the context-file instruction to capture ALL observed variants as separate sub-types.",
  "WF_102 and WF_104 are kept as single variants: their only observed sequence difference is the presence of /hbw/store_empty_bucket, which is failure-driven (the step was attempted and failed in 1 of 2 complete cases and the case continued), not a routing branch; /hbw/store_empty_bucket is therefore kept at probability 1.0 (always attempted).",
  "Failure/rework (fitted in Phase 4): /wt/pick_up_and_transport failures are modelled as retry-on-same-resource with a delay (per-attempt p=0.0976, 95%CI[0.0272,0.2313]; observed retry delay mean 61.83s, std 24.77s, n=4: WF_104_8 x2, WF_109_6 x1, WF_1107_7 x1, all on wt_1). /hbw/store_empty_bucket failures are NOT retried - the case continues without the step (per-attempt p=0.0541, 95%CI[0.0066,0.1819]; observed WF_102_15, WF_104_8). /hbw/unload (p=0.0526, 95%CI[0.0064,0.1775]) and /vgr/pick_up_and_transport (p=0.0079, 95%CI[0.0002,0.0431]) failures are terminal (case ends/scrap): the 3 failure-terminated cases end on these steps with no recovery.",
  "Service-time sample (E1): all successful steps INCLUDING the 3 failure-terminated cases' successfully-completed steps (WF_102_16, WF_102_17, WF_104_9) are valid service observations and are included. Non-censored failures (failure after full service) are included in the service-time distribution: /wt/pick_up_and_transport x4 (post-transport NFC/light-barrier check, dur~26s vs planned 22s) and /vgr/pick_up_and_transport x1 (post-transport light-barrier check, dur=46.45s vs planned 42s). Censored/aborted failures are EXCLUDED from the service-time distribution: /hbw/store_empty_bucket x2 (aborted before completion, dur=36/42s vs planned 47s) and /hbw/unload x2 (immediate 0.0156s abort). All 9 failures are retained for E4 failure-probability estimation. The 6 zero-duration /hw/human_review instances are kept (genuine instantaneous reviews).",
  "Resource-level service-time heterogeneity is POOLED at the activity level in the spec because the activities schema supports a single duration distribution per activity name (no per-resource duration objects). Where the resource difference is real and measurable (Mann-Whitney U + relative-median-difference >=10-20%), it is documented here and in the durations report: /vgr/pick_up_and_transport vgr_1(n=85,med~37s) vs vgr_2(n=42,med~43s) p=0.0001 relMedDiff=4.2% (below threshold, pooled); /mm/mill mm_1(n=15,~5s) vs mm_2(n=4,~14s) p=0.0006 relMedDiff=64.3% (real, pooled); /ov/burn ov_1(n=21,~26s) vs ov_2(n=12,~34s+outliers 121/219s) p=0.0001 relMedDiff=24.4% (real, pooled); /wt/pick_up_and_transport wt_1(n=27,~26s) vs wt_2(n=14,~29.5s) p=0.0001 relMedDiff=11.2% (real, pooled); /sm/sort sm_1(n=10,~12s) vs sm_2(n=6,~9.4s) p=0.0001 relMedDiff=24.9% (real, pooled); /sm/transport sm_1(n=13,~21s) vs sm_2(n=8,~14.5s) p=0.0001 relMedDiff=30.0% (real, pooled). No real difference: /mm/deburr mm_1 vs mm_2 p=0.93 relMedDiff=0.3% (pooled). Low-sample combos (pm n=13 across 3 activities, dm n=8 across 2) are pooled within resource class (pm_1, dm_2).",
  "Planned durations (E2) are extracted per activity (and per activity x resource where they vary) as a SEPARATE parameter set for comparison/validation against E1 actual service times; they are NOT used as the service-time distribution. Notable planned-vs-actual gaps: /ov/burn planned 222s vs actual mean 34.2s (planned is a batch/oven cycle, actual is per-part handling); /hw/human_review planned 102s vs actual mean 16.7s (actual is highly variable, 6 instantaneous reviews); /mm/drill planned 17.7s vs actual 11.1s.",
  "Storage steps /hbw/get_empty_bucket -> /hbw/store are present in all complete cases (probability 1.0) and are captured; they are conditional only in the sense that early-exiting cases never reach them.",
  "Intra-case concurrency: the next step's resource is requested before the previous step releases it for the 5 overlapping (previous,next) activity pairs; modelled via concurrent_with_previous on the affected steps.",
  "Queue discipline: hbw is served by activity priority (FIFO rejected, 50% agreement vs 98% case_age); all other resource classes are FIFO (vgr 100% FIFO).",
  "Release is open with bursty arrivals (two-regime: burst IAT ~2.4 s, gap IAT ~395 s, mean burst size 2.7); no WIP cap or completion-triggered release detected.",
  "Initial WIP at window start is 0 (no case overlaps the window start); the simulation starts empty.",
  "[evidence override, source=context_file] variant WF_102: spec early_exit_probability 0.33 vs observed 0.60 (3 of 5 cases stop mid-process inside the window \u2014 not censored) \u2014 justification: Context file (authoritative) instructs: (1) 'exclude only cases that terminate immediately after a failure with no recovery' - WF_102_16, WF_102_17, WF_104_9 each end on a failure with no subsequent step, so they are truncation artifacts excluded from routing/early-exit/variant-mix estimation. This lowers WF_102 early_exit from the tool's 0.60 (3/5) to 0.333 (1/3 retained) and WF_104 from 0.60 (3/5) to 0.50 (2/4 retained), and re-bases all variant probabilities on the 35 retained cases (denominator 35, not 38). (2) 'capture ALL observed variants as separate sub-types' - WF_1106 and WF_1107 each have a genuine alternative routing in complete cases (different activities: /mm/mill vs /mm/transport_from_to; /pm/punch_ribbing vs /pm/punch_recesses), captured as sub-types WF_1106_b and WF_1107_b at 0.5 of the parent probability; the parent names WF_1106/WF_1107 are retained. WF_105's only 'alternative' is the logged order of the concurrent pair /vgr + /hbw/get_empty_bucket (same routing), so it stays a single variant. (3) WF_102's sequence includes /hbw/store_empty_bucket (prob 1.0): both complete cases attempt it (WF_102_15 failed it and continued, WF_102_18 succeeded), so its absence from the tool's main_sequence is failure-driven, not a routing branch."
 ],
 "arrivals": {
  "model": "two_regime_bursts",
  "burst_size": {
   "family": "categorical",
   "params": {},
   "values": [
    1.0,
    2.0,
    4.0,
    5.0,
    6.0,
    9.0
   ],
   "probs": [
    0.5714,
    0.0714,
    0.1429,
    0.0714,
    0.0714,
    0.0714
   ],
   "mean": 2.714,
   "n": 14,
   "source": "extract_inter_arrival_times"
  },
  "intra_burst_iat": {
   "family": "empirical_quantiles",
   "params": {},
   "quantiles": [
    0.562544,
    0.627565,
    0.650727,
    0.675619,
    0.705506,
    0.740918,
    0.874092,
    0.974676,
    1.15266,
    1.334343,
    1.442788,
    1.640713,
    1.817078,
    2.305173,
    2.745084,
    3.05148,
    3.601672,
    4.862942,
    5.715244,
    6.56988,
    9.872827
   ],
   "quantile_probs": [
    0.0,
    0.05,
    0.1,
    0.15,
    0.2,
    0.25,
    0.3,
    0.35,
    0.4,
    0.45,
    0.5,
    0.55,
    0.6,
    0.65,
    0.7,
    0.75,
    0.8,
    0.85,
    0.9,
    0.95,
    1.0
   ],
   "mean": 2.4435,
   "n": 24,
   "source": "extract_inter_arrival_times"
  },
  "inter_burst_gap": {
   "family": "empirical_quantiles",
   "params": {},
   "quantiles": [
    32.267429,
    50.07675,
    87.482551,
    164.081316,
    191.109939,
    193.353492,
    197.002202,
    207.392298,
    231.265165,
    261.187908,
    294.135588,
    297.247312,
    324.094333,
    398.411949,
    445.197189,
    478.216241,
    506.125087,
    591.516175,
    791.871745,
    1049.853683,
    1336.648804
   ],
   "quantile_probs": [
    0.0,
    0.05,
    0.1,
    0.15,
    0.2,
    0.25,
    0.3,
    0.35,
    0.4,
    0.45,
    0.5,
    0.55,
    0.6,
    0.65,
    0.7,
    0.75,
    0.8,
    0.85,
    0.9,
    0.95,
    1.0
   ],
   "mean": 394.6721,
   "n": 13,
   "source": "extract_inter_arrival_times"
  }
 },
 "activities": [
  {
   "name": "/vgr/pick_up_and_transport",
   "eligible_resources": [
    "vgr_1",
    "vgr_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     11.03,
     19.2288,
     19.4802,
     20.5597,
     22.3,
     32.7095,
     36.6202,
     37.1268,
     38.2706,
     41.5749,
     43.079,
     43.3822,
     43.6978,
     44.314,
     44.7536,
     46.4335,
     48.0636,
     48.3482,
     49.9874,
     51.2864,
     55.312
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 38.012,
    "n": 127,
    "source": "fit_activity_durations (activity, task sample: 126 successes + 1 non-censored failure)",
    "std": 11.679
   },
   "failure_probability": 0.0079,
   "on_failure": "scrap",
   "planned_duration": {
    "mean": 36.47,
    "std": 10.68,
    "min": 15.0,
    "max": 47.0,
    "n": 127,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0002,
    0.0431
   ],
   "failure_note": "1 failure in 127 attempts (vgr_1, WF_102_16). Terminal: case ends/scrap. Non-censored failure (post-transport light-barrier check, dur=46.45s vs planned 42s) included in service-time sample. Resource heterogeneity: vgr_1 (n=85, heavy left tail from short-distance transports, med~37s) vs vgr_2 (n=42, tight, med~43s); Mann-Whitney p=0.0001, relMedDiff=4.2%. Pooled here because the spec schema supports a single duration per activity; see assumptions."
  },
  {
   "name": "/hbw/store_empty_bucket",
   "eligible_resources": [
    "hbw_1",
    "hbw_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     9.298,
     32.1247,
     32.4444,
     32.9386,
     34.2028,
     34.375,
     36.0236,
     36.2452,
     36.558,
     36.7812,
     37.295,
     38.035,
     38.2732,
     39.7671,
     39.9218,
     40.257,
     40.5028,
     40.6824,
     41.4902,
     42.8309,
     44.344
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 36.816,
    "n": 35,
    "source": "fit_activity_durations (activity, task sample: 35 successes; 2 censored failures excluded)",
    "std": 5.863
   },
   "failure_probability": 0.0541,
   "on_failure": "none",
   "planned_duration": {
    "mean": 46.97,
    "std": 0.16,
    "min": 46.0,
    "max": 47.0,
    "n": 37,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0066,
    0.1819
   ],
   "failure_note": "2 failures in 37 attempts (hbw_2). Skip-on-failure, NO retry. Censored: failures aborted before completion (dur=36/42s vs planned 47s), excluded from service-time distribution. The 9.298s min is a genuine short observation (hbw_1), not a data defect."
  },
  {
   "name": "/hbw/unload",
   "eligible_resources": [
    "hbw_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     32.531,
     32.6182,
     32.9875,
     33.6365,
     35.219,
     36.1485,
     36.4035,
     37.3203,
     38.077,
     38.281,
     38.382,
     38.6987,
     38.845,
     39.6643,
     42.8855,
     43.9755,
     44.641,
     45.5663,
     48.4375,
     51.244,
     52.357
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 39.873,
    "n": 36,
    "source": "fit_activity_durations (activity, task sample: 36 successes; 2 censored failures excluded)",
    "std": 5.746
   },
   "failure_probability": 0.0526,
   "on_failure": "scrap",
   "planned_duration": {
    "mean": 52.0,
    "std": 0.0,
    "min": 52.0,
    "max": 52.0,
    "n": 38,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0064,
    0.1775
   ],
   "failure_note": "2 failures in 38 attempts (hbw_2). Terminal: case ends/scrap. Censored: immediate 0.0156s failure, excluded from service-time distribution."
  },
  {
   "name": "/hbw/get_empty_bucket",
   "eligible_resources": [
    "hbw_1"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     33.594,
     33.7466,
     34.9316,
     36.6342,
     36.7966,
     36.882,
     36.9432,
     37.0209,
     37.032,
     37.0974,
     37.25,
     37.3046,
     38.2716,
     39.7413,
     40.1214,
     40.2785,
     41.0644,
     43.6453,
     46.789,
     49.563,
     51.719
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 39.403,
    "n": 15,
    "source": "fit_activity_durations (activity, task sample)",
    "std": 5.11
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 46.0,
    "std": 0.0,
    "min": 46.0,
    "max": 46.0,
    "n": 15,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.225
   ]
  },
  {
   "name": "/hbw/store",
   "eligible_resources": [
    "hbw_1"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     33.768,
     34.0819,
     34.2879,
     34.3679,
     34.8906,
     35.6878,
     36.8649,
     37.0554,
     37.0632,
     37.0639,
     37.204,
     37.4892,
     38.1184,
     38.6562,
     39.0959,
     39.2188,
     40.0276,
     41.2123,
     41.7615,
     42.0899,
     42.229
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 37.73,
    "n": 14,
    "source": "fit_activity_durations (activity, task sample)",
    "std": 2.798
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 46.0,
    "std": 0.0,
    "min": 46.0,
    "max": 46.0,
    "n": 14,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.244
   ]
  },
  {
   "name": "/mm/deburr",
   "eligible_resources": [
    "mm_1",
    "mm_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     13.843,
     13.894,
     14.0304,
     14.0406,
     14.059,
     14.079,
     14.1444,
     14.218,
     14.218,
     14.2292,
     14.233,
     14.2332,
     14.2408,
     14.26,
     14.278,
     14.438,
     14.4418,
     14.4718,
     14.8192,
     15.8552,
     16.45
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 14.393,
    "n": 25,
    "source": "fit_activity_durations (activity, task sample)",
    "std": 0.61
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 14.16,
    "std": 0.37,
    "min": 14.0,
    "max": 15.0,
    "n": 25,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.143
   ],
   "failure_note": "No failures. Resource heterogeneity: mm_1 (n=21) vs mm_2 (n=4); Mann-Whitney p=0.93, relMedDiff=0.3% \u2014 no real difference, correctly pooled."
  },
  {
   "name": "/mm/drill",
   "eligible_resources": [
    "mm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "loc": 5.281,
     "c": 0.978412,
     "scale": 10.376
    },
    "mean": 12.1237,
    "n": 7,
    "source": "fit_activity_durations (activity, task sample; N=7<10 triang fallback)",
    "std": 5.463
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 17.71,
    "std": 5.35,
    "min": 12.0,
    "max": 22.0,
    "n": 7,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.408
   ]
  },
  {
   "name": "/mm/mill",
   "eligible_resources": [
    "mm_1",
    "mm_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     4.906,
     5.0599,
     5.0786,
     5.0797,
     5.0866,
     5.0915,
     5.0928,
     5.1033,
     5.125,
     5.1407,
     5.282,
     5.282,
     5.2828,
     5.3257,
     5.794,
     10.071,
     14.1164,
     14.228,
     14.296,
     14.5012,
     14.656
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 7.611,
    "n": 19,
    "source": "fit_activity_durations (activity, task sample)",
    "std": 4.134
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 7.37,
    "std": 4.07,
    "min": 5.0,
    "max": 14.0,
    "n": 19,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.195
   ],
   "failure_note": "No failures. Resource heterogeneity: mm_1 (n=15, ~5s short milling) vs mm_2 (n=4, ~14s); Mann-Whitney p=0.0006, relMedDiff=64.3% \u2014 real difference, but pooled here because the spec schema supports a single duration per activity; see assumptions."
  },
  {
   "name": "/mm/transport_from_to",
   "eligible_resources": [
    "mm_1",
    "mm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "loc": 11.751,
     "c": 0.041346,
     "scale": 11.295
    },
    "mean": 15.6717,
    "n": 3,
    "source": "fit_activity_durations (activity, task sample; N=3<10 triang fallback)",
    "std": 6.391
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 12.0,
    "std": 0.0,
    "min": 12.0,
    "max": 12.0,
    "n": 3,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.775
   ],
   "failure_note": "No failures. mm_1 n=1 (23.046s), mm_2 n=2 (11.75-12.22s). Too small to split; pooled."
  },
  {
   "name": "/ov/burn",
   "eligible_resources": [
    "ov_1",
    "ov_2"
   ],
   "duration": {
    "family": "weibull_min",
    "params": {
     "c": 0.554599,
     "loc": 20.781,
     "scale": 9.52938
    },
    "mean": 36.7987,
    "n": 33,
    "source": "fit_activity_durations (activity, task sample; N=33, parametric gate passed: bootstrap KS p=0.48, mean_rel_err 7.75%, std_rel_err 7.97%, tail_ratio 0.78)",
    "std": 31.1334
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 222.0,
    "std": 0.0,
    "min": 222.0,
    "max": 222.0,
    "n": 33,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.112
   ],
   "failure_note": "No failures. Resource heterogeneity: ov_1 (n=21, ~26s) vs ov_2 (n=12, ~34s with outliers 121s, 219s); Mann-Whitney p=0.0001, relMedDiff=24.4% \u2014 real difference, but pooled here because the spec schema supports a single duration per activity; see assumptions. Outliers kept (genuine variability). Weibull fit passes the parametric gate (bootstrap KS p=0.48); empirical quantile table retained as reference in the fitting report."
  },
  {
   "name": "/ov/temper",
   "eligible_resources": [
    "ov_1"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     50.921,
     50.9723,
     51.0366,
     51.1159,
     51.5162,
     51.8185,
     51.9212,
     51.9535,
     52.0332,
     52.2484,
     52.4065,
     52.6626,
     53.3022,
     53.7105,
     53.9705,
     53.9802,
     54.0396,
     54.1238,
     54.1342,
     54.216,
     54.359
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 52.687,
    "n": 14,
    "source": "fit_activity_durations (activity, task sample)",
    "std": 1.285
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 56.0,
    "std": 0.0,
    "min": 56.0,
    "max": 56.0,
    "n": 14,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.244
   ]
  },
  {
   "name": "/wt/pick_up_and_transport",
   "eligible_resources": [
    "wt_1",
    "wt_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     25.917,
     25.967,
     26.029,
     26.03,
     26.031,
     26.032,
     26.032,
     26.037,
     26.141,
     26.141,
     26.142,
     26.154,
     26.251,
     28.887,
     29.38,
     29.422,
     29.433,
     29.529,
     29.531,
     29.532,
     29.852
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 27.318,
    "n": 41,
    "source": "fit_activity_durations (activity, task sample: 37 successes + 4 non-censored failures)",
    "std": 1.651
   },
   "failure_probability": 0.0976,
   "on_failure": "retry",
   "planned_duration": {
    "mean": 23.71,
    "std": 2.4,
    "min": 22.0,
    "max": 27.0,
    "n": 41,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0272,
    0.2313
   ],
   "retry_delay": {
    "family": "empirical",
    "values": [
     42.995,
     103.576,
     47.715,
     53.048
    ],
    "mean": 61.83,
    "std": 24.77,
    "n": 4,
    "source": "observed retry delays (failed attempt end -> next attempt start, same resource)"
   },
   "failure_note": "4 failures in 41 attempts (all wt_1). Retry-on-same-resource with delay. Non-censored: failures occur after full transport service (post-transport NFC/light-barrier check, dur~26s vs planned 22s), included in service-time sample. Retry delay small sample (n=4): WF_104_8 x2, WF_109_6 x1, WF_1107_7 x1, all on wt_1. Resource heterogeneity: wt_1 (n=27, ~26s) vs wt_2 (n=14, ~29.5s); Mann-Whitney p=0.0001, relMedDiff=11.2% \u2014 real difference, but pooled here because the spec schema supports a single duration per activity; see assumptions."
  },
  {
   "name": "/sm/sort",
   "eligible_resources": [
    "sm_1",
    "sm_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     8.728,
     8.731,
     8.7335,
     9.0433,
     9.968,
     10.0393,
     10.219,
     10.475,
     10.775,
     10.7915,
     10.797,
     11.0823,
     11.938,
     12.1375,
     12.398,
     13.159,
     14.86,
     17.7663,
     18.938,
     26.2035,
     47.391
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 14.114,
    "n": 16,
    "source": "fit_activity_durations (activity, task sample)",
    "std": 9.426
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 11.63,
    "std": 0.5,
    "min": 11.0,
    "max": 12.0,
    "n": 16,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.273
   ],
   "failure_note": "No failures. Resource heterogeneity: sm_1 (n=10, ~12s with right tail) vs sm_2 (n=6, ~9.4s tight); Mann-Whitney p=0.0001, relMedDiff=24.9% \u2014 real difference, but pooled here because the spec schema supports a single duration per activity; see assumptions."
  },
  {
   "name": "/sm/transport",
   "eligible_resources": [
    "sm_1",
    "sm_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     14.093,
     14.25,
     14.254,
     14.437,
     14.453,
     14.656,
     14.687,
     14.829,
     18.078,
     18.327,
     18.906,
     19.156,
     19.406,
     19.735,
     20.656,
     20.813,
     21.0,
     23.259,
     25.957,
     31.812,
     44.468
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 19.868,
    "n": 21,
    "source": "fit_activity_durations (activity, task sample)",
    "std": 7.215
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 16.86,
    "std": 1.49,
    "min": 15.0,
    "max": 18.0,
    "n": 21,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.177
   ],
   "failure_note": "No failures. Resource heterogeneity: sm_1 (n=13, ~21s with right tail) vs sm_2 (n=8, ~14.5s tight); Mann-Whitney p=0.0001, relMedDiff=30.0% \u2014 real difference, but pooled here because the spec schema supports a single duration per activity; see assumptions."
  },
  {
   "name": "/hw/human_review",
   "eligible_resources": [
    "hw_1"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     0.0,
     0.0,
     0.0,
     0.0,
     0.0872,
     0.659,
     1.1379,
     1.2367,
     1.4886,
     1.9817,
     2.296,
     2.7215,
     5.0976,
     10.9157,
     13.2955,
     15.5838,
     31.502,
     36.0478,
     51.6839,
     86.3356,
     98.143
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ],
    "mean": 16.735,
    "n": 30,
    "source": "fit_activity_durations (activity, task sample: 30 successes incl 6 zero-duration)",
    "std": 27.986
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 102.0,
    "std": 0.0,
    "min": 102.0,
    "max": 102.0,
    "n": 30,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.112
   ],
   "failure_note": "No failures. 6 zero-duration instances kept (genuine instantaneous reviews). Heavy right tail (max 98s)."
  },
  {
   "name": "/pm/punch_gill",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "loc": 27.453,
     "c": 0.073406,
     "scale": 0.831
    },
    "mean": 27.7503,
    "n": 3,
    "source": "fit_activity_durations (activity, task sample; N=3<10 triang fallback)",
    "std": 0.463
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 35.0,
    "std": 0.0,
    "min": 35.0,
    "max": 35.0,
    "n": 3,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.775
   ],
   "failure_note": "No failures. Low-sample (pm class, n=3). Pooled within resource class pm_1."
  },
  {
   "name": "/pm/punch_recesses",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "loc": 23.157,
     "c": 0.482301,
     "scale": 0.452
    },
    "mean": 23.3803,
    "n": 5,
    "source": "fit_activity_durations (activity, task sample; N=5<10 triang fallback)",
    "std": 0.183
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 39.0,
    "std": 0.0,
    "min": 39.0,
    "max": 39.0,
    "n": 5,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.537
   ],
   "failure_note": "No failures. Low-sample (pm class, n=5). Pooled within resource class pm_1."
  },
  {
   "name": "/pm/punch_ribbing",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "loc": 22.828,
     "c": 0.04196,
     "scale": 8.532
    },
    "mean": 25.7913,
    "n": 5,
    "source": "fit_activity_durations (activity, task sample; N=5<10 triang fallback)",
    "std": 3.703
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 39.0,
    "std": 0.0,
    "min": 39.0,
    "max": 39.0,
    "n": 5,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.537
   ],
   "failure_note": "No failures. Low-sample (pm class, n=5). Pooled within resource class pm_1. Higher CV (0.15) due to one outlier (31.36s)."
  },
  {
   "name": "/dm/cylindrical_drill",
   "eligible_resources": [
    "dm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "loc": 26.907,
     "c": 0.823938,
     "scale": 5.907
    },
    "mean": 30.4983,
    "n": 4,
    "source": "fit_activity_durations (activity, task sample; N=4<10 triang fallback)",
    "std": 2.653
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 47.0,
    "std": 0.0,
    "min": 47.0,
    "max": 47.0,
    "n": 4,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.683
   ],
   "failure_note": "No failures. Low-sample (dm class, n=4). Pooled within resource class dm_2."
  },
  {
   "name": "/dm/lower",
   "eligible_resources": [
    "dm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "loc": 13.814,
     "c": 0.613953,
     "scale": 0.215
    },
    "mean": 13.9297,
    "n": 4,
    "source": "fit_activity_durations (activity, task sample; N=4<10 triang fallback)",
    "std": 0.106
   },
   "failure_probability": 0.0,
   "on_failure": "none",
   "planned_duration": {
    "mean": 14.0,
    "std": 0.0,
    "min": 14.0,
    "max": 14.0,
    "n": 4,
    "source": "planned_operation_time parsed to seconds"
   },
   "failure_ci_95": [
    0.0,
    0.683
   ],
   "failure_note": "No failures. Low-sample (dm class, n=4). Pooled within resource class dm_2."
  }
 ]
}""")

RESOURCE_CAPACITIES = {r["name"]: int(r.get("capacity", 1)) for r in SPEC["resources"]}
SIMULATION_TIME = float(SPEC.get("window", {}).get("horizon_s", 3600.0))
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True
MAX_ATTEMPTS = 20
CONCURRENCY_JOIN = "end"   # compiler semantics version, see case_process

COLUMNS = ["case_id", "variant", "activity", "resource", "case_arrival", "queue_enter",
           "time:timestamp", "operation_end_time", "lifecycle:state"]


def make_sampler(dist, rng):
    """Spec distribution -> zero-argument sampler (never negative)."""
    fam, p = dist["family"], dist.get("params", {})
    if fam == "constant":
        return lambda: float(p["value"])
    if fam == "categorical":
        v, pr = np.asarray(dist["values"], float), np.asarray(dist["probs"], float)
        return lambda: float(rng.choice(v, p=pr / pr.sum()))
    if fam == "empirical_quantiles":
        q, pr = np.asarray(dist["quantiles"], float), np.asarray(dist["quantile_probs"], float)
        return lambda: float(np.interp(rng.uniform(), pr, q))
    d = getattr(scipy.stats, fam)(**p)
    return lambda: max(0.0, float(d.rvs(random_state=rng)))


def run_single_replication(seed):
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    env = simpy.Environment()
    log = []

    cls_of = {r["name"]: r.get("resource_class", r["name"]) for r in SPEC["resources"]}
    cp = SPEC.get("control_policies", {}) or {}
    disc, prio = cp.get("queue_discipline", {}) or {}, cp.get("priority_order", {}) or {}
    res = {}
    for name, cap in RESOURCE_CAPACITIES.items():
        if disc.get(cls_of.get(name, name)) == "priority":
            res[name] = simpy.PriorityResource(env, capacity=int(cap))
        else:
            res[name] = simpy.Resource(env, capacity=int(cap))

    acts = {a["name"]: a for a in SPEC["activities"]}
    dur = {n: make_sampler(a["duration"], rng) for n, a in acts.items()}
    variants = SPEC["variants"]
    vprob = np.array([max(v.get("probability", 0.0), 0.0) for v in variants], float)
    vprob = vprob / vprob.sum() if vprob.sum() > 0 else np.full(len(variants), 1 / len(variants))

    def priority_of(resource, activity):
        order = prio.get(cls_of.get(resource, resource), [])
        return order.index(activity) if activity in order else len(order)

    def pick_resource(step, act):
        shares = {r: w for r, w in (step.get("resources") or {}).items() if r in res and w > 0}
        if shares:
            names = list(shares)
            w = np.array([shares[n] for n in names], float)
            return names[int(rng.choice(len(names), p=w / w.sum()))]
        elig = [r for r in act.get("eligible_resources", []) if r in res] or list(res)
        return min(elig, key=lambda r: (res[r].count + len(res[r].queue), rng.uniform()))

    def do_step(case, step):
        act = acts[step["activity"]]
        p_fail = float(act.get("failure_probability", 0.0)) if FAILURES_ENABLED else 0.0
        for _ in range(MAX_ATTEMPTS):
            r = pick_resource(step, act)
            q = env.now
            req = (res[r].request(priority=priority_of(r, act["name"]))
                   if isinstance(res[r], simpy.PriorityResource) else res[r].request())
            with req:
                yield req
                s = env.now
                yield env.timeout(dur[act["name"]]())
                e = env.now
            failed = rng.uniform() < p_fail
            log.append((case["id"], case["variant"], act["name"], r, case["arrival"], q, s, e,
                        "failure" if failed else "success"))
            if not failed:
                return True
            if act.get("on_failure", "retry") != "retry":
                return False
        return False

    def case_process(case, v, start_index=0):
        steps = v["steps"]
        exit_after = None
        if rng.uniform() < float(v.get("early_exit_probability", 0.0)):
            opts = v.get("early_exit_after_n_steps") or {}
            if opts:
                ks = list(opts)
                w = np.array([opts[k] for k in ks], float)
                exit_after = int(ks[int(rng.choice(len(ks), p=w / w.sum()))])
        background, done = [], 0
        for i in range(start_index, len(steps)):
            step = steps[i]
            if exit_after is not None and done >= exit_after:
                return
            if float(step.get("probability", 1.0)) < 1.0 and rng.uniform() > float(step["probability"]):
                continue
            # v2 ("next"): a background step overlaps only with the step(s) marked concurrent with
            # it; it is joined before the next step that is NOT concurrent_with_previous.
            # v1 ("end"): background steps were joined only before the last step of the case.
            if background and ((CONCURRENCY_JOIN == "next" and not step.get("concurrent_with_previous", False))
                               or i == len(steps) - 1):
                yield simpy.AllOf(env, background)
                background = []
            nxt_concurrent = i + 1 < len(steps) and steps[i + 1].get("concurrent_with_previous", False)
            if nxt_concurrent:
                background.append(env.process(do_step(case, step)))
                ok = True
            else:
                ok = yield env.process(do_step(case, step))
            if not ok:
                return
            done += 1

    counter = [0]

    def gated(case, v, start_index):
        with wip_gate.request() as token:
            yield token
            case["arrival"] = env.now
            yield env.process(case_process(case, v, start_index))

    def release(v=None, start_index=0):
        if v is None:
            v = variants[int(rng.choice(len(variants), p=vprob))]
        counter[0] += 1
        case = {"id": f"case_{counter[0]}", "variant": v["name"], "arrival": env.now}
        env.process(gated(case, v, start_index) if wip_gate is not None else case_process(case, v, start_index))

    arr = SPEC.get("arrivals", {}) or {}
    model = arr.get("model", "renewal")

    wip_gate = (simpy.Resource(env, capacity=int(arr["wip_cap"]))
                if model == "wip_controlled" and arr.get("wip_cap") else None)

    def arrivals():
        scale = float(ARRIVAL_RATE_SCALE)
        if arr.get("initial_burst"):
            k0 = max(1, int(round(make_sampler(arr["initial_burst"], rng)())))
            gap0 = make_sampler(arr["intra_burst_iat"], rng) if arr.get("intra_burst_iat") else (lambda: 1.0)
            for j in range(k0):
                release()
                yield env.timeout(gap0() / scale)
        if model in ("two_regime_bursts", "batch"):
            size, gap = make_sampler(arr["burst_size"], rng), make_sampler(arr["inter_burst_gap"], rng)
            intra = make_sampler(arr["intra_burst_iat"], rng) if arr.get("intra_burst_iat") else (lambda: 0.0)
            while True:
                k = max(1, int(round(size())))
                for j in range(k):
                    release()
                    if j < k - 1:
                        yield env.timeout(intra() / scale)
                yield env.timeout(gap() / scale)
        else:
            iat = make_sampler(arr["interarrival"], rng)
            while True:
                release()
                yield env.timeout(iat() / scale)

    # initial work in progress (no observed case ids are used)
    for c in (SPEC.get("initial_state", {}) or {}).get("cases_in_progress", []):
        v = next((x for x in variants if x["name"] == c.get("variant")), None)
        if v is None:
            continue
        idx = next((i for i, s in enumerate(v["steps"]) if s["activity"] == c.get("current_activity")), 0)
        release(v, idx)

    env.process(arrivals())
    env.run(until=SIMULATION_TIME)
    return pd.DataFrame(log, columns=COLUMNS)


if __name__ == "__main__":
    df = run_single_replication(1)
    print(df.groupby("activity").size().to_string())
    print("cases:", df["case_id"].nunique(), "rows:", len(df))
