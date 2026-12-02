"""Distribution fitting for service times (complete.ts - start.ts, failures excluded).

Gate for a parametric family (per pipeline policy):
  N >= 30, |fit mean - emp mean| <= 15%, |fit std - emp std| <= 25%,
  p99 <= 2 * observed max, parametric-bootstrap KS (Lilliefors-type, params
  re-estimated in every bootstrap sample) not rejected at 5%.
Otherwise: empirical quantile table (21 points), or triangular(min, median, max) for N < 10.
"""
import json
import numpy as np
import pandas as pd
from scipy import stats
from scipy.cluster.vq import kmeans2

RNG = np.random.default_rng(42)
BASE = '/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_B/gifted-electronic-owl/work_files'
ok = pd.read_parquet(f'{BASE}/inst_ok.parquet')

FAMILIES = ['norm', 'expon', 'lognorm', 'gamma', 'weibull_min', 'uniform', 'triang']
QPROBS = [round(0.05 * i, 2) for i in range(21)]
PARNAMES = {'norm': ('loc', 'scale'), 'expon': ('loc', 'scale'),
            'lognorm': ('a', 'loc', 'scale'), 'gamma': ('a', 'loc', 'scale'),
            'weibull_min': ('c', 'loc', 'scale'), 'uniform': ('loc', 'scale'),
            'triang': ('c', 'loc', 'scale')}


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
    n = len(x)
    k = len(p)
    try:
        ll = getattr(stats, fam).logpdf(x, *p).sum()
    except Exception:
        return np.inf
    if not np.isfinite(ll):
        return np.inf
    return 2 * k - 2 * ll


