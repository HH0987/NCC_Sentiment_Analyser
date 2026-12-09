"""Month-end rebalancing flow. Rules: research/prereg/PREREG10.md.
    python research/studies/month_end_flow.py local <etf_dir>        (screen, 2005-2017)
    python research/studies/month_end_flow.py fetch                  (confirm, 2018+, GitHub Actions)
"""
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))            # research/studies
HERE = os.path.dirname(CODE)                                    # research/
OUT = os.path.join(HERE, "out")
FULL = 0.05          # a 5% gap gives a full-size position


def monthly_trades(px, lead="SPY", other="AGG", inst=None, hold=3, cost_bps=8.0, mid_month=False, after=False):
    """One row per month. gap is known at the entry close. inst=None trades lead minus other; inst='X' trades X alone."""
    px = px.dropna(subset=[lead] + ([other] if other else []) + ([inst] if inst else []))
    idx = px.index
    key = idx.to_period("M")
    rows = []
    months = sorted(set(key))
    for i, m in enumerate(months[1:], start=1):
        d = idx[key == m]
        prev_end = idx[key == months[i - 1]][-1]
        if len(d) < 15:
            continue
        if mid_month:
            entry, exit_ = d[7], d[7 + hold]
        elif after:                       # snap-back: gap of month m measured to its end; trade the first days of m+1
            if i + 1 >= len(months):
                continue
            nxt = idx[key == months[i + 1]]
            if len(nxt) <= hold:
                continue
            entry, exit_ = d[-1], nxt[hold - 1]
        else:
            entry, exit_ = d[-1 - hold], d[-1]
        ref = d[-1 - hold] if after else entry
        r_lead = px.at[ref, lead] / px.at[prev_end, lead] - 1
        gap = r_lead - ((px.at[ref, other] / px.at[prev_end, other] - 1) if other else 0.0)
        if inst:
            r = px.at[exit_, inst] / px.at[entry, inst] - 1
        else:
            r = (px.at[exit_, lead] / px.at[entry, lead] - 1) - (px.at[exit_, other] / px.at[entry, other] - 1)
        w = -float(np.clip(gap / FULL, -1, 1)) * (-1 if after else 1)
        rows.append(dict(month=str(m), gap=gap, w=w, raw=r, pnl=w * r - abs(w) * cost_bps / 1e4, directional=-np.sign(gap) * r * (-1 if after else 1)))
    return pd.DataFrame(rows).set_index("month")


def summary(t):
    x = t["pnl"]
    n = len(x)
    tstat = x.mean() / (x.std(ddof=1) / np.sqrt(n)) if n > 5 and x.std() > 0 else 0.0
    yr = x.groupby(x.index.str[:4]).sum()
    return dict(n=n, mean_bps=x.mean() * 1e4, t=tstat, hit=(x[t["w"] != 0] > 0).mean(), ann=x.mean() * 12 * 100,
                yrs_pos=int((yr > 0).sum()), yrs=len(yr), worst=x.min() * 100, avg_size=t["w"].abs().mean(), years=yr)


def line(name, s, verdict=""):
    return (f"| {name} | {s['n']} | {s['mean_bps']:+.1f} | {s['t']:.2f} | {s['hit']*100:.0f}% | {s['ann']:+.2f}% | {s['yrs_pos']}/{s['yrs']} | "
            f"{s['worst']:.1f}% | {verdict} |")


def run(px, label, stage):
    h1 = monthly_trades(px)
    s1, pl = summary(h1), summary(monthly_trades(px, mid_month=True))
    s1b = summary(monthly_trades(px, other=None, inst="SPY", cost_bps=4.0))
    s2 = summary(monthly_trades(px, after=True))
    lines = [f"## {label}: {h1.index[0]} to {h1.index[-1]}", "",
             "Return per month on the capital at risk, after costs. Position size averages "
             f"{s1['avg_size']*100:.0f}% of full.", "",
             "| Test | Months | Mean bps | t | Months won | A year | Years positive | Worst month | Verdict |", "|---|---|---|---|---|---|---|---|---|"]
    if stage == "screen":
        ok1 = bool(s1["mean_bps"] > 0 and s1["t"] >= 2.0 and s1["yrs_pos"] / s1["yrs"] >= 0.6 and pl["t"] < 1.0)
    else:
        ok1 = bool(s1["mean_bps"] > 0 and s1["t"] >= 1.5)
    lines.append(line("H1 stocks minus bonds, last 3 days", s1, "PASS" if ok1 else "FAIL"))
    lines.append(line("Placebo: same rule mid-month", pl, "should be ~0"))
    lines.append(line("H1b stocks only", s1b, "info"))
    lines.append(line("H2 snap-back, first 3 days of next month", s2, "info" if stage == "screen" else ("PASS" if s2["t"] >= 1.5 and s2["mean_bps"] > 0 else "FAIL")))
    ok3 = None
    if "UUP" in px and px["UUP"].notna().sum() > 500:
        h3 = monthly_trades(px, other=None, inst="UUP", cost_bps=4.0)
        s3, p3 = summary(h3), summary(monthly_trades(px, other=None, inst="UUP", cost_bps=4.0, mid_month=True))
        ok3 = bool(s3["mean_bps"] > 0 and s3["t"] >= (2.0 if stage == "screen" else 1.5) and (stage != "screen" or (s3["yrs_pos"] / s3["yrs"] >= 0.6 and p3["t"] < 1.0)))
        lines.append(line("H3 dollar, last 3 days", s3, "PASS" if ok3 else "FAIL"))
        lines.append(line("Placebo: dollar rule mid-month", p3, "should be ~0"))
    g = h1.assign(size=pd.qcut(h1["gap"].abs(), 3, labels=["small gap", "medium gap", "large gap"]))
    sc = g.groupby("size", observed=True)["directional"].agg(["mean", "count", "std"])
    lines += ["", "Scaling check (return in the predicted direction, before costs, bps per month): "
              + "; ".join(f"{k} {r['mean']*1e4:+.1f} (t {r['mean']/(r['std']/np.sqrt(r['count'])):.2f})" for k, r in sc.iterrows()),
              "H1 by year (% of capital): " + "  ".join(f"{y}:{v*100:+.1f}" for y, v in s1["years"].items()), ""]
    return "\n".join(lines), dict(H1=ok1, H3=ok3), h1


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == "local":
        d = sys.argv[2]
        px = pd.DataFrame({t.upper(): pd.read_csv(os.path.join(d, f"{t}.us.txt"), parse_dates=["Date"]).set_index("Date")["Close"] for t in ("spy", "agg", "uup")})
        text, ok, h1 = run(px, "Screen (Kaggle ETFs)", "screen")
        h1.round(6).to_csv(os.path.join(OUT, "month_end_screen.csv"))
        open(os.path.join(OUT, "month_end_screen.md"), "w").write(text + f"\nscreen verdicts: {ok}\n")
        print(text, "\nscreen verdicts:", ok)
    else:
        import yfinance as yf
        open_for = sys.argv[2].split(",") if len(sys.argv) > 2 else ["H1", "H3"]
        raw = yf.download(["SPY", "AGG", "UUP"], start="2017-11-15", auto_adjust=True, progress=False)["Close"]
        raw.index = pd.to_datetime(raw.index).tz_localize(None)
        text, ok, h1 = run(raw, "Confirm (Yahoo, adjusted)", "confirm")
        h1.round(6).to_csv(os.path.join(OUT, "month_end_confirm.csv"))
        text += f"\nconfirm verdicts: {ok}  (opened for: {open_for})\n"
        open(os.path.join(OUT, "month_end_confirm.md"), "w").write(text)
        print(text)
