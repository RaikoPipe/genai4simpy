"""FINAL distribution fitting under the CORRECT service-time definition:
   service time = complete.ts - start.ts  (operation_end_time NOT used).
   Failures excluded. Full parametric gate + empirical-quantile / triangular fallback.
   Writes final_summary.txt (compact) and final_results.json (full).
"""
import json
import numpy as np
import pandas as pd
from scipy import stats

BASE = '/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_B/gifted-electronic-owl/work_files'
RNG = np.random.default_rng(42)
FAMILIES = ['norm', 'expon', 'lognorm', 'gamma', 'weibull_min', 'uniform', 'triang']
QPROBS = [round(0.05 * i, 2) for i in range(21)]
PARNAMES = {'norm': ('loc', 'scale'), 'expon': ('loc', 'scale'),
            'lognorm': ('a', 'loc', 'scale'), 'gamma': ('a', 'loc', 'scale'),
            'weibull_min': ('c', 'loc', 'scale'), 'uniform': ('loc', 'scale'),
            'triang': ('c', 'loc', 'scale')}

df = pd.read_parquet(f'{BASE}/eventlog_cleaned.parquet')
df['time:timestamp'] = pd.to_datetime(df['time:timestamp'], format='ISO8601')

# ---- instance table (correct definition) ----
rows = []
for iid, g in df.groupby('identifier:id'):
    g = g.set_index('lifecycle:transition')
    if not {'start', 'complete'}.issubset(g.index):
        continue
    s = g.loc['start']; c = g.loc['complete']
    rows.append({'instance': iid, 'case': s['case'], 'activity': s['concept:name'],
                 'resource': s['org:resource'], 'variant': s['process_model_id'],
                 'start_ts': s['time:timestamp'], 'complete_ts': c['time:timestamp'],
                 'state': c['lifecycle:state'], 'status': c['response_status_code']})
inst = pd.DataFrame(rows)
inst['dur'] = (inst['complete_ts'] - inst['start_ts']).dt.total_seconds()
ok = inst[inst['state'] == 'success'].copy()
ok = ok[ok['dur'] > 0]

# ---- fitting ----
def fit_params(fam, x):
    try:
        if fam == 'triang':
            mn, mx = float(x.min()), float(x.max())
            if mx <= mn:
                return None
            c = float(np.clip((np.median(x) - mn) / (mx - mn), 0.0, 1.0))
            return (c, mn, mx - mn)
        return getattr(stats, fam).fit(x)
    except Exception:
        return None

def bootstrap_ks_p(fam, x, n_boot=200):
    p0 = fit_params(fam, x)
    if p0 is None:
        return None
    try:
        d0 = stats.kstest(x, fam, args=p0).statistic
    except Exception:
        return None
    d0 = max(d0, 1e-9)
    rejs = 0
    for _ in range(n_boot):
        xb = RNG.choice(x, size=len(x), replace=True)
        pb = fit_params(fam, xb)
        if pb is None:
            continue
        try:
            db = stats.kstest(xb, fam, args=pb).statistic
        except Exception:
            continue
        if db >= d0:
            rejs += 1
    return (rejs + 1) / (n_boot + 1)

def aic(fam, x, p):
    n = len(x); k = len(p)
    try:
        ll = getattr(stats, fam).logpdf(x, *p).sum()
    except Exception:
        return np.inf
    return np.inf if not np.isfinite(ll) else 2 * k - 2 * ll

