"""Size of Newey-West t-statistics under no edge: short windows, overlapping holds, persistent positions, factor premia.
Results in research/reports/DECISIONS.md, amendment of 30 Dec 2026."""
import numpy as np, math
rng=np.random.default_rng(3)
def nwt(net,F,lags):
    X=np.c_[np.ones(len(net)),F] if F is not None else np.ones((len(net),1))
    XtXi=np.linalg.pinv(X.T@X); b=XtXi@X.T@net; u=net-X@b; Xu=X*u[:,None]; S=Xu.T@Xu
    for l in range(1,lags+1):
        G=Xu[l:].T@Xu[:-l]; S+=(1-l/(lags+1))*(G+G.T)
    V=XtXi@S@XtXi*len(net)/max(len(net)-X.shape[1],1); return b[0]/math.sqrt(V[0,0])
def sim(n,h,rho,premium,factors,reps=3000):
    ts=[]
    for _ in range(reps):
        T=n+h+200
        e=rng.normal(0,1,T); w=np.zeros(T)
        for t in range(1,T): w[t]=rho*w[t-1]+math.sqrt(1-rho**2)*e[t]
        w=np.convolve(w,np.ones(h)/h,'full')[:T]
        f=rng.normal(premium,0.045,T)   # the traded factor, monthly sd 4.5%
        pnl=w[:-1]*f[1:]; F=f[1:,None] if factors else None
        pnl,F=pnl[-n:],(F[-n:] if F is not None else None)
        ts.append(nwt(pnl,F,3+h))
    ts=np.array(ts); return ts.std(), (ts>=2).mean()
print("n  h  rho  premium(SR/yr) factor-adj | sd(t)  P(t>=2) [nominal 0.023]")
for n in [60,180]:
  for h in [1,12]:
    for rho in [0.0,0.9,0.98]:
      for sr in [0.0,0.5]:
        for fa in [False,True]:
          sd,p=sim(n,h,rho,sr*0.045/math.sqrt(12),fa,1500)
          print(f"{n:3d} {h:2d} {rho:.2f} {sr:.1f} {str(fa):5s} | {sd:.2f}  {p:.3f}")
