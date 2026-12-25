"""Bulunan günlük profil kazandırıyor mu? Kural Nisan 2026 listesinden çıktı; test yılları ayrı."""
import sys,contextlib,io,os; h=os.getcwd(); os.chdir('../bist-alsat'); sys.path.insert(0,'.')
with contextlib.redirect_stdout(io.StringIO()): exec(open('oz.py').read()); from topla import ev2,fresh
os.chdir(h); n=pd.read_csv('nisan_k.csv',parse_dates=['gun']); L3=lq.rank(axis=1,ascending=False)<=300; R14=rsi(14); vr=vol.rank(axis=1,pct=True); tv=(r>.09)
P={'A profil: likit300, EMA20&50 üstü, RSI>50, oynak':L3&(C>E20)&(C>E50)&(R14>50)&(vr>.6),'B = A + son 10 günde tavan':0,'C = B + dün tavan değil, sakin (gün% -3..5)':0,'D yüksek risk: dün tavan (likit300, EMA50 üstü)':L3&tv&(C>E50)}
A_=P[list(P)[0]]; B_=A_&(tv.rolling(10).max()>0); K=list(P); P[K[1]]=B_; P[K[2]]=B_&(r.abs()<.05)&~tv
per=[('18-22',TR),('23-25',slice('2023-01-01','2025-12-31')),('2026',slice('2026-01-01','2026-11-30'))]; nis=C.loc['2026-03-31':'2026-04-20'].index
for k,S in P.items():
    S=S.fillna(False).astype(bool); sh=S.shift().fillna(False).astype(bool); hit=np.mean([sh[x+'.IS'][g] for g,x in zip(n.gun,n.hisse)]); print(f"{k:50s} listeyi yakalama %{100*hit:.0f}, günde {S.loc[nis].sum(axis=1).mean():.0f} hisse")
    F=fresh(S,5); print('     net getiri (piyasa üstü): '+' | '.join(nm+' '+' '.join('%dg %+.1f (%+.1f)'%(m,ev2(F,p,m)[1],ev2(F,p,m)[2]) for m in(5,20)) for nm,p in per))
