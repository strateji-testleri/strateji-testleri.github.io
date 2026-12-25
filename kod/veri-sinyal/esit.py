"""Listeyi aynı gün, benzer oynaklık + likidite + EMA50 üstü hisselerle karşılaştır (sinyal günü kapanışından)."""
import sys,contextlib,io,os; h=os.getcwd(); os.chdir('../bist-alsat'); sys.path.insert(0,'.')
with contextlib.redirect_stdout(io.StringIO()): exec(open('oz.py').read())
os.chdir(h); n=pd.read_csv('nisan_k.csv',parse_dates=['gun'])[['gun','hisse']]; k=pd.read_csv('kesin_tarihli.csv'); k=k[~k.tarih.str.contains(r'\?')]; k['gun']=pd.to_datetime(k.tarih); a=pd.concat([n.assign(l='nisan tablosu'),k[~((k.gun>='2026-04-01')&(k.gun<='2026-04-21'))][['gun','hisse']].assign(l='tek tek yazılanlar')])
vr=vol.rank(axis=1,pct=True).shift(); lr=lq.rank(axis=1,pct=True).shift(); tr_=(C>E50).shift(); rng=np.random.default_rng(1)
for l,z in a.groupby('l'):
    S=[];P=[]
    for g,x in zip(z.gun,z.hisse):
        i=C.index.get_loc(g); x+='.IS'; m=(abs(vr.iloc[i]-vr[x].iloc[i])<.12)&(abs(lr.iloc[i]-lr[x].iloc[i])<.15)&(tr_.iloc[i]==tr_[x].iloc[i]); m[x]=False
        f=pd.DataFrame({'5g':C.iloc[i+5]/C.iloc[i]-1,'20g':C.iloc[i+20]/C.iloc[i]-1,'40g':C.iloc[i+40]/C.iloc[i]-1,'25g zirve':H.iloc[i+1:i+26].max()/C.iloc[i]-1})*100
        if m.sum()<5: continue
        S.append(f.loc[x].values); P.append(f[m].dropna().values)
    S=np.array(S); sm=np.array([[p[rng.integers(len(p))] for p in P] for _ in range(3000)]); print(l,len(S))
    for j,c in enumerate(f.columns): print(f'   {c:10s} liste ort {S[:,j].mean():+.1f} medyan {np.median(S[:,j]):+.1f} | benzer hisse ort {sm[:,:,j].mean():+.1f} medyan {np.median(sm[:,:,j]):+.1f} | rastgele listelerin %{100*(np.median(sm[:,:,j],axis=1)>=np.median(S[:,j])).mean():.0f} medyanda, %{100*(sm[:,:,j].mean(axis=1)>=S[:,j].mean()).mean():.0f} ortalamada daha iyi')
