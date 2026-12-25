import pandas as pd, numpy as np
t=pd.read_csv('liste.csv'); d=pd.read_pickle('../bist-alsat/g.pkl'); D=[x for x in d.index if pd.Timestamp('2026-01-01')<=x<=pd.Timestamp('2026-06-03')]; F=[];cost=[]
for r in t.itertuples():
    x=pd.DataFrame({k:d[k][r.hisse+'.IS'] for k in ('Open','High','Low','Close')}); m0=pd.Timestamp(2026,r.ay,1); m1=m0+pd.offsets.MonthEnd(1); a=x.loc[m0:m1]; f=1.
    if not ((a.Low<=r.giris*1.002)&(a.High>=r.giris*.998)).any():           # Yahoo bölünmeyi geriye düzeltmiş: katsayıyı zirveden bul
        best=[]
        for w in (30,60,90,120,170):
            pk=x.High.loc[m0:].iloc[:w].max(); g=r.cikis/pk if r.yuzde>0 else np.nan
            if g==g: n=((a.Low*g<=r.giris*1.01)&(a.High*g>=r.giris*.99)).sum(); best.append((n>0,-w,g))
        ok=[b for b in best if b[0]]; f=ok[0][2] if ok else np.nan
    F.append(f); c=[]
    for q in D:
        if q.month!=r.ay or f!=f: c.append(50. if f!=f and q.month==r.ay else 1e4); continue
        y=x.loc[q]*f; tol=.0012 if f==1 else .015
        if not y.Close>0: c.append(1e4); continue
        c.append(0. if abs(y.Close/r.giris-1)<tol else .2 if abs(y.Open/r.giris-1)<tol else 1. if y.Low*(1-tol)<=r.giris<=y.High*(1+tol) else 30+100*min(abs(y.Close/r.giris-1),2))
    cost.append(c)
A=np.array(cost); n,m=A.shape; S=np.full((n,m),1e9); B=np.zeros((n,m),int); S[0]=A[0]
for i in range(1,n):
    b=np.minimum.accumulate(S[i-1]); arg=[int(np.argmin(S[i-1][:j+1])) for j in range(m)]; S[i]=A[i]+b; B[i]=arg
j=int(np.argmin(S[-1])); P=[j]
for i in range(n-1,0,-1): j=B[i][j]; P.append(j)
P=P[::-1]; t['gun']=[D[j] for j in P]; t['maliyet']=[A[i,j] for i,j in enumerate(P)]; t['kat']=F; t.to_csv('gunlu.csv',index=False)
print(' '.join(f"{r.hisse}:{r.gun:%d.%m}({r.maliyet:.1f}{'' if r.kat==1 else f',x{r.kat:.2f}'})" for r in t.itertuples())); print('kapanış eşleşen',(t.maliyet==0).sum(),'açılış',(t.maliyet==.2).sum(),'gün içi',(t.maliyet==1).sum(),'eşleşmeyen',(t.maliyet>1).sum())
