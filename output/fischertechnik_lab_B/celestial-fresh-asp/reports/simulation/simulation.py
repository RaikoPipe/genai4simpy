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
   "probability": 0.1579,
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
   "probability": 0.1316,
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
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": false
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
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.6,
   "early_exit_after_n_steps": {
    "0": 0.333,
    "8": 0.333,
    "10": 0.333
   },
   "early_exit_after": {
    "/hbw/unload": 0.333,
    "/vgr/pick_up_and_transport": 0.333,
    "/hw/human_review": 0.333
   }
  },
  {
   "name": "WF_103",
   "probability": 0.1316,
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
    "/hw/human_review": 0.8,
    "/ov/burn": 0.2
   }
  },
  {
   "name": "WF_104",
   "probability": 0.1316,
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
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.6,
   "early_exit_after_n_steps": {
    "0": 0.333,
    "4": 0.333,
    "14": 0.333
   },
   "early_exit_after": {
    "/hbw/unload": 0.333,
    "/ov/burn": 0.333,
    "/hw/human_review": 0.333
   }
  },
  {
   "name": "WF_105",
   "probability": 0.1053,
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
   "probability": 0.0789,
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
   "probability": 0.1053,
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
   "probability": 0.1053,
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
    "/hw/human_review": 0.5,
    "/dm/cylindrical_drill": 0.5
   }
  },
  {
   "name": "WF_1107",
   "probability": 0.0526,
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
  "intra_case_concurrency": "/hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport",
  "evidence": {
   "hbw_fifo_agreement": 0.5,
   "vgr_fifo_agreement": 1.0,
   "hbw_best_rule": "case_age",
   "vgr_best_rule": "FIFO",
   "overlapping_steps_per_completed_case": 1.571
  }
 },
 "initial_state": {
  "wip_at_start": 0,
  "cases_in_progress": []
 },
 "assumptions": [
  "Service times are fitted on the 452 successful instances only (operation_end_time - start timestamp on 'start' rows); the 9 failed instances are excluded from the service-time fit and used only for failure probabilities and retry delays.",
  "Resource split decisions (two-sample tests on successes, Welch t + Mann-Whitney U + pooled-SD Cohen's d): SPLIT /wt/pick_up_and_transport (wt_1 n=23 mean 26.20s vs wt_2 n=14 mean 29.50s; Welch p<0.0001, d=-7.67), /vgr/pick_up_and_transport (vgr_1 n=84 mean 36.50s vs vgr_2 n=42 mean 40.83s; Welch p=0.0097, d=-0.42; vgr_1 is multimodal ~11-21s and ~38-55s, vgr_2 tight ~31-46s), /sm/sort (sm_1 n=10 mean 16.92s vs sm_2 n=6 mean 9.43s; MWU p=0.0014, d=0.95, Welch p=0.063), /sm/transport (sm_1 n=13 mean 23.20s vs sm_2 n=8 mean 14.46s; Welch p=0.0011, d=1.66). POOLED: /ov/burn (ov_1 n=19 vs ov_2 n=14, no measurable difference), /mm/deburr (mm_1 n=15 vs mm_2 n=10, no measurable difference), /hbw/store_empty_bucket (hbw_1 n=1 < 10, pooled per low-n rule), /mm/mill (mm_2 n=4 < 10, pooled per low-n rule), /mm/transport_from_to (n=3 total, pooled).",
  "Because the spec schema requires one duration per activity, split groups carry the pooled distribution in 'duration' and the resource-specific distributions in 'duration_by_resource' (use the latter when the executing resource is known); failure probabilities are given per resource in 'failure_probability_by_resource' / 'failure_counts_by_resource'.",
  "Planned durations (planned_operation_time parsed to seconds) are a separate parameter set ('planned_duration') for comparison/validation only and are NOT mixed with actual service times. Actuals are systematically shorter than planned for most activities (e.g. /ov/burn actual mean 34.2s vs planned 222s; /hw/human_review 20.9s vs 102s; /hbw/unload 39.9s vs 52s).",
  "Retry delays: only 4 of 9 failed instances were retried on the same resource (same case/activity/resource, later start row); retry delay = retry start - failure time (operation_end_time of the failed start row). The 5 unretried failures (WF_102_15, WF_102_16, WF_102_17, WF_104_8, WF_104_9) contribute only to failure probability. The 4 delays are pooled across activities into one sample (n=4, LOW N - flagged; mean 61.83s, std 28.13s, range 43.0-103.6s); all 4 observed delays occur on wt_1 (/wt/pick_up_and_transport).",
  "Failure probabilities (failed/total instances, small-sample caveat - 95% CI for 4/41 is roughly 0.04-0.25): /hbw/unload 2/38=0.0526, /hbw/store_empty_bucket 2/37=0.0541, /wt/pick_up_and_transport 4/41=0.0976 (wt_1 4/27=0.1481, wt_2 0/14), /vgr/pick_up_and_transport 1/127=0.0079 (vgr_1 1/85, vgr_2 0/42); all other activities 0 failures. on_failure='retry' for all activities.",
  "Outliers kept (real variability, not removed): /ov/burn max 218.688s (Tukey far-fence outlier, kept; weibull_min fit passed bootstrap KS p=0.48), /hw/human_review max 98.143s and 6 zero-duration instances (kept; empirical quantile table preserves them), /hbw/store_empty_bucket min 9.298s (kept). No data-defect removals were performed.",
  "Low-n groups (n<10) use the triangular(min, median, max) fallback from the fitting gate: /mm/drill (n=7), /mm/transport_from_to (n=3), /pm/punch_gill (n=3), /pm/punch_recesses (n=5), /pm/punch_ribbing (n=5), /dm/lower (n=4), /dm/cylindrical_drill (n=4), /sm/sort|sm_2 (n=6), /sm/transport|sm_2 (n=8).",
  "Early-exit probabilities are estimated over ALL released cases of a variant (denominator = all cases, not just non-failure cases), counting every case that stops mid-process inside the window (success- or failure-terminated) as an early exit, matching discover_variant_routings. This supersedes the earlier context-file decision to exclude failure-terminated cases (WF_102_16, WF_102_17, WF_104_9) from early-exit estimation: WF_102 corrected 0.3333 -> 0.6 (3/5: WF_102_14 success after /hw/human_review, WF_102_16 failure at /vgr/pick_up_and_transport, WF_102_17 failure at /hbw/unload) and WF_104 corrected 0.5 -> 0.6 (3/5: WF_104_10 success after /hw/human_review, WF_104_7 success after /ov/burn, WF_104_9 failure at /hbw/unload). Failure-terminated cases are still modelled via on_failure='retry' + failure probabilities; the early-exit probability now additionally captures the observed mid-process abandonment rate. Verified against the cleaned log (eventlog_cleaned.parquet) and the discover_variant_routings evidence; all 9 variants' early_exit_probability and early_exit_after_n_steps now match the evidence exactly."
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
   "family": "expon",
   "params": {
    "scale": 2.4435
   },
   "mean": 2.4435,
   "n": 24,
   "source": "extract_inter_arrival_times + scipy.stats.kstest (KS D=0.2056, p=0.2285)"
  },
  "inter_burst_gap": {
   "family": "expon",
   "params": {
    "scale": 394.6721
   },
   "mean": 394.6721,
   "n": 13,
   "source": "extract_inter_arrival_times + scipy.stats.kstest (KS D=0.2276, p=0.4454)"
  },
  "notes": "All 38 cases used incl. 3 failure-only cases (WF_102_16, WF_102_17, WF_104_9). Release time = first scheduled /hbw/unload row per case. First release at t_rel=0.0 s (first burst at window start). Overall rate 38/5189.38 s = 0.007323 /s; mixed mean IAT 140.25 s (CV 2.0) must NOT be used as a single exponential.",
  "segmentation": {
   "threshold_s": 17.849,
   "rule": "IAT < 17.849 s = within-burst, IAT >= 17.849 s = inter-burst gap; threshold = 7.3x within-burst mean (2.4435 s), stable for any threshold in [10, 30] s",
   "n_bursts": 14,
   "burst_sizes": [
    4,
    9,
    4,
    5,
    1,
    1,
    1,
    1,
    6,
    1,
    1,
    1,
    2,
    1
   ],
   "source": "extract_inter_arrival_times + run_python re-derivation"
  },
  "release_rule": "open (no WIP cap, no completion trigger)"
 },
 "activities": [
  {
   "name": "/hbw/unload",
   "eligible_resources": [
    "hbw_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 1e-06,
     "loc": 32.530974,
     "scale": 22.094764
    },
    "mean": 39.8734,
    "n": 36,
    "source": "fit_activity_durations (group_by=activity, successes only; bootstrap KS p=0.48)",
    "std": 5.7461
   },
   "failure_probability": 0.0526,
   "on_failure": "retry",
   "failure_counts": "2/38",
   "retry_delay": {
    "family": "empirical_quantiles",
    "quantiles": [
     42.995,
     44.995,
     46.995,
     48.995,
     50.3815,
     51.7685,
     53.1555,
     54.5425,
     55.9295,
     57.3165,
     58.7035,
     60.0905,
     61.4775,
     62.8645,
     64.2515,
     65.6385,
     67.0255,
     68.4125,
     69.7995,
     71.1865,
     103.576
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
    "mean": 61.834,
    "std": 28.13,
    "n": 4,
    "source": "run_python (pooled across activities; only 4 of 9 failures were retried; low n, flagged)"
   },
   "planned_duration": {
    "family": "constant",
    "params": {
     "value": 52.0
    },
    "mean": 52.0,
    "std": 0.0,
    "n": 38,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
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
    "mean": 36.8164,
    "n": 35,
    "source": "fit_activity_durations (group_by=activity, successes only; pooled hbw_1+hbw_2, hbw_1 n=1)",
    "std": 5.8628
   },
   "failure_probability": 0.0541,
   "on_failure": "retry",
   "failure_counts": "2/37",
   "retry_delay": {
    "family": "empirical_quantiles",
    "quantiles": [
     42.995,
     44.995,
     46.995,
     48.995,
     50.3815,
     51.7685,
     53.1555,
     54.5425,
     55.9295,
     57.3165,
     58.7035,
     60.0905,
     61.4775,
     62.8645,
     64.2515,
     65.6385,
     67.0255,
     68.4125,
     69.7995,
     71.1865,
     103.576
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
    "mean": 61.834,
    "std": 28.13,
    "n": 4,
    "source": "run_python (pooled across activities; only 4 of 9 failures were retried; low n, flagged)"
   },
   "planned_duration": {
    "family": "empirical",
    "mean": 46.97,
    "std": 0.164,
    "min": 46.0,
    "max": 47.0,
    "n": 37,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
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
    "mean": 39.4026,
    "n": 15,
    "source": "fit_activity_durations (group_by=activity, successes only)",
    "std": 5.11
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/15",
   "planned_duration": {
    "family": "constant",
    "params": {
     "value": 46.0
    },
    "mean": 46.0,
    "std": 0.0,
    "n": 15,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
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
     34.08195,
     34.2879,
     34.36785,
     34.8906,
     35.68775,
     36.8649,
     37.05535,
     37.0632,
     37.06385,
     37.204,
     37.4892,
     38.1184,
     38.65625,
     39.0959,
     39.21875,
     40.0276,
     41.21225,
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
    "mean": 37.7296,
    "n": 14,
    "source": "fit_activity_durations (group_by=activity, successes only)",
    "std": 2.7976
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/14",
   "planned_duration": {
    "family": "constant",
    "params": {
     "value": 46.0
    },
    "mean": 46.0,
    "std": 0.0,
    "n": 14,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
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
     2.72145,
     5.0976,
     10.9157,
     13.2955,
     15.58375,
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
    "mean": 16.7354,
    "n": 30,
    "source": "run_python (recomputed on all 30 successful instances incl. 6 zero-duration reviews; previous n=24 table had silently dropped the zeros via the fitter's min_value=0.0 default, contradicting the documented keep-decision in durations report \u00a76; zeros are real instantaneous reviews, kept per extraction plan \u00a75.1)",
    "std": 27.9859
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/30",
   "planned_duration": {
    "family": "constant",
    "params": {
     "value": 102.0
    },
    "mean": 102.0,
    "std": 0.0,
    "n": 30,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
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
    "mean": 34.1506,
    "n": 33,
    "source": "fit_activity_durations (group_by=activity, successes only; pooled ov_1+ov_2; bootstrap KS p=0.48; 218.688s outlier kept)",
    "std": 33.8311
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/33",
   "planned_duration": {
    "family": "constant",
    "params": {
     "value": 222.0
    },
    "mean": 222.0,
    "std": 0.0,
    "n": 33,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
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
     50.97235,
     51.0366,
     51.1159,
     51.5162,
     51.8185,
     51.9212,
     51.9535,
     52.0332,
     52.24835,
     52.4065,
     52.6626,
     53.3022,
     53.7105,
     53.9705,
     53.98025,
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
    "mean": 52.6866,
    "n": 14,
    "source": "fit_activity_durations (group_by=activity, successes only)",
    "std": 1.2846
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/14",
   "planned_duration": {
    "family": "constant",
    "params": {
     "value": 56.0
    },
    "mean": 56.0,
    "std": 0.0,
    "n": 14,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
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
     25.9578,
     26.03,
     26.0304,
     26.0312,
     26.032,
     26.0336,
     26.0952,
     26.141,
     26.141,
     26.142,
     26.2506,
     27.8766,
     29.3494,
     29.422,
     29.423,
     29.4434,
     29.5302,
     29.5314,
     29.5488,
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
    "mean": 27.4511,
    "n": 37,
    "source": "fit_activity_durations (group_by=activity, successes only; pooled; split recommended via duration_by_resource)",
    "std": 1.6864
   },
   "failure_probability": 0.0976,
   "on_failure": "retry",
   "duration_by_resource": {
    "wt_1": {
     "family": "empirical_quantiles",
     "quantiles": [
      25.917,
      25.9256,
      25.9796,
      26.03,
      26.03,
      26.0305,
      26.031,
      26.0317,
      26.032,
      26.032,
      26.034,
      26.0467,
      26.1354,
      26.141,
      26.141,
      26.141,
      26.1416,
      26.2169,
      26.2506,
      26.35,
      28.887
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
     "mean": 26.2049,
     "std": 0.5942,
     "n": 23,
     "source": "fit_activity_durations (group_by=activity_resource, successes only; Welch p<0.0001, d=-7.67)"
    },
    "wt_2": {
     "family": "empirical_quantiles",
     "quantiles": [
      29.329,
      29.36215,
      29.3926,
      29.4199,
      29.422,
      29.42225,
      29.4229,
      29.4285,
      29.4356,
      29.44405,
      29.4875,
      29.5293,
      29.5306,
      29.531,
      29.5311,
      29.53175,
      29.532,
      29.5362,
      29.5908,
      29.6986,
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
     "mean": 29.4984,
     "std": 0.1275,
     "n": 14,
     "source": "fit_activity_durations (group_by=activity_resource, successes only; Welch p<0.0001, d=-7.67)"
    }
   },
   "failure_counts": "4/41",
   "failure_probability_by_resource": {
    "wt_1": 0.1481,
    "wt_2": 0.0
   },
   "failure_counts_by_resource": {
    "wt_1": "4/27",
    "wt_2": "0/14"
   },
   "retry_delay": {
    "family": "empirical_quantiles",
    "quantiles": [
     42.995,
     44.995,
     46.995,
     48.995,
     50.3815,
     51.7685,
     53.1555,
     54.5425,
     55.9295,
     57.3165,
     58.7035,
     60.0905,
     61.4775,
     62.8645,
     64.2515,
     65.6385,
     67.0255,
     68.4125,
     69.7995,
     71.1865,
     103.576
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
    "mean": 61.834,
    "std": 28.13,
    "n": 4,
    "source": "run_python (pooled across activities; all 4 observed delays on wt_1; low n, flagged)"
   },
   "planned_duration": {
    "family": "empirical",
    "mean": 23.54,
    "std": 2.72,
    "min": 22.0,
    "max": 27.0,
    "n": 41,
    "source": "run_python (planned_operation_time parsed to seconds; wt_1=22s n=27, wt_2=27s n=14)"
   }
  },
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
     19.2185,
     19.4755,
     20.41825,
     21.391,
     32.04925,
     36.487,
     37.0955,
     38.139,
     41.56725,
     42.977,
     43.31725,
     43.69,
     44.223,
     44.7265,
     46.3715,
     48.064,
     48.38,
     49.992,
     51.3325,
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
    "mean": 37.9448,
    "n": 126,
    "source": "fit_activity_durations (group_by=activity, successes only; pooled; split recommended via duration_by_resource)",
    "std": 11.7012
   },
   "failure_probability": 0.0079,
   "on_failure": "retry",
   "duration_by_resource": {
    "vgr_1": {
     "family": "empirical_quantiles",
     "quantiles": [
      11.03,
      11.66055,
      19.375,
      19.47315,
      19.572,
      20.7385,
      21.3395,
      26.67215,
      38.1382,
      40.7619,
      41.5865,
      42.5579,
      46.0334,
      46.46685,
      48.0782,
      48.3015,
      48.5578,
      49.9943,
      50.3097,
      51.6855,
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
     "mean": 36.5033,
     "std": 13.8229,
     "n": 84,
     "source": "fit_activity_durations (group_by=activity_resource, successes only; Welch p=0.0097, d=-0.42, multimodal vgr_1 vs tight vgr_2)"
    },
    "vgr_2": {
     "family": "empirical_quantiles",
     "quantiles": [
      31.332,
      34.11345,
      35.7325,
      36.2004,
      36.7174,
      36.769,
      36.9834,
      37.2038,
      43.1282,
      43.2263,
      43.3105,
      43.5422,
      43.6456,
      43.68895,
      43.724,
      43.926,
      44.1782,
      44.45975,
      44.5129,
      44.7262,
      46.188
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
     "mean": 40.8278,
     "std": 4.2253,
     "n": 42,
     "source": "fit_activity_durations (group_by=activity_resource, successes only; Welch p=0.0097, d=-0.42, multimodal vgr_1 vs tight vgr_2)"
    }
   },
   "failure_counts": "1/127",
   "failure_probability_by_resource": {
    "vgr_1": 0.0118,
    "vgr_2": 0.0
   },
   "failure_counts_by_resource": {
    "vgr_1": "1/85",
    "vgr_2": "0/42"
   },
   "planned_duration": {
    "family": "empirical",
    "mean": 36.59,
    "std": 10.62,
    "min": 15.0,
    "max": 47.0,
    "n": 127,
    "source": "run_python (planned_operation_time parsed to seconds; vgr_1 mean=35.72 n=85, vgr_2 mean=38.0 n=42)"
   }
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
    "mean": 7.6111,
    "n": 19,
    "source": "fit_activity_durations (group_by=activity, successes only; pooled mm_1+mm_2 per low-n rule, mm_2 n=4)",
    "std": 4.1345
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/19",
   "planned_duration": {
    "family": "empirical",
    "mean": 7.37,
    "std": 4.072,
    "min": 5.0,
    "max": 14.0,
    "n": 19,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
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
    "mean": 14.3934,
    "n": 25,
    "source": "fit_activity_durations (group_by=activity, successes only; pooled mm_1+mm_2, no measurable difference)",
    "std": 0.6101
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/25",
   "planned_duration": {
    "family": "empirical",
    "mean": 14.16,
    "std": 0.374,
    "min": 14.0,
    "max": 15.0,
    "n": 25,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
  },
  {
   "name": "/mm/drill",
   "eligible_resources": [
    "mm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.978412,
     "loc": 5.281,
     "scale": 10.376
    },
    "mean": 11.1264,
    "n": 7,
    "source": "fit_activity_durations (group_by=activity, successes only; triang fallback, low n)",
    "std": 5.4634
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/7",
   "planned_duration": {
    "family": "empirical",
    "mean": 17.71,
    "std": 5.345,
    "min": 12.0,
    "max": 22.0,
    "n": 7,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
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
     "c": 0.041346,
     "loc": 11.751,
     "scale": 11.295
    },
    "mean": 15.6717,
    "n": 3,
    "source": "fit_activity_durations (group_by=activity, successes only; pooled mm_1+mm_2 per low-n rule; triang fallback, low n)",
    "std": 6.3906
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/3",
   "planned_duration": {
    "family": "constant",
    "params": {
     "value": 12.0
    },
    "mean": 12.0,
    "std": 0.0,
    "n": 3,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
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
     9.04325,
     9.968,
     10.03925,
     10.219,
     10.475,
     10.775,
     10.7915,
     10.797,
     11.08225,
     11.938,
     12.1375,
     12.398,
     13.159,
     14.86,
     17.76625,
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
    "mean": 14.1144,
    "n": 16,
    "source": "fit_activity_durations (group_by=activity, successes only; pooled; split recommended via duration_by_resource)",
    "std": 9.4265
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "duration_by_resource": {
    "sm_1": {
     "family": "empirical_quantiles",
     "quantiles": [
      10.775,
      10.7849,
      10.7948,
      10.797,
      10.797,
      11.08225,
      11.5957,
      11.9779,
      12.0976,
      12.2234,
      12.398,
      12.5726,
      13.4992,
      14.5198,
      16.0225,
      17.76625,
      18.8162,
      18.9989,
      21.966,
      34.6785,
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
     "mean": 16.923,
     "std": 11.1529,
     "n": 10,
     "source": "fit_activity_durations (group_by=activity_resource, successes only; MWU p=0.0014, d=0.95, Welch p=0.063)"
    },
    "sm_2": {
     "family": "triang",
     "params": {
      "c": 0.378567,
      "loc": 8.728,
      "scale": 1.647
     },
     "mean": 9.4335,
     "std": 0.7805,
     "n": 6,
     "source": "fit_activity_durations (group_by=activity_resource, successes only; MWU p=0.0014, d=0.95, Welch p=0.063; triang fallback, low n)"
    }
   },
   "failure_counts": "0/16",
   "failure_probability_by_resource": {
    "sm_1": 0.0,
    "sm_2": 0.0
   },
   "failure_counts_by_resource": {
    "sm_1": "0/10",
    "sm_2": "0/6"
   },
   "planned_duration": {
    "family": "empirical",
    "mean": 11.62,
    "std": 0.5,
    "min": 11.0,
    "max": 12.0,
    "n": 16,
    "source": "run_python (planned_operation_time parsed to seconds, pooled sm_1+sm_2)"
   }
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
    "mean": 19.8682,
    "n": 21,
    "source": "fit_activity_durations (group_by=activity, successes only; pooled; split recommended via duration_by_resource)",
    "std": 7.2148
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "duration_by_resource": {
    "sm_1": {
     "family": "empirical_quantiles",
     "quantiles": [
      18.078,
      18.2274,
      18.4428,
      18.7902,
      19.006,
      19.156,
      19.306,
      19.4718,
      19.6692,
      20.1034,
      20.656,
      20.7502,
      20.8504,
      20.9626,
      21.9036,
      23.259,
      24.8778,
      27.128,
      30.641,
      36.8744,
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
     "mean": 23.1979,
     "std": 7.429,
     "n": 13,
     "source": "fit_activity_durations (group_by=activity_resource, successes only; Welch p=0.0011, d=1.66)"
    },
    "sm_2": {
     "family": "triang",
     "params": {
      "c": 0.478261,
      "loc": 14.093,
      "scale": 0.736
     },
     "mean": 14.4574,
     "std": 0.2529,
     "n": 8,
     "source": "fit_activity_durations (group_by=activity_resource, successes only; Welch p=0.0011, d=1.66; triang fallback, low n)"
    }
   },
   "failure_counts": "0/21",
   "failure_probability_by_resource": {
    "sm_1": 0.0,
    "sm_2": 0.0
   },
   "failure_counts_by_resource": {
    "sm_1": "0/13",
    "sm_2": "0/8"
   },
   "planned_duration": {
    "family": "empirical",
    "mean": 16.86,
    "std": 1.493,
    "min": 15.0,
    "max": 18.0,
    "n": 21,
    "source": "run_python (planned_operation_time parsed to seconds, pooled sm_1+sm_2)"
   }
  },
  {
   "name": "/pm/punch_gill",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.073406,
     "loc": 27.453,
     "scale": 0.831
    },
    "mean": 27.7503,
    "n": 3,
    "source": "fit_activity_durations (group_by=activity, successes only; triang fallback, low n)",
    "std": 0.4632
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/3",
   "planned_duration": {
    "family": "constant",
    "params": {
     "value": 35.0
    },
    "mean": 35.0,
    "std": 0.0,
    "n": 3,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
  },
  {
   "name": "/pm/punch_recesses",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.482301,
     "loc": 23.157,
     "scale": 0.452
    },
    "mean": 23.347,
    "n": 5,
    "source": "fit_activity_durations (group_by=activity, successes only; triang fallback, low n)",
    "std": 0.1832
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/5",
   "planned_duration": {
    "family": "constant",
    "params": {
     "value": 39.0
    },
    "mean": 39.0,
    "std": 0.0,
    "n": 5,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
  },
  {
   "name": "/pm/punch_ribbing",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.04196,
     "loc": 22.828,
     "scale": 8.532
    },
    "mean": 24.7464,
    "n": 5,
    "source": "fit_activity_durations (group_by=activity, successes only; triang fallback, low n)",
    "std": 3.7033
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/5",
   "planned_duration": {
    "family": "constant",
    "params": {
     "value": 39.0
    },
    "mean": 39.0,
    "std": 0.0,
    "n": 5,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
  },
  {
   "name": "/dm/lower",
   "eligible_resources": [
    "dm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.613953,
     "loc": 13.814,
     "scale": 0.215
    },
    "mean": 13.9337,
    "n": 4,
    "source": "fit_activity_durations (group_by=activity, successes only; triang fallback, low n)",
    "std": 0.1061
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/4",
   "planned_duration": {
    "family": "constant",
    "params": {
     "value": 14.0
    },
    "mean": 14.0,
    "std": 0.0,
    "n": 4,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
  },
  {
   "name": "/dm/cylindrical_drill",
   "eligible_resources": [
    "dm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.823938,
     "loc": 26.907,
     "scale": 5.907
    },
    "mean": 30.8172,
    "n": 4,
    "source": "fit_activity_durations (group_by=activity, successes only; triang fallback, low n)",
    "std": 2.6529
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "failure_counts": "0/4",
   "planned_duration": {
    "family": "constant",
    "params": {
     "value": 47.0
    },
    "mean": 47.0,
    "std": 0.0,
    "n": 4,
    "source": "run_python (planned_operation_time parsed to seconds)"
   }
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
