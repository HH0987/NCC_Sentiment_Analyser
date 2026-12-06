"""Strategy kinds. Each kind turns a small spec into daily returns; one shared evaluator explains them.

  cross_section  rank companies on a formula each month, buy the top group, sell the bottom
  event          enter when a daily condition fires on a company, hold N days, hedged with the universe
  calendar       hold the market on set days around a calendar event

To add a kind: write a method that returns dict(gross, net, turnover, ...) and add it to KINDS."""
import numpy as np
import pandas as pd

SWITCHES = ("rates_up", "rates_down", "yields_up", "yields_down", "dollar_up", "dollar_down", "stress", "calm")


def nw_t(x, lags=5):
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 30 or x.std() == 0:
        return 0.0
    d = x - x.mean()
    var = d @ d / n
    for l in range(1, lags + 1):
        var += 2 * (1 - l / (lags + 1)) * (d[l:] @ d[:-l]) / n
    return float(x.mean() / np.sqrt(max(var, 1e-18) / n))


def evaluate(net, mkt, period):
    n, m = net.loc[period[0]:period[1]].fillna(0), mkt.loc[period[0]:period[1]].fillna(0)
    X = np.column_stack([np.ones(len(m)), m.to_numpy()])
    b = np.linalg.lstsq(X, n.to_numpy(), rcond=None)[0]
    a = pd.Series(n.to_numpy() - b[1] * m.to_numpy(), index=n.index)
    cum = (1 + n).cumprod()
    return dict(alpha=a.mean() * 252, t=nw_t(a.to_numpy()), beta=float(b[1]), sharpe=float(n.mean() / n.std() * np.sqrt(252)) if n.std() > 0 else 0.0,
                dd=float((cum / cum.cummax() - 1).min()), years=a.groupby(a.index.year).sum(), a=a)