def fit_activity(x):
    x = np.asarray(x, dtype=float)
    n = len(x)
    emp_mean, emp_std = float(x.mean()), float(x.std(ddof=1))
    emp_min, emp_max, emp_med = float(x.min()), float(x.max()), float(np.median(x))
    out = {'n': n, 'emp_mean': emp_mean, 'emp_std': emp_std, 'emp_min': emp_min,
           'emp_max': emp_max, 'emp_median': emp_med, 'emp_cv': emp_std / emp_mean}
    if n < 10:
        c = float(np.clip((emp_med - emp_min) / (emp_max - emp_min), 0.0, 1.0))
        loc, scale = emp_min, emp_max - emp_min
        out.update(family='triang', params={'c': c, 'loc': loc, 'scale': scale},
                   fit_mean=loc + scale * (1 + c) / 2,
                   fit_std=float(np.sqrt(scale**2 * (1 + c + c*c) / 18)),
                   ks_p=None, gate='N<10 -> triangular(min, median, max)')
        return out
    cands = []
    for fam in FAMILIES:
        p = fit_params(fam, x)
        if p is None:
            continue
        try:
            d = getattr(stats, fam)
            fmean, fstd, p99 = d.mean(*p), d.std(*p), d.ppf(0.99, *p)
        except Exception:
            continue
        if not all(np.isfinite(v) for v in (fmean, fstd, p99)):
            continue
        mean_ok = bool(abs(fmean - emp_mean) <= 0.15 * emp_mean)
        std_ok = bool(abs(fstd - emp_std) <= 0.25 * emp_std)
        tail_ok = bool(p99 <= 2 * emp_max)
        ks_p = bootstrap_ks_p(fam, x) if (mean_ok and std_ok and tail_ok) else None
        ks_ok = ks_p is not None and ks_p > 0.05
        cands.append({'family': fam, 'params': {k: float(v) for k, v in zip(PARNAMES[fam], p)},
                      'fit_mean': float(fmean), 'fit_std': float(fstd), 'p99': float(p99),
                      'aic': float(aic(fam, x, p)), 'mean_ok': mean_ok, 'std_ok': std_ok,
                      'tail_ok': tail_ok, 'ks_p': ks_p,
                      'passed': bool(mean_ok and std_ok and tail_ok and ks_ok)})
    passed = [c for c in cands if c['passed']]
    if passed:
        best = min(passed, key=lambda c: c['aic'])
        out.update(family=best['family'], params=best['params'], fit_mean=best['fit_mean'],
                   fit_std=best['fit_std'], ks_p=best['ks_p'], gate='parametric passed gate')
    else:
        q = np.quantile(x, QPROBS)
        out.update(family='empirical_quantiles', params={}, quantiles=[float(v) for v in q],
                   fit_mean=emp_mean, fit_std=emp_std, ks_p=None,
                   gate='no parametric passed gate -> empirical quantiles')
    out['candidates'] = cands
    return out

results = {act: fit_activity(g['dur'].values) for act, g in ok.groupby('activity')}

# ---- split (correct def) ----
split = {}
for act in ['/vgr/pick_up_and_transport', '/hbw/store_empty_bucket', '/ov/burn',
            '/wt/pick_up_and_transport', '/mm/mill', '/mm/deburr', '/sm/sort', '/sm/transport']:
    g = ok[ok['activity'] == act]
    per = {}
    for res, gg in g.groupby('resource'):
        x = gg['dur'].values
        per[res] = {'n': len(x), 'mean': float(x.mean()),
                    'std': (float(x.std(ddof=1)) if len(x) > 1 else float('nan')),
                    'min': float(x.min()), 'max': float(x.max()), 'median': float(np.median(x))}
    rl = sorted(per)
    if len(rl) == 2 and per[rl[0]]['n'] > 1 and per[rl[1]]['n'] > 1:
        a = g[g['resource'] == rl[0]]['dur'].values
        b = g[g['resource'] == rl[1]]['dur'].values
        t, pval = stats.ttest_ind(a, b, equal_var=False)
        split[act] = {'per_resource': per, 'welch_p': float(pval)}
    else:
        split[act] = {'per_resource': per, 'welch_p': None}

# ---- arrivals (geometric-mean threshold at largest log-gap) ----
rel = (df[df['lifecycle:transition'] == 'scheduled']
       .groupby('case')['time:timestamp'].min().sort_values())
