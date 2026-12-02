"""
Discrete-Event Simulation of a Manufacturing System
Based on event log analysis of a two-line production system.

The system has:
- 9 product variants (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107)
- Two production lines (track 1 and track 2) with separate capacity pools
- Shared resources: hbw_1, hbw_2, vgr_1, vgr_2, hw_1, pm_1, dm_2
- Line-specific resources: ov_1/ov_2, wt_1/wt_2, mm_1/mm_2, sm_1/sm_2
- Batch arrival process
- Parallel activities (hbw/store_empty_bucket || vgr to ov, hbw/get_empty_bucket || vgr to hbw)
- Rework loop for WF_104
- Rare failures
"""

import simpy
import numpy as np
import pandas as pd
import random

# =============================================================================
# Module-level knobs (read at call time)
# =============================================================================

RESOURCE_CAPACITIES = {
    'hbw_1': 1,
    'hbw_2': 1,
    'vgr_1': 1,
    'vgr_2': 1,
    'ov_1': 1,
    'ov_2': 1,
    'wt_1': 1,
    'wt_2': 1,
    'mm_1': 1,
    'mm_2': 1,
    'sm_1': 1,
    'sm_2': 1,
    'hw_1': 1,
    'pm_1': 1,
    'dm_2': 1,
}

SIMULATION_TIME = 6000.0
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True

# =============================================================================
# Service time parameters (mean, std) - fitted from event log
# =============================================================================

SERVICE_TIMES = {
    '/hbw/unload': (38.25, 5.22),
    '/hbw/store_empty_bucket': (37.01, 3.70),
    '/hbw/get_empty_bucket': (38.38, 4.23),
    '/hbw/store': (37.20, 3.44),
    '/ov/burn': (30.45, 6.05),
    '/ov/temper': (51.72, 0.52),
    '/wt/pick_up_and_transport': (27.71, 1.69),
    '/mm/mill': (8.71, 4.36),
    '/mm/drill': (13.71, 6.86),
    '/mm/deburr': (17.05, 8.53),
    '/mm/transport_from_to': (12.35, 0.13),
    '/sm/sort': (11.78, 3.35),
    '/sm/transport': (18.92, 9.46),
    '/pm/punch_gill': (26.56, 1.81),
    '/pm/punch_recesses': (23.75, 0.11),
    '/pm/punch_ribbing': (23.57, 0.32),
    '/dm/drill': (27.13, 10.93),
    '/dm/lower': (13.84, 0.01),
    '/dm/cylindrical_drill': (42.95, 5.48),
    '/hw/human_review': (41.30, 20.65),
}

# VGR service times by context (resource, previous_activity) -> (mean, std)
VGR_SERVICE_TIMES = {
    ('vgr_2', '/hbw/unload'): (39.50, 4.10),
    ('vgr_1', '/hbw/store_empty_bucket'): (46.76, 3.52),
    ('vgr_1', '/sm/sort'): (42.40, 4.23),
    ('vgr_1', '/sm/transport'): (42.48, 5.0),
    ('vgr_1', '/pm/punch_gill'): (50.31, 1.94),
    ('vgr_1', '/pm/punch_recesses'): (45.58, 3.96),
    ('vgr_1', '/pm/punch_ribbing'): (46.93, 6.18),
    ('vgr_1', '/hw/human_review'): (22.43, 3.02),
    ('vgr_1', '/hbw/get_empty_bucket'): (19.52, 4.52),
    ('vgr_1', '/vgr/pick_up_and_transport'): (25.73, 16.45),
    ('vgr_1', '/dm/lower'): (44.74, 1.73),
    ('vgr_1', '/dm/drill'): (37.61, 5.0),
    ('vgr_1', '/dm/cylindrical_drill'): (40.0, 5.0),
    ('vgr_2', '/sm/sort'): (44.43, 1.37),
    ('vgr_2', '/hw/human_review'): (36.19, 5.0),
}