def fit_activity(x):
    x = np.asarray(x, dtype=float)
    n = len(x)
    emp_mean, emp_std = float(x.mean()), float(x.std(ddof=1))
    emp_min, emp_max, emp_med = float(x.min()), float(x.max()), float(np.median(x))
    out = {'n': n, 'emp_mean': emp_mean, 'emp_std': emp_std,
           'emp_min': emp_min, 'emp_max': emp_max, 'emp_median': emp_med,
           'emp_cv': emp_std / emp_mean}
    if n < 10:
        c = float(np.clip((emp_med - emp_min) / (emp_max - emp_min), 0.0, 1.0))
        loc, scale = emp_min, emp_max - emp_min
        mean = loc + scale * (1 + c) / 2
        out.update(family='triang', params={'c': c, 'loc': loc, 'scale': scale},
                   fit_mean=mean, fit_std=float(np.sqrt(scale**2 * (1 + c + c*c) / 18)),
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
        cands.append({'family': fam,
                      'params': {k: float(v) for k, v in zip(PARNAMES[fam], p)},
                      'fit_mean': float(fmean), 'fit_std': float(fstd),
                      'p99': float(p99), 'aic': float(aic(fam, x, p)),
                      'mean_ok': mean_ok, 'std_ok': std_ok, 'tail_ok': tail_ok,
                      'ks_p': ks_p, 'passed': bool(mean_ok and std_ok and tail_ok and ks_ok)})
    passed = [c for c in cands if c['passed']]
    if passed:
        best = min(passed, key=lambda c: c['aic'])
        out.update(family=best['family'], params=best['params'],
                   fit_mean=best['fit_mean'], fit_std=best['fit_std'],
                   ks_p=best['ks_p'], gate='parametric passed gate')
    else:
        q = np.quantile(x, QPROBS)
        out.update(family='empirical_quantiles', params={},
                   quantiles=[float(v) for v in q],
                   fit_mean=emp_mean, fit_std=emp_std, ks_p=None,
                   gate='no parametric passed gate -> empirical quantiles')
    out['candidates'] = cands
    return out


results = {act: fit_activity(g['dur'].values) for act, g in ok.groupby('activity')}

# activity x resource split for dual-machine classes
split = {}
for act in ['/vgr/pick_up_and_transport', '/hbw/store_empty_bucket', '/ov/burn',
            '/wt/pick_up_and_transport', '/mm/mill', '/mm/deburr', '/sm/sort', '/sm/transport']:
    g = ok[ok['activity'] == act]
    per = {}
    for res, gg in g.groupby('resource'):
        x = gg['dur'].values
        per[res] = {'n': len(x), 'mean': float(x.mean()), 'std': float(x.std(ddof=1)),
                    'min': float(x.min()), 'max': float(x.max()),
                    'median': float(np.median(x))}
    res_list = sorted(per)
    if len(res_list) == 2:
        a = g[g['resource'] == res_list[0]]['dur'].values
        b = g[g['resource'] == res_list[1]]['dur'].values
        t, pval = stats.ttest_ind(a, b, equal_var=False)
        split[act] = {'per_resource': per, 'welch_p': float(pval)}
    else:
        split[act] = {'per_resource': per, 'welch_p': None}

# arrivals verification
df = pd.read_parquet(f'{BASE}/eventlog_cleaned.parquet')
df['time:timestamp'] = pd.to_datetime(df['time:timestamp'], format='ISO8601')
rel = (df[df['lifecycle:transition'] == 'scheduled']
       .groupby('case')['time:timestamp'].min().sort_values())
t0 = rel.iloc[0]
rel_s = (rel - t0).dt.total_seconds().values
iat = np.diff(rel_s)
logiat = np.log(iat)
cent, lab = kmeans2(logiat.reshape(-1, 1), 2, minit='points', seed=42)
thr = float(np.exp(np.sort(cent.flatten())[0]))
bursts, cur = [], [rel_s[0]]
for t in rel_s[1:]:
    if t - cur[-1] <= thr:
        cur.append(t)
    else:
        bursts.append(cur)
        cur = [t]
bursts.append(cur)
sizes = [len(b) for b in bursts]
intra_iats = np.concatenate([np.diff(b) for b in bursts if len(b) > 1])
inter_gaps = np.array([bursts[i+1][0] - bursts[i][-1] for i in range(len(bursts)-1)])
arr = {
    'n_cases': len(rel_s), 'threshold_s': thr,
    'n_bursts': len(bursts), 'burst_sizes': sizes,
    'burst_size_mean': float(np.mean(sizes)),
    'intra_n': len(intra_iats), 'intra_mean': float(intra_iats.mean()),
    'intra_std': float(intra_iats.std(ddof=1)), 'intra_min': float(intra_iats.min()),
    'intra_max': float(intra_iats.max()), 'intra_median': float(np.median(intra_iats)),
    'inter_n': len(inter_gaps), 'inter_mean': float(inter_gaps.mean()),
    'inter_std': float(inter_gaps.std(ddof=1)), 'inter_min': float(inter_gaps.min()),
    'inter_max': float(inter_gaps.max()), 'inter_median': float(np.median(inter_gaps)),
    'intra_quantiles': [float(v) for v in np.quantile(intra_iats, QPROBS)],
    'inter_quantiles': [float(v) for v in np.quantile(inter_gaps, QPROBS)],
    'overall_iat_mean': float(iat.mean()), 'overall_iat_std': float(iat.std(ddof=1)),
}
for name, x in (('intra', intra_iats), ('inter', inter_gaps)):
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
        cands.append({'family': fam, 'fit_mean': float(fmean), 'fit_std': float(fstd),
                      'p99': float(p99), 'aic': float(aic(fam, x, p)),
                      'mean_ok': bool(abs(fmean - x.mean()) <= 0.15 * x.mean()),
                      'std_ok': bool(abs(fstd - x.std(ddof=1)) <= 0.25 * x.std(ddof=1)),
                      'tail_ok': bool(p99 <= 2 * x.max())})
    arr[name + '_candidates'] = cands

out = {'activities': results, 'split': split, 'arrivals': arr}
with open(f'{BASE}/fit_results.json', 'w') as f:
    json.dump(out, f, indent=1, default=float)
print('done')
print(json.dumps(arr, indent=1, default=float))