t0 = rel.iloc[0]
rel_s = (rel - t0).dt.total_seconds().values
iat = np.diff(rel_s)
srt = np.sort(iat)
lg = np.diff(np.log(srt))
i = int(np.argmax(lg))
thr = float(np.sqrt(srt[i] * srt[i + 1]))
bursts, cur = [], [rel_s[0]]
for t in rel_s[1:]:
    if t - cur[-1] <= thr:
        cur.append(t)
    else:
        bursts.append(cur); cur = [t]
bursts.append(cur)
sizes = [len(b) for b in bursts]
intra = np.concatenate([np.diff(b) for b in bursts if len(b) > 1])
inter = np.array([bursts[i + 1][0] - bursts[i][-1] for i in range(len(bursts) - 1)])
arr = {'n_cases': len(rel_s), 'threshold_s': thr, 'n_bursts': len(bursts), 'burst_sizes': sizes,
       'burst_size_mean': float(np.mean(sizes)),
       'intra_n': len(intra), 'intra_mean': float(intra.mean()), 'intra_std': float(intra.std(ddof=1)),
       'intra_min': float(intra.min()), 'intra_max': float(intra.max()), 'intra_median': float(np.median(intra)),
       'inter_n': len(inter), 'inter_mean': float(inter.mean()), 'inter_std': float(inter.std(ddof=1)),
       'inter_min': float(inter.min()), 'inter_max': float(inter.max()), 'inter_median': float(np.median(inter)),
       'intra_quantiles': [float(v) for v in np.quantile(intra, QPROBS)],
       'inter_quantiles': [float(v) for v in np.quantile(inter, QPROBS)],
       'overall_iat_mean': float(iat.mean()), 'overall_iat_std': float(iat.std(ddof=1))}

full = {'activities': results, 'split': split, 'arrivals': arr}
with open(f'{BASE}/final_results.json', 'w') as f:
    json.dump(full, f, indent=1, default=float)

# ---- compact summary ----
L = []
L.append(f"total instances={len(inst)}  success={len(ok)}  failed={len(inst)-len(ok)}")
L.append(f"{'activity':32s} {'n':>3s} {'emp_m':>8s} {'emp_sd':>7s} {'cv':>5s} {'family':18s} {'fit_m':>8s} {'fit_sd':>7s} {'ks':>6s}")
for act, r in results.items():
    ks = 'NA' if r['ks_p'] is None else f"{r['ks_p']:.2f}"
    L.append(f"{act:32s} {r['n']:3d} {r['emp_mean']:8.3f} {r['emp_std']:7.3f} {r['emp_cv']:5.2f} "
             f"{r['family']:18s} {r['fit_mean']:8.3f} {r['fit_std']:7.3f} {ks:>6s}")
    if r['family'] in ('triang', 'norm', 'expon', 'lognorm', 'gamma', 'weibull_min', 'uniform'):
        L.append(f"{'':32s}   params={ {k: round(v, 5) for k, v in r['params'].items()} }")
    elif r['family'] == 'empirical_quantiles':
        q = r['quantiles']
        L.append(f"{'':32s}   q[min,med,max]=[{q[0]:.3f},{q[10]:.3f},{q[-1]:.3f}]")
L.append('')
L.append('=== SPLIT (correct def) ===')
for act, s in split.items():
    L.append(f"{act}  welch_p={None if s['welch_p'] is None else round(s['welch_p'], 4)}")
    for res2, st in s['per_resource'].items():
        L.append(f"   {res2:8s} n={st['n']:3d} mean={st['mean']:8.3f} std={st['std']:7.3f} min={st['min']:8.3f} max={st['max']:8.3f} med={st['median']:8.3f}")
L.append('')
L.append('=== ARRIVALS ===')
L.append(json.dumps(arr, indent=1, default=float))
with open(f'{BASE}/final_summary.txt', 'w') as f:
    f.write('\n'.join(L))
print('\n'.join(L))
print('\nWROTE final_summary.txt + final_results.json')