# Default VGR service time
VGR_DEFAULT = (36.37, 12.03)

# =============================================================================
# Variant definitions
# =============================================================================

# Each variant has:
# - track: 1 or 2 (determines which line-specific resources to use)
# - route: list of activity names (resources determined by track and activity)
# - rework_prob: probability of rework after human_review (only for WF_104)

VARIANT_DEFS = {
    'WF_101': {
        'track': 1,
        'route': [
            '/hbw/unload',
            '/vgr/pick_up_and_transport',  # vgr_2: hbw_2 -> line
            '/hbw/store_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_2 -> ov
            '/ov/burn',
            '/ov/temper',
            '/wt/pick_up_and_transport',
            '/mm/mill',
            '/mm/deburr',
            '/sm/sort',
            '/vgr/pick_up_and_transport',  # vgr_1: sm -> hw
            '/hw/human_review',
            '/hbw/get_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hw -> hbw_1
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_1 -> hbw_1
            '/hbw/store',
        ],
        'rework_prob': 0.0,
    },
    'WF_102': {
        'track': 2,
        'route': [
            '/hbw/unload',
            '/vgr/pick_up_and_transport',  # vgr_2: hbw_2 -> line
            '/hbw/store_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_2 -> ov
            '/ov/burn',
            '/wt/pick_up_and_transport',
            '/mm/drill',
            '/sm/transport',
            '/dm/lower',
            '/vgr/pick_up_and_transport',  # vgr_1: dm -> hw
            '/hw/human_review',
            '/hbw/get_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hw -> hbw_1
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_1 -> hbw_1
            '/hbw/store',
        ],
        'rework_prob': 0.0,
    },
    'WF_103': {
        'track': 1,
        'route': [
            '/hbw/unload',
            '/vgr/pick_up_and_transport',  # vgr_2: hbw_2 -> line
            '/hbw/store_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_2 -> ov
            '/ov/burn',
            '/ov/temper',
            '/wt/pick_up_and_transport',
            '/mm/mill',
            '/mm/deburr',
            '/sm/transport',
            '/pm/punch_recesses',
            '/vgr/pick_up_and_transport',  # vgr_1: pm -> hw
            '/hw/human_review',
            '/hbw/get_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hw -> hbw_1
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_1 -> hbw_1
            '/hbw/store',
        ],
        'rework_prob': 0.0,
    },
    'WF_104': {
        'track': 2,
        'route': [
            '/hbw/unload',
            '/vgr/pick_up_and_transport',  # vgr_2: hbw_2 -> line
            '/hbw/store_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_2 -> ov
            '/ov/burn',
            '/wt/pick_up_and_transport',
            '/mm/mill',
            '/sm/sort',
            '/vgr/pick_up_and_transport',  # vgr_1: sm -> wt (rework path)
            '/wt/pick_up_and_transport',
            '/mm/deburr',
            '/sm/transport',
            '/pm/punch_gill',
            '/vgr/pick_up_and_transport',  # vgr_1: pm -> hw
            '/hw/human_review',
            '/hbw/get_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hw -> hbw_1
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_1 -> hbw_1
            '/hbw/store',
        ],
        'rework_prob': 0.33,
    },
    'WF_105': {
        'track': 1,
        'route': [
            '/hbw/unload',
            '/vgr/pick_up_and_transport',  # vgr_2: hbw_2 -> line
            '/hbw/store_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_2 -> ov
            '/ov/burn',
            '/wt/pick_up_and_transport',
            '/mm/deburr',
            '/sm/sort',
            '/vgr/pick_up_and_transport',  # vgr_1: sm -> hw
            '/hw/human_review',
            '/hbw/get_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hw -> hbw_1
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_1 -> hbw_1
            '/hbw/store',
        ],
        'rework_prob': 0.0,
    },
    'WF_108': {
        'track': 2,
        'route': [
            '/hbw/unload',
            '/vgr/pick_up_and_transport',  # vgr_2: hbw_2 -> line
            '/hbw/store_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_2 -> ov
            '/ov/burn',
            '/wt/pick_up_and_transport',
            '/mm/drill',
            '/mm/deburr',
            '/sm/sort',
            '/vgr/pick_up_and_transport',  # vgr_1: sm -> hw
            '/hw/human_review',
            '/hbw/get_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hw -> hbw_1
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_1 -> hbw_1
            '/hbw/store',
        ],
        'rework_prob': 0.0,
    },
    'WF_109': {
        'track': 1,
        'route': [
            '/hbw/unload',
            '/vgr/pick_up_and_transport',  # vgr_2: hbw_2 -> line
            '/hbw/store_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_2 -> ov
            '/ov/burn',
            '/ov/temper',
            '/wt/pick_up_and_transport',
            '/mm/mill',
            '/mm/deburr',
            '/sm/transport',
            '/pm/punch_ribbing',
            '/vgr/pick_up_and_transport',  # vgr_1: pm -> hw
            '/hw/human_review',
            '/hbw/get_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hw -> hbw_1
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_1 -> hbw_1
            '/hbw/store',
        ],
        'rework_prob': 0.0,
    },
    'WF_1106': {
        'track': 2,
        'route': [
            '/hbw/unload',
            '/vgr/pick_up_and_transport',  # vgr_2: hbw_2 -> line
            '/hbw/store_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_2 -> ov
            '/ov/burn',
            '/wt/pick_up_and_transport',
            '/mm/transport_from_to',
            '/sm/transport',
            '/dm/drill',
            '/vgr/pick_up_and_transport',  # vgr_1: dm -> hw
            '/hw/human_review',
            '/hbw/get_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hw -> hbw_1
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_1 -> hbw_1
            '/hbw/store',
        ],
        'rework_prob': 0.0,
    },
    'WF_1107': {
        'track': 1,
        'route': [
            '/hbw/unload',
            '/vgr/pick_up_and_transport',  # vgr_2: hbw_2 -> line
            '/hbw/store_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_2 -> ov
            '/ov/burn',
            '/wt/pick_up_and_transport',
            '/sm/transport',
            '/pm/punch_gill',
            '/vgr/pick_up_and_transport',  # vgr_1: pm -> hw
            '/hw/human_review',
            '/hbw/get_empty_bucket',  # parallel with next vgr
            '/vgr/pick_up_and_transport',  # vgr_1: hw -> hbw_1
            '/vgr/pick_up_and_transport',  # vgr_1: hbw_1 -> hbw_1
            '/hbw/store',
        ],
        'rework_prob': 0.0,
    },
}

