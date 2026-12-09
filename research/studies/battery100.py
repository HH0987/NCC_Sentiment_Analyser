"""100 strategies. Rules: research/prereg/PREREG04.md.
    python research/studies/battery100.py <cache_dir>          (screen 1, 2005-2010, local)
"""
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
sys.path.insert(0, CODE)
from battery import Data, report, C_STOCK, C_INDEX, BORROW  # noqa: E402

PERIODS = {"screen1": ("2005-01-01", "2010-12-31"), "screen2": ("2018-01-01", "2022-12-31"),
           "confirm": ("2023-01-01", "2026-12-31")}
MINY = {"screen1": 0, "screen2": 0, "confirm": 3}


def build(d, H, L):
    C, O, V, ret, uni, mkt = d.C, d.O, d.V, d.ret, d.uni, d.mkt
    H, L = H.reindex_like(C), L.reindex_like(C)
    idx = C.index
    S = {}
    unif = uni.astype(float)

    # ---------- helpers
    def M(sig, q=0.2):
        return d.run_w(d.ls(d.monthly(sig), q))

    def Dy(sig, hold=1, q=0.2):
        w = d.ls(sig.where(uni), q)
        return d.run_w(w.rolling(hold).mean() if hold > 1 else w)

    def hedge(act):
        act = act.astype(float)
        n = act.sum(axis=1)
        w = act.div(n, axis=0).sub(unif.div(unif.sum(axis=1), axis=0), fill_value=0)
        return w.where(n >= 5, 0.0).fillna(0.0)

    def LO(sig):
        s = d.monthly(sig)
        act = s.rank(axis=1, pct=True) >= 0.8
        n = act.sum(axis=1)
        base = s.notna().astype(float)
        w = act.astype(float).div(n, axis=0) - base.div(base.sum(axis=1), axis=0)
        return d.run_w(w.where(n >= 5, 0.0).fillna(0.0))

    def EV(flag, hold, sign=1):
        act = (flag.astype(float).rolling(hold).max() > 0) & uni
        return d.run_w(sign * hedge(act))

    def MT(pos):                       # signal at close t, traded at close t+1
        p = pos.astype(float).shift(2).fillna(0)
        t = (p - p.shift(1)).abs().fillna(0)
        return mkt * p, mkt * p - t * C_INDEX, t

    def CAL(pos):                      # calendar known in advance: no lag
        p = pos.astype(float)
        t = (p - p.shift(1)).abs().fillna(0)
        return mkt * p, mkt * p - t * C_INDEX, t

    def OX(w, leg):                    # open-execution day trades; w has gross 2
        g = (w * leg.fillna(0.0)).sum(axis=1)
        t = w.abs().sum(axis=1) * 2
        return g, g - t * C_STOCK, t

    def rk(x):
        return x.where(uni).rank(axis=1, pct=True)

    # ---------- building blocks
    on = (O / C.shift(1) - 1).mask(lambda x: x.abs() > 0.5)
    intr = (C / O - 1).mask(lambda x: x.abs() > 0.5)
    adj = ret.sub(mkt, axis=0)
    mvar252 = mkt.rolling(252, min_periods=120).var()
    beta = ret.rolling(252, min_periods=120).cov(mkt).div(mvar252, axis=0)
    resid = ret - beta.shift(1).mul(mkt, axis=0)
    vol252 = ret.rolling(252, min_periods=120).std()
    vol60 = ret.rolling(60, min_periods=40).std()
    vol21 = ret.rolling(21, min_periods=15).std()
    usual = adj.rolling(60, min_periods=40).std().shift(1)
    z = adj / usual
    dv = C * V
    v50 = V.rolling(50, min_periods=30).mean().shift(1)
    ma200 = C.rolling(200, min_periods=150).mean()
    ma50 = C.rolling(50, min_periods=40).mean()
    mom121 = C.shift(21) / C.shift(252) - 1
    r5 = C / C.shift(5) - 1
    r21 = C / C.shift(21) - 1
    level = (1 + mkt.fillna(0)).cumprod()

    # ---------- A momentum and trend
    S["A01 momentum 12-1"] = M(mom121)
    S["A02 momentum 12-7"] = M(C.shift(126) / C.shift(252) - 1)
    S["A03 momentum 6-1"] = M(C.shift(21) / C.shift(126) - 1)
    S["A04 momentum 3-1"] = M(C.shift(21) / C.shift(63) - 1)
    S["A05 momentum 9-1"] = M(C.shift(21) / C.shift(189) - 1)
    g, n, t = S["A01 momentum 12-1"]
    sc = (0.12 / (g.rolling(126, min_periods=60).std() * np.sqrt(252))).shift(2).clip(upper=3)
    S["A06 momentum, constant risk"] = (g * sc, n * sc, t * sc)
    rmom = resid.shift(21).rolling(231, min_periods=150).sum()
    S["A07 residual momentum"] = M(rmom / (resid.shift(21).rolling(231, min_periods=150).std()))
    up = (ret > 0).astype(float).where(ret.notna()).shift(21).rolling(231, min_periods=150).mean()
    dn = (ret < 0).astype(float).where(ret.notna()).shift(21).rolling(231, min_periods=150).mean()
    S["A08 smooth momentum (frog in pan)"] = M(np.sign(mom121) * (up - dn))
    S["A09 near 52-week high"] = M(C / C.rolling(252, min_periods=120).max())
    S["A10 momentum acceleration"] = M((C.shift(21) / C.shift(126) - 1) - (C.shift(126) / C.shift(252) - 1))
    tsw = (np.sign(mom121).where(uni)).fillna(0.0)
    tsw = d.monthly(tsw.where(uni))
    pos_, neg_ = (tsw > 0).astype(float), (tsw < 0).astype(float)
    S["A11 each stock's own trend"] = d.run_w((pos_.div(pos_.sum(axis=1).clip(lower=1), axis=0)
                                              - neg_.div(neg_.sum(axis=1).clip(lower=1), axis=0)).fillna(0.0))
    S["A12 momentum among calm stocks"] = M(mom121.where(rk(vol252) <= 0.5))
    S["A13 distance above 200-day average"] = M(C / ma200 - 1)
    S["A14 50-day over 200-day average"] = M(ma50 / ma200 - 1)
    S["A15 momentum per unit of risk"] = M(mom121 / vol252)

    # ---------- B reversal
    S["B01 reversal 1 month"] = M(-r21)
    S["B02 reversal 1 week"] = Dy(-r5, hold=5)
    S["B03 reversal 1 week, market-adjusted"] = Dy(-adj.rolling(5).sum(), hold=5)
    w = d.ls((-ret).where(uni), 0.1)
    S["B04 reversal 1 day, in at next open"] = OX(w.shift(1).fillna(0.0), intr)
    S["B05 reversal 2 years (24-13 months)"] = M(-(C.shift(252) / C.shift(504) - 1))
    volr = (V.rolling(5).mean() / v50)
    S["B06 reversal 1 week on heavy volume"] = Dy((-r5).where(volr > 1.5), hold=5)
    S["B07 reversal 1 week on light volume"] = Dy((-r5).where(volr < 0.8), hold=5)
    S["B08 short high overnight-return stocks"] = M(-on.rolling(21, min_periods=15).sum())
    S["B09 long high intraday-return stocks"] = M(intr.rolling(21, min_periods=15).sum())
    S["B10 reversal 1 month among volatile"] = M((-r21).where(rk(vol252) >= 0.5))
    S["B11 reversal 3 days"] = Dy(-(C / C.shift(3) - 1), hold=3)
    delta = C.diff()
    rsi = 100 - 100 / (1 + delta.clip(lower=0).ewm(alpha=1 / 14, min_periods=14).mean()
                       / (-delta.clip(upper=0)).ewm(alpha=1 / 14, min_periods=14).mean())
    S["B12 buy low RSI, short high RSI"] = Dy(-rsi, hold=5)
    S["B13 reversal of 1-month residual"] = M(-resid.rolling(21, min_periods=15).sum())

    # ---------- C low risk
    S["C01 low volatility 1 year"] = M(-vol252)
    S["C02 low volatility 3 months"] = M(-vol60)
    bm = d.monthly(beta)
    r_ = bm.rank(axis=1, pct=True)
    Lo, Hi = (r_ <= 0.2), (r_ >= 0.8)
    bl = bm.where(Lo).mean(axis=1).clip(lower=0.3)
    bh = bm.where(Hi).mean(axis=1).clip(lower=0.3)
    wb = (Lo.astype(float).div(Lo.sum(axis=1), axis=0).div(bl, axis=0)
          - Hi.astype(float).div(Hi.sum(axis=1), axis=0).div(bh, axis=0)).fillna(0.0)
    S["C03 betting against beta"] = d.run_w(wb)
    S["C04 low beta, dollar neutral"] = M(-beta)
    S["C05 low specific volatility 1 month"] = M(-resid.rolling(21, min_periods=15).std())
    S["C06 low specific volatility 1 year"] = M(-resid.rolling(252, min_periods=120).std())
    S["C07 avoid lottery stocks (MAX)"] = M(-ret.rolling(21, min_periods=15).max())
    S["C08 avoid high skew"] = M(-ret.rolling(252, min_periods=120).skew())
    down = mkt < 0
    dbeta = ret.where(down, axis=0).rolling(252, min_periods=40).cov(mkt.where(down)).div(
        mkt.where(down).rolling(252, min_periods=40).var(), axis=0)
    S["C09 high downside beta"] = M(dbeta)
    mdm = mkt - mkt.rolling(252, min_periods=120).mean()
    cosk = resid.mul(mdm ** 2, axis=0).rolling(252, min_periods=120).mean() / vol252.mul(mvar252, axis=0)
    S["C10 low co-skewness"] = M(-cosk)
    S["C11 low volatility of volatility"] = M(-(vol21.rolling(252, min_periods=120).std() / vol21.rolling(252, min_periods=120).mean()))
    park = np.sqrt((np.log(H / L) ** 2).rolling(60, min_periods=40).mean() / (4 * np.log(2)))
    S["C12 low high-low range"] = M(-park)
    S["C13 low risk, long only vs market"] = LO(-vol252)
    g, n, t = S["C03 betting against beta"]
    sc = (0.10 / (g.rolling(126, min_periods=60).std() * np.sqrt(252))).shift(2).clip(upper=3)
    S["C14 betting against beta, constant risk"] = (g * sc, n * sc, t * sc)

    # ---------- D liquidity and volume
    S["D01 illiquid over liquid (Amihud)"] = M((ret.abs() / dv).rolling(252, min_periods=120).mean())
    S["D02 low dollar volume"] = M(-dv.rolling(60, min_periods=40).median())
    q9 = V.rolling(50, min_periods=30).quantile(0.9).shift(1)
    q1 = V.rolling(50, min_periods=30).quantile(0.1).shift(1)
    score = ((V > q9).astype(float) - (V < q1).astype(float)).rolling(20).sum()
    S["D03 high-volume premium"] = Dy(score + ret.rank(axis=1, pct=True) * 1e-6)
    abv = V.rolling(21, min_periods=15).mean() / V.rolling(252, min_periods=120).mean()
    S["D04 rising volume"] = M(abv)
    S["D05 falling volume"] = M(-abv)
    S["D06 steady trading volume"] = M(-(dv.rolling(126, min_periods=80).std() / dv.rolling(126, min_periods=80).mean()))
    obv = (np.sign(ret) * V).rolling(60, min_periods=40).sum() / V.rolling(60, min_periods=40).sum()
    S["D07 buying pressure (on-balance volume)"] = M(obv)
    pvc = ret.rolling(60, min_periods=40).corr(V / v50)
    S["D08 price rises on volume"] = M(pvc)
    S["D09 low price"] = M(-C)
    S["D10 momentum on rising volume"] = M(mom121.where(rk(abv) >= 0.5))
    S["D11 momentum on falling volume"] = M(mom121.where(rk(abv) < 0.5))
    S["D12 wide daily range vs volatility"] = M(((H - L) / C).rolling(21, min_periods=15).mean() / vol21)

    # ---------- E events (each hedged with the market)
    news = (z.abs() >= 3) & (V >= 3 * v50) & uni
    quiet = (z.abs() >= 3) & (V < 1.5 * v50) & uni
    S["E01 follow big moves on heavy volume"] = d.run_w(hedge((np.sign(adj).where(news, 0).rolling(20).sum() > 0) & uni)
                                                        - hedge((np.sign(adj).where(news, 0).rolling(20).sum() < 0) & uni))
    S["E02 fade big moves on normal volume"] = d.run_w(hedge((np.sign(adj).where(quiet, 0).rolling(5).sum() < 0) & uni)
                                                       - hedge((np.sign(adj).where(quiet, 0).rolling(5).sum() > 0) & uni))
    gz = on / usual
    S["E03 follow opening gaps for a week"] = d.run_w(hedge(((gz >= 2) & uni).astype(float).rolling(5).max() > 0)
                                                      - hedge(((gz <= -2) & uni).astype(float).rolling(5).max() > 0))
    Lg, Sg = ((gz <= -2) & uni).astype(float), ((gz >= 2) & uni).astype(float)
    okg = (Lg.sum(axis=1) >= 5) & (Sg.sum(axis=1) >= 5)
    S["E04 fade opening gap same day (optimistic)"] = OX((Lg.div(Lg.sum(axis=1), axis=0) - Sg.div(Sg.sum(axis=1), axis=0)).where(okg, 0.0).fillna(0.0), intr)
    newhi = (C >= C.rolling(252, min_periods=200).max()) & uni
    newlo = (C <= C.rolling(252, min_periods=200).min()) & uni
    S["E05 buy new 52-week highs"] = EV(newhi, 20)
    S["E06 short new 52-week lows"] = EV(newlo, 20, -1)
    S["E07 buy new 52-week lows (rebound)"] = EV(newlo, 5)
    S["E08 volume spike without a price move"] = EV((V >= 3 * v50) & (z.abs() < 1) & uni, 20)
    S["E09 buy after 5 down days"] = EV(((ret < 0).astype(float).rolling(5).sum() == 5) & uni, 5)
    S["E10 short after 5 up days"] = EV(((ret > 0).astype(float).rolling(5).sum() == 5) & uni, 5, -1)
    S["E11 buy after a 10% one-day fall"] = EV((ret <= -0.10) & uni, 5)
    S["E12 short after a 10% one-day rise"] = EV((ret >= 0.10) & uni, 5, -1)
    clv = ((2 * C - H - L) / (H - L)).where(H > L)
    w = d.ls((-clv).where(uni), 0.1)
    S["E13 close near the low, buy next open"] = OX(w.shift(1).fillna(0.0), intr)
    w = d.ls(on.rolling(21, min_periods=15).mean().where(uni), 0.1)
    S["E14 overnight winners held overnight (optimistic)"] = OX(w, on.shift(-1))
    S["E15 cross above 200-day average"] = EV((C > ma200) & (C.shift(1) <= ma200.shift(1)) & uni, 20)
    S["E16 buy sharp pullback in an uptrend"] = Dy((-r5).where(C > ma200), hold=5)
    S["E17 short sharp bounce in a downtrend"] = d.run_w((-hedge((rk(r5.where(C < ma200)) >= 0.8))).rolling(5).mean())

    # ---------- F seasonality
    me = d.month_end
    mc = C[me]
    mret = mc.pct_change()
    seas = pd.concat([mret.shift(11 + 12 * k) for k in range(5)]).groupby(level=0).mean()
    S["F01 same calendar month last years"] = d.run_w(d.ls(seas.reindex(idx, method="ffill", limit=25).where(d.monthly(C).notna())))
    wd = pd.concat([ret.shift(5 * k - 2) for k in range(1, 21)]).groupby(level=0).mean()
    S["F02 same weekday in past weeks"] = Dy(wd)
    m = pd.Series(idx.month, index=idx)
    qn = pd.Series(idx.quarter, index=idx)
    tom = (m != m.shift(-1)) | (m != m.shift(1)) | (m != m.shift(2)) | (m != m.shift(3))
    S["F03 market: turn of the month"] = CAL(tom)
    S["F04 market: skip Mondays"] = CAL(pd.Series(idx.dayofweek != 0, index=idx))
    S["F05 market: November to April only"] = CAL(pd.Series(np.isin(idx.month, [11, 12, 1, 2, 3, 4]), index=idx))
    gapn = pd.Series(idx, index=idx).shift(-1) - pd.Series(idx, index=idx)
    days = gapn.dt.days
    preh = ((days == 2) | (days >= 4)) | ((days == 3) & (idx.dayofweek != 4))
    S["F06 market: day before a holiday"] = CAL(preh.fillna(False))
    S["F07 market: turn of the quarter"] = CAL((qn != qn.shift(-1)) | (qn != qn.shift(1)) | (qn != qn.shift(2)) | (qn != qn.shift(3)))
    fri = (idx + pd.to_timedelta(4 - idx.dayofweek, unit="D")).day
    S["F08 market: options-expiry week"] = CAL(pd.Series((fri >= 15) & (fri <= 21), index=idx))
    S["F09 market: first day of the month"] = CAL(m != m.shift(1))
    mon = on.where(uni).mean(axis=1)
    S["F10 market: overnight only"] = (mon, mon - 2 * C_INDEX, pd.Series(2.0, index=idx))
    mid = intr.where(uni).mean(axis=1)
    S["F11 market: daytime only"] = (mid, mid - 2 * C_INDEX, pd.Series(2.0, index=idx))
    S["F12 market: second half of the month"] = CAL(pd.Series(idx.day >= 16, index=idx))
    S["F13 January winners: last year's losers in January"] = d.run_w(d.ls(d.monthly(-mom121)).mul(pd.Series((idx.month == 1).astype(float), index=idx).shift(-2).fillna(0), axis=0))

    # ---------- G market timing
    S["G01 market: above 200-day average"] = MT(level > level.rolling(200).mean())
    S["G02 market: 50-day above 200-day"] = MT(level.rolling(50).mean() > level.rolling(200).mean())
    S["G03 market: up over 12 months"] = MT(level > level.shift(252))
    iv = 1 / mkt.rolling(21).var()
    pos = (iv / iv.expanding(250).mean()).clip(upper=3)
    S["G04 market: scale by calm (volatility-managed)"] = MT(pos)
    S["G05 market: buy after 3 down days"] = MT((mkt < 0).astype(float).rolling(3).sum() == 3)
    dm = level.diff()
    rsi2 = 100 - 100 / (1 + dm.clip(lower=0).ewm(alpha=0.5, min_periods=2).mean() / (-dm.clip(upper=0)).ewm(alpha=0.5, min_periods=2).mean())
    S["G06 market: buy when 2-day RSI under 10"] = MT((rsi2 < 10).astype(float).rolling(5).max() > 0)
    S["G07 market: week after a 2% fall"] = MT((mkt <= -0.02).astype(float).rolling(5).max() > 0)
    breadth = (C > ma200).where(uni).mean(axis=1)
    S["G08 market: most stocks above 200-day"] = MT(breadth > 0.5)
    S["G09 market: breadth improving"] = MT(breadth > breadth.shift(21))
    nhnl = (newhi.sum(axis=1) - newlo.sum(axis=1)).rolling(10).mean()
    S["G10 market: more new highs than lows"] = MT(nhnl > 0)
    avgcorr = mkt.rolling(60).var() / (ret.where(uni) ** 2).rolling(60, min_periods=40).mean().mean(axis=1)
    S["G11 market: stocks moving together"] = MT(avgcorr > avgcorr.rolling(252).median())
    v5, v60m = mkt.rolling(5).std(), mkt.rolling(60).std()
    S["G12 market: step aside on volatility spike"] = MT(v5 < 1.5 * v60m)
    S["G13 market: step aside in 10% drawdown"] = MT(level / level.rolling(252, min_periods=60).max() > 0.9)
    S["G14 market: up over 1 month"] = MT(level > level.shift(21))
    S["G15 market: down over 1 week (dip buying)"] = MT(level < level.shift(5))
    disp = ret.where(uni).std(axis=1).rolling(21).mean()
    S["G16 market: low stock dispersion"] = MT(disp < disp.rolling(252).median())

    # ---------- H combinations
    S["H01 momentum + low volatility"] = M(rk(mom121) + rk(-vol252))
    S["H02 winners that dipped last month"] = M(rk(C.shift(21) / C.shift(252) - 1) + rk(-r21))
    S["H03 low risk composite"] = M(rk(-vol252) + rk(-ret.rolling(21, min_periods=15).max()) + rk(-resid.rolling(21, min_periods=15).std()))
    g, n, t = S["A01 momentum 12-1"]
    bear = (level < level.shift(252)).astype(float).shift(2).fillna(0)
    S["H04 momentum, off in bear markets"] = (g * (1 - bear), n * (1 - bear), t * (1 - bear))
    S["H05 momentum, long only vs market"] = LO(mom121)
    S["H06 52-week high, long only vs market"] = LO(C / C.rolling(252, min_periods=120).max())
    S["H07 week losers, long only vs market"] = d.run_w(hedge(rk(-r5) >= 0.8).rolling(5).mean())
    S["H08 trend composite"] = M(rk(mom121) + rk(C / ma200) + rk(C / C.rolling(252, min_periods=120).max()))
    S["H09 momentum + buying pressure"] = M(rk(mom121) + rk(obv))
    S["H10 low risk + momentum + steady volume"] = M(rk(-vol252) + rk(mom121) + rk(-(dv.rolling(126, min_periods=80).std() / dv.rolling(126, min_periods=80).mean())))
    S["H11 momentum without lottery stocks"] = M(mom121.where(rk(ret.rolling(21, min_periods=15).max()) <= 0.8))
    S["H12 reversal 1 week, calm stocks only"] = Dy((-r5).where(rk(vol252) <= 0.5), hold=5)
    S["H13 momentum 6-1 + reversal 1 week"] = Dy(rk(C.shift(21) / C.shift(126) - 1) + rk(-r5), hold=5)
    return S