class Engine:
    def __init__(self, frame):
        self.f = frame
        self.F, self.D = frame["fields"], frame.get("daily", {})
        self.ret, self.uni, self.uni_m = frame["ret"].astype("float64"), frame["uni"], frame["uni_m"]
        self.mends, self.idx, self.mkt, self.sectors = frame["mends"], frame["idx"], frame["mkt"], frame["sectors"]

    # ---- shared pieces
    def _within(self, x):
        r = x.T.groupby(self.sectors).rank(pct=True).T
        n = x.notna().T.groupby(self.sectors).transform("sum").T
        return r.where(n >= 5)

    def _helpers(self, U):
        return dict(rank=lambda x: x.where(U).rank(axis=1, pct=True), srank=lambda x: self._within(x.where(U)),
                    z=lambda x: x.where(U).sub(x.where(U).mean(axis=1), axis=0).div(x.where(U).std(axis=1), axis=0).clip(-3, 3),
                    neg=lambda x: -x, abs=lambda x: x.abs(), log=lambda x: np.log(x.where(x > 0)), pos=lambda x: x.where(x > 0),
                    where=lambda c, x: x.where(c), top=lambda x, share=0.5: x.where(U).rank(axis=1, pct=True) >= 1 - share, np=np)

    def signal(self, expr):
        ns = {k: v.astype("float64") for k, v in self.F.items()}
        ns.update(self._helpers(self.uni_m))
        out = eval(expr, {"__builtins__": {}}, ns)
        if not isinstance(out, pd.DataFrame):
            raise SystemExit("The formula must produce a table of company values (see `fields`).")
        return out.replace([np.inf, -np.inf], np.nan).where(self.uni_m)

    def _daily(self, w_m):
        return w_m.reindex(self.idx, method="ffill", limit=25).fillna(0.0).shift(2).fillna(0.0)

    def _switch(self, when):
        k = pd.Series(1.0, index=self.idx)
        for name in when or []:
            if name not in self.f["switches"]:
                raise SystemExit(f"Unknown condition '{name}'. Choose from: {', '.join(self.f['switches'].columns)}")
            k = k * self.f["switches"][name].shift(2).fillna(0)
        return k

    # ---- kinds
    def cross_section(self, spec):
        expr = f"srank({spec['signal']})" if spec.get("neutral") else spec["signal"]
        q, cost = spec.get("q", 0.2), spec.get("cost_bps", 10) / 1e4
        sig = self.signal(expr)
        r = sig.rank(axis=1, pct=True)
        L, S = (r >= 1 - q).astype(float), (r <= q).astype(float)
        ok = (L.sum(axis=1) >= 10) & (S.sum(axis=1) >= 10)
        wl = L.div(L.sum(axis=1), axis=0).where(ok, 0.0).fillna(0.0)
        if spec.get("long_only"):
            base = self.uni_m.astype(float)
            ws = base.div(base.sum(axis=1), axis=0).where(ok, 0.0).fillna(0.0)
        else:
            ws = S.div(S.sum(axis=1), axis=0).where(ok, 0.0).fillna(0.0)
        hl, hs = self._daily(wl), self._daily(ws)
        R = self.ret.fillna(0.0)
        k = self._switch(spec.get("when"))
        gl, gs = (hl * R).sum(axis=1) * k, (hs * R).sum(axis=1) * k
        h = hl - hs
        turn = (h - h.shift(1)).abs().sum(axis=1) * k
        gross = gl - gs
        net = gross - turn * cost - (0 if spec.get("long_only") else hs.sum(axis=1) * 0.005 / 252 * k)
        return dict(gross=gross, net=net, turnover=turn, long=gl, short=gs, holdings=h, ranks=r, signal=sig, active=k, expr=expr)

    def event(self, spec):
        """spec: flag (formula over daily tables), hold (days), side (+1 buy / -1 sell), cost_bps."""
        U = self.uni
        ns = {k: v.astype("float64") for k, v in self.D.items()}
        ns.update(self._helpers(U))
        ns["monthly"] = lambda name: self.F[name].astype("float64").reindex(self.idx, method="ffill", limit=25)
        ns["avg"] = lambda x, n: x.rolling(int(n), min_periods=max(2, int(n) // 2)).mean()
        ns["lagged"] = lambda x, n=1: x.shift(int(n))
        flag = eval(spec["flag"], {"__builtins__": {}}, ns)
        flag = (flag.fillna(False).astype(bool) & U)
        hold, side, cost = int(spec.get("hold", 5)), float(spec.get("side", 1)), spec.get("cost_bps", 10) / 1e4
        act = (flag.astype(float).rolling(hold).max() > 0) & U
        n = act.sum(axis=1)
        base = U.astype(float)
        w = (act.astype(float).div(n.clip(lower=1), axis=0) - base.div(base.sum(axis=1).clip(lower=1), axis=0)).where(n >= spec.get("min_names", 3), 0.0)
        h = (side * w).shift(2).fillna(0.0)
        k = self._switch(spec.get("when"))
        R = self.ret.fillna(0.0)
        legs = act.astype(float).div(n.clip(lower=1), axis=0).where(n >= spec.get("min_names", 3), 0.0).shift(2).fillna(0.0)
        turn = (legs - legs.shift(1)).abs().sum(axis=1) * k            # the hedge is an index trade and is not charged per stock
        gross = (h * R).sum(axis=1) * k
        net = gross - turn * cost - (legs.sum(axis=1) * 0.005 / 252 * k if side < 0 else 0)
        return dict(gross=gross, net=net, turnover=turn, holdings=h, active=k, events=int(flag.sum().sum()), names=n, flag=flag)

    def calendar(self, spec):
        """spec: event (calendar event type), before / after (trading days around it), side, cost_bps."""
        cal = self.f["calendar"]
        if spec["event"] not in cal:
            raise SystemExit(f"Unknown calendar event '{spec['event']}'. Choose from: {', '.join(cal.columns)}")
        ev = cal[spec["event"]].astype(float)
        win = pd.Series(0.0, index=self.idx)
        for kk in range(-int(spec.get("before", 0)), int(spec.get("after", 0)) + 1):
            win = np.maximum(win, ev.shift(kk).fillna(0))                # dates are known in advance, so no lag is needed
        pos = win * float(spec.get("side", 1)) * self._switch(spec.get("when"))
        turn = (pos - pos.shift(1)).abs().fillna(0)
        gross = self.mkt.fillna(0) * pos
        return dict(gross=gross, net=gross - turn * spec.get("cost_bps", 1) / 1e4, turnover=turn, window=win, active=pos.abs())


KINDS = {"cross_section": "cross_section", "event": "event", "calendar": "calendar"}


def run(frame, kind, spec):
    return getattr(Engine(frame), KINDS[kind])(spec)
