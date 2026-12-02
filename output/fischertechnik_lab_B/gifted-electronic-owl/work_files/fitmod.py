import numpy as np
from scipy import stats

CANDIDATES = ["norm", "expon", "lognorm", "gamma", "weibull_min", "uniform", "triang"]

def _fit_one(name, x):
    """Return (params_dict, aic, mean, std, p99) or None if fit fails/degenerate."""
    try:
        if name == "norm":
            loc, scale = stats.norm.fit(x)
            if scale <= 0: return None
            p = {"loc": loc, "scale": scale}
            dist = stats.norm
        elif name == "expon":
            loc, scale = stats.expon.fit(x)
            if scale <= 0: return None
            p = {"loc": loc, "scale": scale}
            dist = stats.expon
        elif name == "lognorm":
            s, loc, scale = stats.lognorm.fit(x)
            if scale <= 0 or s <= 0: return None
            p = {"s": s, "loc": loc, "scale": scale}
            dist = stats.lognorm
        elif name == "gamma":
            a, loc, scale = stats.gamma.fit(x)
            if scale <= 0 or a <= 0: return None
            p = {"a": a, "loc": loc, "scale": scale}
            dist = stats.gamma
        elif name == "weibull_min":
            c, loc, scale = stats.weibull_min.fit(x)
            if scale <= 0 or c <= 0: return None
            p = {"c": c, "loc": loc, "scale": scale}
            dist = stats.weibull_min
        elif name == "uniform":
            loc, scale = stats.uniform.fit(x)
            if scale <= 0: return None
            p = {"loc": loc, "scale": scale}
            dist = stats.uniform
        elif name == "triang":
            c, loc, scale = stats.triang.fit(x)
            if scale <= 0: return None
            p = {"c": c, "loc": loc, "scale": scale}
            dist = stats.triang
        else:
            return None
        # moments
        m = dist.mean(**p)
        sd = dist.std(**p)
        p99 = dist.ppf(0.99, **p)
        # log-likelihood for AIC
        llf = dist.logpdf(x, **p).sum()
        k = len(p)
        aic = 2*k - 2*llf
        return (p, aic, m, sd, p99, dist)
    except Exception:
        return None

def _ks_stat(x, cdf_vals):
    """KS statistic between sorted sample and a cdf evaluated at the sample."""
    n = len(x)
    xs = np.sort(x)
    F = cdf_vals[np.argsort(np.argsort(xs))]  # align F to sorted x
    d_plus = F - np.arange(n)/n
    d_minus = (np.arange(n)+1)/n - F
    return max(d_plus.max(), d_minus.max())

def bootstrap_ks_p(name, x, p, dist, n_boot=500, seed=0):
    """Lilliefors-type: refit params in every bootstrap sample; p = fraction of
    bootstrap KS stats >= observed KS stat."""
    rng = np.random.default_rng(seed)
    n = len(x)
    obs_stat = _ks_stat(x, dist.cdf(x, **p))
    stats_boot = []
    for _ in range(n_boot):
        xb = rng.choice(x, size=n, replace=True)
        r = _fit_one(name, xb)
        if r is None:
            continue
        pb = r[0]
        try:
            stats_boot.append(_ks_stat(xb, dist.cdf(xb, **pb)))
        except Exception:
            continue
    if len(stats_boot) < 100:
        return np.nan
    stats_boot = np.array(stats_boot)
    return float((stats_boot >= obs_stat).mean())

def gate(name, x, p, dist, min_parametric_n=30):
    """Return dict of gate checks + pass bool."""
    n = len(x)
    em = x.mean(); esd = x.std(ddof=1); emax = x.max()
    m = dist.mean(**p); sd = dist.std(**p); p99 = dist.ppf(0.99, **p)
    mean_ok = abs(m - em) <= 0.15*em
    std_ok = abs(sd - esd) <= 0.25*esd
    tail_ok = p99 <= 2*emax
    n_ok = n >= min_parametric_n
    return dict(n=n, em=em, esd=esd, emax=emax, m=m, sd=sd, p99=p99,
                mean_ok=mean_ok, std_ok=std_ok, tail_ok=tail_ok, n_ok=n_ok)

def fit_column(x, min_parametric_n=30, n_boot=2000, seed=0):
    """Full pipeline. Returns dict with recommendation."""
    x = np.asarray(x, dtype=float)
    x = x[x > 0]
    n = len(x)
    em = x.mean(); esd = x.std(ddof=1); emax = x.max()
    if n < 10:
        # triangular fallback
        c = (3*em - x.min() - emax)/(emax - x.min())
        c = float(np.clip(c, 0, 1))
        return dict(family="triang", n=n, em=em, esd=esd, emax=emax,
                    params={"c": c, "loc": float(x.min()), "scale": float(emax - x.min())},
                    fit_mean=em, fit_std=esd, ks_p=None, gate="N<10 -> triangular",
                    passed=False, candidates=[])
    results = []
    for name in CANDIDATES:
        r = _fit_one(name, x)
        if r is None:
            continue
        p, aic, m, sd, p99, dist = r
        g = gate(name, x, p, dist, min_parametric_n)
        g["name"] = name; g["aic"] = aic; g["params"] = p
        results.append(g)
    # candidates that pass moment/tail/n gates (KS checked after)
    prelim = [g for g in results if g["mean_ok"] and g["std_ok"] and g["tail_ok"] and g["n_ok"]]
    prelim.sort(key=lambda g: g["aic"])
    chosen = None
    for g in prelim[:3]:  # bootstrap-KS only for top-3 AIC candidates
        name = g["name"]
        dist = getattr(stats, name)
        ks_p = bootstrap_ks_p(name, x, g["params"], dist, n_boot=n_boot, seed=seed)
        g["ks_p"] = ks_p
        if (not np.isnan(ks_p)) and ks_p >= 0.05:
            chosen = g
            break
    if chosen is not None:
        return dict(family=chosen["name"], n=n, em=em, esd=esd, emax=emax,
                    params=chosen["params"], fit_mean=chosen["m"], fit_std=chosen["sd"],
                    ks_p=chosen["ks_p"], gate="parametric passed", passed=True,
                    candidates=results)
    else:
        # empirical quantile fallback
        qs = np.quantile(x, np.linspace(0, 1, 21))
        return dict(family="empirical_quantiles", n=n, em=em, esd=esd, emax=emax,
                    params={}, quantiles=qs.tolist(),
                    quantile_probs=np.linspace(0,1,21).tolist(),
                    fit_mean=em, fit_std=esd, ks_p=None,
                    gate="fallback: empirical quantiles (no parametric passed)",
                    passed=False, candidates=results)