# Variant assignment probabilities (from observed data)
VARIANT_PROBS = {
    'WF_101': 4/37,
    'WF_102': 5/37,
    'WF_103': 5/37,
    'WF_104': 3/37,
    'WF_105': 4/37,
    'WF_108': 3/37,
    'WF_109': 3/37,
    'WF_1106': 6/37,
    'WF_1107': 4/37,
}

# Failure probabilities
FAIL_HBW_UNLOAD = 0.054  # 2/37
FAIL_VGR = 0.029  # 3/104

# =============================================================================
# Helper functions
# =============================================================================

def get_resource_for_activity(activity, track, prev_activity=None, vgr_count=0):
    """Determine the resource for a given activity based on the track and context."""
    if activity == '/hbw/unload':
        return 'hbw_2'
    elif activity == '/hbw/store_empty_bucket':
        return 'hbw_2'
    elif activity == '/hbw/get_empty_bucket':
        return 'hbw_1'
    elif activity == '/hbw/store':
        return 'hbw_1'
    elif activity == '/vgr/pick_up_and_transport':
        # First vgr move is vgr_2 (from hbw_2 to line)
        if prev_activity == '/hbw/unload':
            return 'vgr_2'
        else:
            return 'vgr_1'
    elif activity == '/ov/burn':
        return f'ov_{track}'
    elif activity == '/ov/temper':
        return 'ov_1'  # temper only on track 1
    elif activity == '/wt/pick_up_and_transport':
        return f'wt_{track}'
    elif activity.startswith('/mm/'):
        return f'mm_{track}'
    elif activity.startswith('/sm/'):
        return f'sm_{track}'
    elif activity.startswith('/pm/'):
        return 'pm_1'
    elif activity.startswith('/dm/'):
        return 'dm_2'
    elif activity == '/hw/human_review':
        return 'hw_1'
    else:
        raise ValueError(f"Unknown activity: {activity}")


