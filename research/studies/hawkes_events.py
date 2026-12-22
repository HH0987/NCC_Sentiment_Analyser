"""PREREG46: corporate distress as a marked, networked self-exciting (Hawkes) process on 8-K events.
    python research/studies/hawkes_events.py
"""
import math
import os
import sys

import numpy as np
import pandas as pd
from numba import njit

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(CODE)
OUT, DATA = os.path.join(HERE, "out"), os.path.join(HERE, "data")
sys.path.insert(0, CODE)
T0 = pd.Timestamp("2005-01-01")
TRAIN_END = (pd.Timestamp("2013-12-31") - T0).days + 1.0
TEST_START, TEST_END = (pd.Timestamp("2015-01-01") - T0).days * 1.0, (pd.Timestamp("2024-12-31") - T0).days + 1.0
TRUNC = 730.0
MARKS = ["1.02", "1.03", "2.04", "2.05", "2.06", "3.01", "4.01", "4.02", "CFO"]
NAMES = ["agreement ended", "bankruptcy", "debt acceleration", "restructuring", "impairment", "delisting notice", "auditor change", "restatement", "CFO left"]
SEV = [1, 2, 5]
K = len(MARKS)
LOG = []


def note(s):
    print(s, flush=True)
    LOG.append(str(s))


# ------------------------------------------------------------------ data
def load():
    e = pd.read_csv(os.path.join(DATA, "events_8k.csv.gz"), usecols=["cik", "filed", "items", "cfo_leaving"], dtype=str)
    e["filed"] = pd.to_datetime(e["filed"], errors="coerce")
    e["cik"] = pd.to_numeric(e["cik"], errors="coerce")
    e = e.dropna(subset=["filed", "cik"])
    e = e[e.filed >= T0]
    e["t"] = (e.filed - T0).dt.days.astype(float)
    win = e.groupby("cik")["t"].agg(["min", "max"])
    all8k = e[["cik", "t"]]
    it = e["items"].fillna("")
    rows = []
    for k, m in enumerate(MARKS):
        mask = (e["cfo_leaving"] == "True") if m == "CFO" else it.str.contains(rf"\b{m.replace('.', r'[.]')}\b")
        rows.append(pd.DataFrame({"cik": e.loc[mask, "cik"].values, "t": e.loc[mask, "t"].values, "k": k}))
    E = pd.concat(rows).drop_duplicates().sort_values(["cik", "t", "k"]).reset_index(drop=True)
    sic = pd.read_csv(os.path.join(DATA, "supplier", "sic.csv.gz"), index_col=0)["sic"]
    links = pd.read_csv(os.path.join(DATA, "supplier", "links.csv.gz"), parse_dates=["known"])[["supplier", "customer", "known"]]
    links["tk"] = (links["known"] - T0).dt.days.astype(float).clip(lower=0)
    links = links.sort_values("tk").drop_duplicates(["supplier", "customer"])
    note(f"Adverse events from 2005: {len(E):,} at {E.cik.nunique():,} firms; firms with any 8-K: {len(win):,}; customer-supplier links: {len(links):,}")
    return E, win, all8k, sic, links


