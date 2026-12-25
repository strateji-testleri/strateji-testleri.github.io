import sys, contextlib, io; sys.path.insert(0,'../bist-alsat')
with contextlib.redirect_stdout(io.StringIO()): exec(open('oz.py').read())
t=pd.read_csv('../veri-sinyal/gunlu.csv',parse_dates=['gun']); t=t[(t.kat==1)&(t.maliyet<=1)].reset_index(drop=True); raw=pd.read_pickle('g.pkl'); print('kullanılabilir',len(t))
cand=[]
for r_ in t.itertuples():
    x=r_.hisse+'.IS'; m0=pd.Timestamp(2026,r_.ay,1); a=raw['Low'][x].loc[m0:m0+pd.offsets.MonthEnd(1)]; b=raw['High'][x].loc[a.index]; cand.append([q for q in a.index[(a<=r_.giris*1.001)&(b>=r_.giris*.999)] if abs((q-r_.gun).days)<=6] or [r_.gun])
# zirve ufku
for e_ in ('2026-06-05','2026-06-12','2026-06-17','2026-06-30','2026-08-31'):
    k=[abs(raw['High'][r_.hisse+'.IS'].loc[r_.gun:e_].max()/r_.cikis-1)<.01 for r_ in t.itertuples() if r_.yuzde>0]; print('ikinci fiyat = zirve,',e_,'tarihine kadar: %',round(100*np.mean(k)))
END=pd.Timestamp('2026-06-17'); T_=C.index; uni=LQ
print('tablo ortalaması %+.0f, kazanan %%%.0f'%(t.yuzde.mean(),100*(t.yuzde>0).mean())); pk=[];rn=[]; rng=np.random.default_rng(0)
for r_ in t.itertuples():
    i=T_.get_loc(r_.gun); mx=H.loc[r_.gun:END].iloc[1:].max()/C.iloc[i]-1; pk.append(mx[r_.hisse+'.IS']); rn.append(mx[C.columns[uni.iloc[i]]].dropna().values)
print('aynı ölçü (17 Hazirana kadar zirve): liste ort %+.0f medyan %+.0f | rastgele likit hisse ort %+.0f medyan %+.0f'%(100*np.nanmean(pk),100*np.nanmedian(pk),100*np.mean([q.mean() for q in rn]),100*np.median([np.median(q) for q in rn]))); sm=[np.mean([rng.choice(q) for q in rn]) for _ in range(4000)]; print('rastgele listelerin %%%.0f kadarı bizim listeyi geçiyor; %%5-95: %+.0f..%+.0f'%(100*np.mean(np.array(sm)>=np.nanmean(pk)),*(100*np.quantile(sm,[.05,.95]))))
# gerçek al-sat
def real(ad,fx):
    o=[];b=[]
    for r_ in t.itertuples():
        x=r_.hisse+'.IS'; i=T_.get_loc(r_.gun); e0=r_.giris*(C[x].iloc[i]/raw['Close'][x].iloc[i]); j=fx(x,i); o.append(C[x].iloc[j]/e0-1-.004); b.append(MI.iloc[j]/MI.iloc[i]-1)
    o,b=np.array(o),np.array(b); print(f'{ad:28s} net ort {100*np.nanmean(o):+.1f} medyan {100*np.nanmedian(o):+.1f} kazanan %{100*np.nanmean(o>0):.0f} en kötü {100*np.nanmin(o):.0f} | aynı sürede likit piyasa {100*b.mean():+.1f}'); return o
n_=len(T_)-1
for n in (5,10,20,40,60,90): real(f'{n} işlem günü tut',lambda x,i:min(i+n,n_))
for e,ad in ((E20,'EMA20 altına inince sat'),(E50,'EMA50 altına inince sat')):
    def fx(x,i,e=e):
        for j in range(i+1,min(i+121,n_+1)):
            if C[x].iloc[j]<e[x].iloc[j]: return j
        return min(i+120,n_)
    real(ad,fx)
real('bugüne kadar tut',lambda x,i:n_)
# parmak izi
F2={k:x for k,x in FX.items() if k not in('fiyat','tarama')}; F2.update({'atr/oynaklık20':vol,'piyasa değeri sırası(TL hacim)':lq,'gap':O/C.shift()-1,'alt50 mesafe zirve20':C/hh(20)-1}); rows=[]
for k,x in F2.items():
    pr=x.where(uni|C.notna()).rank(axis=1,pct=True)*100; w=[];v0=[]
    for r_,c_l in zip(t.itertuples(),cand): w.append(np.nanmean([pr[r_.hisse+'.IS'].loc[q] for q in c_l])); v0.append(np.nanmean([x[r_.hisse+'.IS'].loc[q] for q in c_l]))
    w=np.array(w); rows.append((k,np.nanmean(w),(np.nanmean(w)-50)/(np.nanstd(w)/np.sqrt((~np.isnan(w)).sum())),*np.nanpercentile(v0,[10,50,90])))
print(pd.DataFrame(rows,columns=['özellik','ort yüzdelik','t','değer%10','medyan','%90']).sort_values('t',key=abs,ascending=False).round(2).to_string(index=False))