def run(d, H, L, stage, only=None):
    S = build(d, H, L)
    rows = []
    for name, (g, n, t) in S.items():
        if only is not None and name.split()[0] not in only:
            continue
        r = report(name, g, n, t, d.mkt, PERIODS[stage], MINY[stage])
        rows.append(r)
    df = pd.DataFrame(rows).drop(columns=["ok"])
    df.insert(0, "id", df["name"].str.split().str[0])
    return df


def show(df):
    print(f"{'strategy':52s} {'gross':>6s} {'net':>6s} {'alpha':>6s} {'t':>6s} {'beta':>5s} {'yrs+':>5s} {'maxDD':>5s} {'turn':>5s}")
    for r in df.sort_values("t", ascending=False).itertuples():
        print(f"{r.name:52s} {r.gross*100:+6.1f} {r.net*100:+6.1f} {r.alpha*100:+6.1f} {r.t:6.2f} {r.beta:+5.2f} "
              f"{r.pos:>2d}/{r.nyr:<2d} {r.dd*100:5.0f} {r.turn:5.2f}")


if __name__ == "__main__":
    cache = sys.argv[1]
    O, H, L, C, V = (pd.read_pickle(os.path.join(cache, f"{c}.pkl")).astype("float64") for c in ("Open", "High", "Low", "Close", "Volume"))
    d = Data(O, C, V)
    df = run(d, H, L, "screen1")
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    df.round(5).to_csv(os.path.join(HERE, "out", "b100_screen1.csv"), index=False)
    print(f"SCREEN 1  2005-2010  strategies {len(df)}  universe {int(d.uni.loc['2005':'2010'].sum(axis=1).median())}/day\n")
    show(df)
    print(f"\nnet alpha t >= 1.5: {int((df.t >= 1.5).sum())} of {len(df)} (about {0.067*len(df):.0f} expected by luck)")