class Model:
    """Arrays for one sample of events (all events up to t_max), plus structure."""

    def __init__(self, E, win, sic, links, t_max):
        E = E[E.t < t_max]
        self.ciks = np.array(sorted(set(win.index)))
        self.fidx = {c: i for i, c in enumerate(self.ciks)}
        self.f = E.cik.map(self.fidx).values.astype(np.int64)
        self.t = E.t.values.astype(np.float64)
        self.k = E.k.values.astype(np.int64)
        o = np.lexsort((self.t, self.f))
        self.f, self.t, self.k = self.f[o], self.t[o], self.k[o]
        nf = len(self.ciks)
        self.s = win["min"].reindex(self.ciks).values.astype(np.float64)
        self.e = np.minimum(win["max"].reindex(self.ciks).values.astype(np.float64) + 1, t_max)
        self.fstart = np.searchsorted(self.f, np.arange(nf))
        self.fend = np.searchsorted(self.f, np.arange(nf), side="right")
        s3 = (pd.to_numeric(pd.Series(self.ciks).map(sic), errors="coerce") // 10).fillna(-1).astype(int).values
        self.grp = s3
        gs = pd.Series(s3).value_counts()
        self.gsize = pd.Series(s3).map(gs).values.astype(np.float64)
        self.gsize[s3 < 0] = 0
        # events sorted by group for peer recursion
        g_of_event = s3[self.f]
        self.peer_ok = (g_of_event >= 0) & (self.gsize[self.f] > 1)
        self.go = np.lexsort((self.t, g_of_event))
        self.g_ev = g_of_event[self.go]
        # links: supplier index -> customer indices (with start time)
        L = links[links.supplier.isin(self.fidx) & links.customer.isin(self.fidx)]
        self.cust_of = {}
        self.supp_of = {}
        for s_, c_, tk in zip(L.supplier, L.customer, L.tk):
            a, b = self.fidx[s_], self.fidx[c_]
            self.cust_of.setdefault(a, []).append((b, tk))
            self.supp_of.setdefault(b, []).append((a, tk))


# ------------------------------------------------------------------ numba kernels
@njit(cache=True)
def self_pairs(fstart, fend, t, trunc):
    n = 0
    for f in range(len(fstart)):
        for i in range(fstart[f], fend[f]):
            j = i - 1
            while j >= fstart[f] and t[i] - t[j] <= trunc:
                if t[j] < t[i]:
                    n += 1
                j -= 1
    pi = np.empty(n, np.int64)
    pj = np.empty(n, np.int64)
    d = np.empty(n, np.float64)
    c = 0
    for f in range(len(fstart)):
        for i in range(fstart[f], fend[f]):
            j = i - 1
            while j >= fstart[f] and t[i] - t[j] <= trunc:
                if t[j] < t[i]:
                    pi[c] = i
                    pj[c] = j
                    d[c] = t[i] - t[j]
                    c += 1
                j -= 1
    return pi, pj, d


@njit(cache=True)
def decayed_sum_before(t_sorted, key_sorted, beta):
    """For events sorted by (key, t): S_i = sum over earlier events (strictly earlier time) with the same key of beta*exp(-beta*dt)."""
    n = len(t_sorted)
    S = np.zeros(n)
    acc = 0.0
    last_t = 0.0
    i = 0
    while i < n:
        j = i
        while j < n and key_sorted[j] == key_sorted[i] and t_sorted[j] == t_sorted[i]:
            j += 1
        if i == 0 or key_sorted[i] != key_sorted[i - 1]:
            acc = 0.0
        else:
            acc = acc * math.exp(-beta * (t_sorted[i] - last_t))
        for q in range(i, j):
            S[q] = acc
        acc += beta * (j - i)
        last_t = t_sorted[i]
        i = j
    return S


@njit(cache=True)
def peer_comp(g_ev, t_g, f_g, grp_firms_start, grp_firms_ptr, firm_s, firm_e, gsize_f, beta, w0, w1):
    """Sum over peer events j and other firms f in the same group of the kernel mass falling inside f's window ∩ [w0, w1], divided by (N-1)."""
    total = 0.0
    n = len(t_g)
    for idx in range(n):
        g = g_ev[idx]
        if g < 0:
            continue
        tj = t_g[idx]
        a, b = grp_firms_start[g], grp_firms_start[g + 1]
        for q in range(a, b):
            fi = grp_firms_ptr[q]
            if fi == f_g[idx]:
                continue
            lo = max(firm_s[fi], w0, tj)
            hi = min(firm_e[fi], w1)
            if hi <= lo or gsize_f[fi] <= 1:
                continue
            total += (math.exp(-beta * (lo - tj)) - math.exp(-beta * (hi - tj))) / (gsize_f[fi] - 1)
    return total


def kernel_mass(t_parent, lo, hi, beta, trunc=None):
    hi2 = hi if trunc is None else np.minimum(hi, t_parent + trunc)
    lo2 = np.maximum(lo, t_parent)
    m = np.exp(-beta * (lo2 - t_parent)) - np.exp(-beta * (hi2 - t_parent))
    return np.where(hi2 > lo2, m, 0.0)


# ------------------------------------------------------------------ fitting
class Fit:
    def __init__(self, M, variant, iters=60):
        self.M, self.variant = M, variant
        nf = len(M.ciks)
        n = len(M.t)
        T = np.maximum(M.e - M.s, 30.0)
        self.T = T
        cnt = np.zeros((nf, K))
        np.add.at(cnt, (M.f, M.k), 1)
        self.mu = cnt / T[:, None] * (1.0 if variant == "P" else 0.5)
        self.beta = math.log(2) / 30
        self.A = np.full((K, K), 0.02)
        self.ap = np.full(K, 0.01)
        self.acs = np.full(K, 0.01)
        self.asc = np.full(K, 0.01)
        if variant == "P":
            self.ll = self.loglik()
            return
        self.pi, self.pj, self.d = self_pairs(M.fstart, M.fend, M.t, TRUNC)
        self._prep_groups()
        for it in range(iters):
            self.em_step()
        self.ll = self.loglik()

    def _prep_groups(self):
        M = self.M
        grp = M.grp
        G = grp.max() + 1 if grp.max() >= 0 else 1
        order = np.argsort(grp, kind="stable")
        order = order[grp[order] >= 0]
        starts = np.searchsorted(grp[order], np.arange(G + 1))
        self.gfs, self.gfp = starts.astype(np.int64), order.astype(np.int64)

    def network_terms(self, beta):
        M = self.M
        n = len(M.t)
        # own untruncated decayed sums, and group sums, at each event (strictly earlier times)
        S_own = decayed_sum_before(M.t, M.f, beta)
        go = M.go
        Sg = np.zeros(n)
        Sg[go] = decayed_sum_before(M.t[go], M.g_ev, beta)
        peer = np.where(M.peer_ok, (Sg - S_own) / np.maximum(M.gsize[M.f] - 1, 1), 0.0)
        # links: sum of linked firms' decayed sums at each event time
        cs = np.zeros(n)
        sc = np.zeros(n)
        times = {f: M.t[M.fstart[f]:M.fend[f]] for f in set(list(M.cust_of) + list(M.supp_of) + [c for v in M.cust_of.values() for c, _ in v] + [s for v in M.supp_of.values() for s, _ in v])}

        def S_at(fi, tt):
            ts = times.get(fi)
            if ts is None or len(ts) == 0:
                return np.zeros_like(tt)
            dt = tt[:, None] - ts[None, :]
            return np.where(dt > 0, beta * np.exp(-beta * np.clip(dt, 0, None)), 0.0).sum(1)
        for f, lst in M.cust_of.items():
            a, b = M.fstart[f], M.fend[f]
            if b > a:
                for c, tk in lst:
                    tt = M.t[a:b]
                    cs[a:b] += np.where(tt >= tk, S_at(c, tt), 0.0)
        for f, lst in M.supp_of.items():
            a, b = M.fstart[f], M.fend[f]
            if b > a:
                for s_, tk in lst:
                    tt = M.t[a:b]
                    sc[a:b] += np.where(tt >= tk, S_at(s_, tt), 0.0)
        return peer, cs, sc

    def compensators(self, beta, w0=-1e9, w1=1e18, firms=None):
        """Kernel mass inside each firm's window for self (by parent type), peer, and link terms."""
        M = self.M
        lo_f = np.maximum(M.s, w0)
        hi_f = np.minimum(M.e, w1)
        if firms is not None:
            keep = np.zeros(len(M.ciks), bool)
            keep[firms] = True
            hi_f = np.where(keep, hi_f, lo_f)
        own = kernel_mass(M.t, lo_f[M.f], hi_f[M.f], beta, TRUNC)
        self_by_type = np.bincount(M.k, weights=own, minlength=K)
        if self.variant != "N":
            return self_by_type, 0.0, 0.0, 0.0
        gev = M.g_ev
        pc = peer_comp(gev, M.t[M.go], M.f[M.go], self.gfs, self.gfp, lo_f, hi_f, M.gsize, beta, -1e18, 1e18)
        ccs = csc = 0.0
        for f, lst in M.cust_of.items():
            for c, tk in lst:
                ts = M.t[M.fstart[c]:M.fend[c]]
                ccs += kernel_mass(ts, max(lo_f[f], tk), hi_f[f], beta).sum()
        for f, lst in M.supp_of.items():
            for s_, tk in lst:
                ts = M.t[M.fstart[s_]:M.fend[s_]]
                csc += kernel_mass(ts, max(lo_f[f], tk), hi_f[f], beta).sum()
        return self_by_type, pc, ccs, csc

    def intensity_parts(self, beta=None):
        M = self.M
        beta = self.beta if beta is None else beta
        bg = self.mu[M.f, M.k]
        g = beta * np.exp(-beta * self.d)
        v = self.A[M.k[self.pj], M.k[self.pi]] * g
        selfsum = np.bincount(self.pi, weights=v, minlength=len(M.t))
        if self.variant == "N":
            peer, cs, sc = self.network_terms(beta)
            P, C1, C2 = self.ap[M.k] * peer, self.acs[M.k] * cs, self.asc[M.k] * sc
        else:
            P = C1 = C2 = np.zeros(len(M.t))
        return bg, v, selfsum, P, C1, C2

    def em_step(self):
        M = self.M
        bg, v, selfsum, P, C1, C2 = self.intensity_parts()
        lam = bg + selfsum + P + C1 + C2
        lam = np.maximum(lam, 1e-300)
        p0 = bg / lam
        pp = v / lam[self.pi]
        nf = len(M.ciks)
        num_mu = np.zeros((nf, K))
        np.add.at(num_mu, (M.f, M.k), p0)
        self.mu = num_mu / self.T[:, None]
        num_A = np.zeros((K, K))
        np.add.at(num_A, (M.k[self.pj], M.k[self.pi]), pp)
        comp_self, pc, ccs, csc = self.compensators(self.beta)
        self.A = num_A / np.maximum(comp_self, 1e-12)[:, None]
        if self.variant == "N":
            self.ap = np.bincount(M.k, weights=P / lam, minlength=K) / max(pc, 1e-12)
            self.acs = np.bincount(M.k, weights=C1 / lam, minlength=K) / max(ccs, 1e-12)
            self.asc = np.bincount(M.k, weights=C2 / lam, minlength=K) / max(csc, 1e-12)
        w = pp.sum()
        self.beta = float(np.clip(w / max((pp * self.d).sum(), 1e-12), math.log(2) / 700, math.log(2) / 0.5))

    def loglik(self, w0=-1e9, w1=1e18, firms=None, M_eval=None):
        """Log-likelihood of events in [w0, w1) for the given firms, using this fit's parameters on M_eval's history."""
        fit = self if M_eval is None else self.transfer(M_eval)
        M = fit.M
        if fit.variant == "P":
            lam = fit.mu[M.f, M.k]
            comp = 0.0
        else:
            bg, v, selfsum, P, C1, C2 = fit.intensity_parts()
            lam = bg + selfsum + P + C1 + C2
        inwin = (M.t >= w0) & (M.t < w1)
        if firms is not None:
            keep = np.zeros(len(M.ciks), bool)
            keep[firms] = True
            inwin &= keep[M.f]
        ll_ev = np.log(np.maximum(lam[inwin], 1e-300)).sum()
        lo_f, hi_f = np.maximum(M.s, w0), np.minimum(M.e, w1)
        dur = np.clip(hi_f - lo_f, 0, None)
        if firms is not None:
            dur = np.where(np.isin(np.arange(len(M.ciks)), firms), dur, 0)
        comp = (fit.mu.sum(1) * dur).sum()
        if fit.variant != "P":
            cs_, pc, ccs, csc = fit.compensators(fit.beta, w0, w1, firms)
            comp += (cs_ * fit.A.sum(1)).sum() + pc * fit.ap.sum() + ccs * fit.acs.sum() + csc * fit.asc.sum()
        return ll_ev - comp, int(inwin.sum())

    def transfer(self, M2):
        """Same parameters applied to a longer event history M2 (firms keep their fitted background rates; new firms get the mean)."""
        g = Fit.__new__(Fit)
        g.M, g.variant = M2, self.variant
        g.beta, g.A, g.ap, g.acs, g.asc = self.beta, self.A, self.ap, self.acs, self.asc
        mu_mean = self.mu[self.T > 365].mean(0)
        mu2 = np.tile(mu_mean, (len(M2.ciks), 1))
        idx = {c: i for i, c in enumerate(self.M.ciks)}
        for j, c in enumerate(M2.ciks):
            i = idx.get(c)
            if i is not None and self.T[i] > 365:
                # amendment 1: shrink each firm's background towards the population rate with one pseudo-year
                mu2[j] = (self.mu[i] * self.T[i] + mu_mean * 365) / (self.T[i] + 365)
        g.mu = mu2
        g.T = np.maximum(M2.e - M2.s, 30.0)
        if self.variant != "P":
            g.pi, g.pj, g.d = self_pairs(M2.fstart, M2.fend, M2.t, TRUNC)
            g._prep_groups()
        return g

    # expected severe events in (tau, tau + H] from each source, for every firm
    def expected(self, tau, H=365.0):
        M = self.M
        nf = len(M.ciks)
        sev_mu = self.mu[:, SEV].sum(1) * H
        out_self = np.zeros(nf)
        out_net = np.zeros(nf)
        if self.variant == "P":
            return sev_mu, out_self, out_net
        b = self.beta
        past = M.t < tau
        age = tau - M.t
        live = past & (age < TRUNC)
        mass = np.where(live, np.exp(-b * age) - np.exp(-b * np.minimum(age + H, TRUNC)), 0.0)
        w = self.A[M.k][:, SEV].sum(1) * mass
        out_self = np.bincount(M.f, weights=w, minlength=nf)
        if self.variant == "N":
            dec = np.where(past, np.exp(-b * np.clip(age, 0, None)), 0.0)
            own = np.bincount(M.f, weights=dec, minlength=nf)
            gsum = pd.Series(dec).groupby(M.grp[M.f]).sum()
            gs = pd.Series(M.grp).map(gsum).fillna(0).values
            peer = np.where((M.grp >= 0) & (M.gsize > 1), (gs - own) / np.maximum(M.gsize - 1, 1), 0.0)
            fac = (1 - math.exp(-b * H))
            out_net = self.ap[SEV].sum() * peer * fac
            for f, lst in M.cust_of.items():
                for c, tk in lst:
                    if tau >= tk:
                        out_net[f] += self.acs[SEV].sum() * own[c] * fac
            for f, lst in M.supp_of.items():
                for s_, tk in lst:
                    if tau >= tk:
                        out_net[f] += self.asc[SEV].sum() * own[s_] * fac
        return sev_mu, out_self, out_net


# ------------------------------------------------------------------ tests
def test2_and_3(fits_full, E, win, all8k, Mfull):
    import statsmodels.api as sm
    from sklearn.metrics import roc_auc_score
    S_, N_ = fits_full["S"], fits_full["N"]
    qe = pd.date_range("2006-03-31", "2023-12-31", freq="QE")
    k8 = all8k.copy()
    k8["fi"] = k8.cik.map(Mfull.fidx)
    k8 = k8.dropna(subset=["fi"])
    t8 = {int(f): np.sort(g.values) for f, g in k8.groupby("fi")["t"]}
    ev_t = {}
    for f in range(len(Mfull.ciks)):
        a, b = Mfull.fstart[f], Mfull.fend[f]
        ev_t[f] = (Mfull.t[a:b], Mfull.k[a:b])
    rows = []
    for q in qe:
        tau = float((q - T0).days + 1)
        es_mu, es_self, _ = S_.expected(tau)
        en_mu, en_self, en_net = N_.expected(tau)
        for f in range(len(Mfull.ciks)):
            tt = t8.get(f)
            if tt is None:
                continue
            lo_i, hi_i = np.searchsorted(tt, [tau - 730, tau])
            if hi_i - lo_i == 0:
                continue
            ts, ks = ev_t[f]
            past = ts < tau
            rec = past & (ts >= tau - 365)
            c = np.bincount(ks[rec], minlength=K)
            fut = (ts >= tau) & (ts < tau + 365)
            y = bool(np.isin(ks[fut], SEV).any())
            n8 = np.searchsorted(tt, tau) - np.searchsorted(tt, tau - 365)
            rows.append([q, f, y, *c, math.log1p(past.sum()), math.log1p(n8), es_mu[f] + es_self[f], en_mu[f] + en_self[f], en_net[f]])
    cols = ["q", "f", "y"] + [f"c_{m}" for m in MARKS] + ["l_hist", "l_8k", "E_S", "E_Nself", "E_Nnet"]
    D = pd.DataFrame(rows, columns=cols)
    for c in ("E_S", "E_Nself", "E_Nnet"):
        D["log_" + c] = np.log(D[c] + 1e-4)
    D["log_E_N"] = np.log(D["E_Nself"] + D["E_Nnet"] + 1e-4)
    base = [f"c_{m}" for m in MARKS] + ["l_hist", "l_8k"]
    specs = {"(i) event counts": base, "(ii) model alone": ["log_E_N"], "(iii) counts + self-excitation": base + ["log_E_S"],
             "(iv) + network": base + ["log_E_Nself", "log_E_Nnet"]}
    tr = D[D.q.dt.year <= 2012]
    te = D[D.q.dt.year >= 2015]
    res, coef = {}, {}
    for name, cols_ in specs.items():
        cols_ = [c for c in cols_ if tr[c].std() > 0]
        mu, sd = tr[cols_].mean(), tr[cols_].std()
        Z = lambda X: (X[cols_] - mu) / sd
        m = sm.GLM(tr.y.astype(float), sm.add_constant(Z(tr)), family=sm.families.Binomial()).fit()
        p = m.predict(sm.add_constant(Z(te), has_constant="add"))
        aucs = [roc_auc_score(g.y, p[g.index]) for _, g in te.groupby("q") if g.y.nunique() == 2]
        br = ((p - te.y) ** 2).mean()
        ref = ((tr.y.mean() - te.y) ** 2).mean()
        res[name] = (np.mean(aucs), 1 - br / ref)
        if name.startswith("(iv)"):
            m2 = sm.GLM(te.y.astype(float), sm.add_constant(Z(te)), family=sm.families.Binomial()).fit()
            coef = {c: (m.params[c], m.tvalues[c], m2.params[c], m2.tvalues[c]) for c in ("log_E_Nself", "log_E_Nnet") if c in cols_}
            if "log_E_Nnet" not in cols_:
                note("Network term for severe events is identically zero in training (fitted peer and link rates into severe types are 0); dropped from (iv)")
    base_rate = (tr.y.mean(), te.y.mean(), len(tr), len(te))

    # Test 3: price
    C = pd.read_parquet(os.path.join(DATA, "supplier", "close.parquet")).astype(float)
    C.index = pd.to_datetime(C.index)
    T = pd.read_csv(os.path.join(DATA, "supplier", "tickers.csv.gz")).drop_duplicates("cik")
    tick = {Mfull.fidx[c]: t for c, t in zip(T.cik, T.ticker) if c in Mfull.fidx and t in C.columns}
    Mo = C.resample("ME").last()
    R = Mo.pct_change(fill_method=None).shift(-1)
    ls, prev = [], None
    months = Mo.index[(Mo.index >= "2014-12-31") & (Mo.index <= "2025-05-31")]
    for m in months:
        tau = float((m - T0).days + 1)
        mu_, s_, n_ = N_.expected(tau)
        sc = pd.Series({tick[f]: mu_[f] + s_[f] + n_[f] for f in tick})
        r = R.loc[m, sc.index].dropna()
        sc = sc[r.index]
        if len(sc) < 50:
            continue
        qv = sc.rank(pct=True)
        lo, hi = set(sc[qv <= 0.2].index), set(sc[qv > 0.8].index)
        ret = r[list(lo)].mean() - r[list(hi)].mean()
        turn = 1.0 if prev is None else (len(lo ^ prev[0]) / max(len(lo), 1) + len(hi ^ prev[1]) / max(len(hi), 1)) / 2
        ls.append((m + pd.offsets.MonthEnd(1), ret - 2 * 0.003 * turn))
        prev = (lo, hi)
    LS = pd.Series(dict(ls))
    from publication_split import french
    f5 = french("F-F_Research_Data_5_Factors_2x3_CSV.zip")
    mom = french("F-F_Momentum_Factor_CSV.zip").iloc[:, 0].rename("Mom")
    X = f5[["Mkt-RF", "SMB", "HML", "RMW", "CMA"]].join(mom).reindex(LS.index)
    d = pd.concat([LS.rename("y"), X], axis=1).dropna()
    reg = sm.OLS(d.y, sm.add_constant(d.drop(columns="y"))).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    return res, coef, base_rate, LS, reg


def main():
    E, win, all8k, sic, links = load()
    Mtr = Model(E, win[win["min"] < TRAIN_END], sic, links, TRAIN_END)
    note(f"Training sample: {len(Mtr.t):,} events, {len(Mtr.ciks):,} firms")
    fits = {}
    for v in ("P", "S", "N"):
        fits[v] = Fit(Mtr, v)
        ll, n = fits[v].ll
        note(f"Fitted {v}: training log-likelihood {ll:,.0f} over {n:,} events")
    Mfull = Model(E, win, sic, links, TEST_END)
    seen = np.array([Mfull.fidx[c] for c in Mtr.ciks if c in Mfull.fidx and Mtr.e[Mtr.fidx[c]] - Mtr.s[Mtr.fidx[c]] > 365])
    ll_test = {}
    for v in ("P", "S", "N"):
        ll, n = fits[v].loglik(TEST_START, TEST_END, seen, Mfull)
        ll_test[v] = (ll, n)
    fits_full = {v: fits[v].transfer(Mfull) for v in ("S", "N")}
    res, coef, br, LS, reg = test2_and_3(fits_full, E, win, all8k, Mfull)

    S, N = fits["S"], fits["N"]
    eig = lambda A: float(np.max(np.abs(np.linalg.eigvals(A))))
    f = lambda x: f"{x:.3f}"
    L = ["# PREREG46 — Corporate distress as a self-exciting cascade", "", *[f"- {x}" for x in LOG], "",
         "## Fitted structure (training 2005-2013)", "",
         f"- Self-only model: half-life {math.log(2) / S.beta:.0f} days; branching ratio (leading eigenvalue of A) {eig(S.A):.2f}",
         f"- Network model, peer rate by child type: " + ", ".join(f"{NAMES[j]} {N.ap[j]:.5f}" for j in range(K)),
         f"- Network model: half-life {math.log(2) / N.beta:.0f} days; branching ratio {eig(N.A):.2f}; expected severe-type children per peer event (shared across the industry) {N.ap[SEV].sum():.4f}, all types {N.ap.sum():.4f}; per customer event to its supplier {N.acs.sum():.3f}; per supplier event to its customer {N.asc.sum():.3f}", "",
         "Triggering matrix A (network model): expected events of the column type triggered by one event of the row type.", "",
         "| Parent \\ child | " + " | ".join(NAMES) + " |", "|---" * (K + 1) + "|"]
    for i in range(K):
        L.append(f"| {NAMES[i]} | " + " | ".join(f"{N.A[i, j]:.3f}" for j in range(K)) + " |")
    L += ["", "## Test 1 — log-likelihood per event on 2015-2024 (parameters fixed from training)", ""]
    for v, lab in (("P", "Poisson (background only)"), ("S", "Self-excitation"), ("N", "Self + network")):
        L.append(f"- {lab}: {ll_test[v][0] / max(ll_test[v][1], 1):.4f} nats per event ({ll_test[v][1]:,} events)")
    gS = (ll_test["S"][0] - ll_test["P"][0]) / max(ll_test["P"][1], 1)
    gN = (ll_test["N"][0] - ll_test["S"][0]) / max(ll_test["P"][1], 1)
    L += [f"- Gain S over P: {gS:+.4f} (pass ≥ 0.01: {'YES' if gS >= 0.01 else 'no'}); gain N over S: {gN:+.4f} (pass ≥ 0.005: {'YES' if gN >= 0.005 else 'no'})", "",
          "## Test 2 — forecasting a severe event (bankruptcy, debt acceleration, delisting notice) within a year", "",
          f"Train quarter-ends 2006-2012: {br[2]:,} firm-quarters, event rate {br[0]:.1%}; test 2015-2023: {br[3]:,}, rate {br[1]:.1%}.", "",
          "| Predictors | Out-of-sample AUC | Brier skill |", "|---|---|---|"]
    for k_, (a, b) in res.items():
        L.append(f"| {k_} | {f(a)} | {b:+.3f} |")
    g3 = res["(iii) counts + self-excitation"][0] - res["(i) event counts"][0]
    g4 = res["(iv) + network"][0] - res["(iii) counts + self-excitation"][0]
    stable = "log_E_Nnet" in coef and np.sign(coef["log_E_Nnet"][0]) == np.sign(coef["log_E_Nnet"][2]) and abs(coef["log_E_Nnet"][3]) >= 2
    L += ["", "Coefficients in (iv), standardised (train | test refit): " + "; ".join(f"{c} {v[0]:+.3f} (t {v[1]:.1f}) | {v[2]:+.3f} (t {v[3]:.1f})" for c, v in coef.items()),
          f"- Gain from self-excitation over counts: {g3:+.3f} AUC (pass ≥ 0.01: {'YES' if g3 >= 0.01 else 'no'})",
          f"- Gain from network: {g4:+.3f} AUC (pass ≥ 0.005 and stable sign with |t| ≥ 2 on test: {'YES' if (g4 >= 0.005 and stable) else 'no'})", "",
          "## Test 3 — is cascade risk priced? (long low-risk fifth, short high-risk fifth; current listings only)", ""]
    if len(LS) > 24:
        from supplier_squeeze import nw_t
        t = nw_t(LS.values, 3)
        yrs = len(LS) / 12
        S_, lo, hi = t / math.sqrt(yrs), (t - 1.645) / math.sqrt(yrs), (t + 1.645) / math.sqrt(yrs)
        vd = "REJECT" if hi < 0.5 else ("CONTINUE" if S_ >= 0.5 and lo > 0 else "UNDETERMINED")
        L += [f"- {len(LS)} months from 2015: mean {LS.mean() * 12:+.1%} a year net of costs; NW t {t:.2f}; Sharpe {S_:.2f} (90% range {lo:.2f} to {hi:.2f}) → {vd}",
              f"- Alpha against French 5 factors + momentum: {reg.params['const'] * 12:+.1%} a year (t {reg.tvalues['const']:.2f}); market beta {reg.params['Mkt-RF']:+.2f}"]
    open(os.path.join(OUT, "hawkes_events.md"), "w").write("\n".join(L))
    pd.DataFrame(N.A, index=NAMES, columns=NAMES).to_csv(os.path.join(OUT, "hawkes_matrix.csv"))
    print("\n".join(L))


if __name__ == "__main__":
    main()