def get_service_time(activity, resource, prev_activity=None):
    """Get the service time for a given activity."""
    if activity == '/vgr/pick_up_and_transport':
        key = (resource, prev_activity)
        if key in VGR_SERVICE_TIMES:
            mean, std = VGR_SERVICE_TIMES[key]
        else:
            mean, std = VGR_DEFAULT
    else:
        if activity in SERVICE_TIMES:
            mean, std = SERVICE_TIMES[activity]
        else:
            mean, std = (10.0, 2.0)  # default
    
    # Sample from normal distribution, clip to positive
    t = np.random.normal(mean, std)
    return max(0.1, t)


# =============================================================================
# Main simulation function
# =============================================================================

def run_single_replication(seed: int) -> pd.DataFrame:
    """Run a single replication of the simulation and return the event log."""
    # Seed random number generators
    random.seed(seed)
    np.random.seed(seed)
    
    # Read knobs at call time
    sim_time = SIMULATION_TIME
    arrival_scale = ARRIVAL_RATE_SCALE
    failures_enabled = FAILURES_ENABLED
    capacities = RESOURCE_CAPACITIES
    
    # Create SimPy environment
    env = simpy.Environment()
    
    # Create resources
    resources = {name: simpy.Resource(env, capacity=cap) for name, cap in capacities.items()}
    
    # Event log storage
    events = []
    
    # Case counter
    case_counter = [0]
    
    def log_event(case_id, variant, activity, resource, case_arrival, queue_enter, start, end, state):
        """Log an event to the event log."""
        events.append({
            'case_id': case_id,
            'variant': variant,
            'activity': activity,
            'resource': resource,
            'case_arrival': case_arrival,
            'queue_enter': queue_enter,
            'time:timestamp': start,
            'operation_end_time': end,
            'lifecycle:state': state,
        })
    
    def execute_activity(case_id, variant, activity, resource_name, case_arrival, prev_activity=None):
        """Execute a single activity (request resource, wait, service, release)."""
        resource = resources[resource_name]
        queue_enter = env.now
        
        # Request resource
        req = resource.request()
        yield req
        
        start = env.now
        
        # Check for failure
        failed = False
        if failures_enabled:
            if activity == '/hbw/unload' and np.random.random() < FAIL_HBW_UNLOAD:
                failed = True
            elif activity == '/vgr/pick_up_and_transport' and np.random.random() < FAIL_VGR:
                failed = True
        
        if failed:
            end = start + 0.03  # very short duration for failed attempts
            log_event(case_id, variant, activity, resource_name, case_arrival, queue_enter, start, end, 'failure')
            resource.release(req)
            return False  # signal failure
        
        # Service time
        service_time = get_service_time(activity, resource_name, prev_activity)
        yield env.timeout(service_time)
        end = env.now
        
        log_event(case_id, variant, activity, resource_name, case_arrival, queue_enter, start, end, 'success')
        resource.release(req)
        return True  # signal success
    
    def process_case(case_id, variant, case_arrival):
        """Process a single case through its route."""
        variant_def = VARIANT_DEFS[variant]
        track = variant_def['track']
        route = variant_def['route']
        rework_prob = variant_def['rework_prob']
        
        prev_activity = None
        vgr_count = 0
        
        for i, activity in enumerate(route):
            # Determine resource
            resource_name = get_resource_for_activity(activity, track, prev_activity, vgr_count)
            
            # Execute activity
            success = yield from execute_activity(case_id, variant, activity, resource_name, case_arrival, prev_activity)
            
            if not success:
                return  # case failed
            
            # Update prev_activity
            prev_activity = activity
            
            # Count vgr moves
            if activity == '/vgr/pick_up_and_transport':
                vgr_count += 1
            
            # Check for rework (only for WF_104 after human_review)
            if activity == '/hw/human_review' and rework_prob > 0:
                if np.random.random() < rework_prob:
                    # Rework loop: go back through the process
                    # For simplicity, we'll add a rework sequence
                    rework_route = [
                        '/vgr/pick_up_and_transport',  # vgr_2: hw -> line
                        '/hbw/store_empty_bucket',
                        '/ov/burn',
                        '/wt/pick_up_and_transport',
                        '/mm/mill',
                        '/sm/sort',
                        '/vgr/pick_up_and_transport',  # vgr_1: sm -> hw
                    ]
                    for r_activity in rework_route:
                        r_resource = get_resource_for_activity(r_activity, track, prev_activity, vgr_count)
                        success = yield from execute_activity(case_id, variant, r_activity, r_resource, case_arrival, prev_activity)
                        if not success:
                            return
                        prev_activity = r_activity
                        if r_activity == '/vgr/pick_up_and_transport':
                            vgr_count += 1
    
    def arrival_process():
        """Generate case arrivals in batches."""
        t = 0.0
        while t < sim_time:
            # Inter-batch time
            if t > 0:
                inter_batch = np.random.exponential(900.0 / arrival_scale)
                t += inter_batch
                if t >= sim_time:
                    break
            
            # Batch size
            batch_size = max(1, min(15, np.random.poisson(7)))
            
            # Generate cases in batch
            for _ in range(batch_size):
                if t >= sim_time:
                    break
                
                # Assign variant
                variants = list(VARIANT_PROBS.keys())
                probs = list(VARIANT_PROBS.values())
                variant = np.random.choice(variants, p=probs)
                
                # Create case
                case_counter[0] += 1
                case_id = f"case_{case_counter[0]}"
                
                # Start case processing
                env.process(process_case(case_id, variant, t))
                
                # Within-batch inter-arrival time
                if _ < batch_size - 1:
                    t += np.random.uniform(0.5, 1.5) / arrival_scale
        
        # End simulation
        yield env.timeout(sim_time - t)
    
    # Start arrival process
    env.process(arrival_process())
    
    # Run simulation
    env.run(until=sim_time)
    
    # Convert to DataFrame
    df = pd.DataFrame(events)
    if df.empty:
        df = pd.DataFrame(columns=['case_id', 'variant', 'activity', 'resource', 
                                    'case_arrival', 'queue_enter', 'time:timestamp', 
                                    'operation_end_time', 'lifecycle:state'])
    
    return df


# =============================================================================
# Demo code
# =============================================================================

if __name__ == "__main__":
    # Run a single replication
    df = run_single_replication(seed=42)
    print(f"Total events: {len(df)}")
    print(f"Unique cases: {df['case_id'].nunique()}")
    print(f"Variants: {df['variant'].value_counts().to_dict()}")
    print(f"Activities: {df['activity'].value_counts().to_dict()}")
    print(f"Resources: {df['resource'].value_counts().to_dict()}")
    print(f"States: {df['lifecycle:state'].value_counts().to_dict()}")
    
    # Compute KPIs
    completed = df[df['lifecycle:state'] == 'success']
    if not completed.empty:
        flow_times = completed.groupby('case_id').apply(
            lambda x: x['operation_end_time'].max() - x['case_arrival'].min()
        )
        print(f"\nFlow time stats:")
        print(f"  Mean: {flow_times.mean():.2f}s")
        print(f"  Std: {flow_times.std():.2f}s")
        print(f"  Min: {flow_times.min():.2f}s")
        print(f"  Max: {flow_times.max():.2f}s")
