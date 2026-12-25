import sys, contextlib, io; sys.path.insert(0,'../bist-alsat')
with contextlib.redirect_stdout(io.StringIO()): from topla import *
t=pd.read_csv('../veri-sinyal/gunlu.csv',parse_dates=['gun']); t=t[(t.kat==1)&(t.maliyet<=1)]; T_=C.index
rs=rsi(14); av20=av(20); core=(lq.rank(axis=1,ascending=False)<=200)&(C>E20)&(C>E50)&rs.between(50,75) if hasattr(rs,'between') else (lq.rank(axis=1,ascending=False)<=200)&(C>E20)&(C>E50)&(rs>50)&(rs<75)
P_={'fiyat vekili: likit, EMA20/50 üstü, RSI 50-75':core,'+ hacim artıyor (20g>1,2x100g)':core&(av20>1.2*av(100)),'+ hacim artıyor ve oynak':core&(av20>1.2*av(100))&(vol.rank(axis=1,pct=True)>.6),'+ EMA200 üstüne yeni çıkmış':core&(C>E200)&(C/E200<1.2)&(av20>1.2*av(100))}
per=[('Oca-May 2026',slice('2026-01-01','2026-05-31')),('2018-22',TR),('2023-25',slice('2023-01-01','2025-12-31'))]
print('20 / 60 gün net ortalama, (piyasa üstü)')
for k,S in P_.items():
    S=fresh(S.fillna(False),20); print(f'{k:46s}',' | '.join(f'{nm}: '+' '.join('%+.1f (%+.1f)'%(ev2(S,p,n)[1],ev2(S,p,n)[2]) for n in (20,60))+f' n={ev2(S,p,20)[0]}' for nm,p in per))
def hit(S,w=5): 
    k=0
    for r_ in t.itertuples(): i=T_.get_loc(r_.gun); k+=bool(S[r_.hisse+'.IS'].iloc[max(0,i-w):i+w+1].any())
    b=np.mean([S.iloc[max(0,T_.get_loc(g_)-w):T_.get_loc(g_)+w+1].any()[LQ.loc[g_]].mean() for g_ in t.gun]); return f'%{100*k/len(t):.0f} (rastgele likit hissede %{100*b:.0f})'
for nm,S in (('sessiz güç',A['E dar bant, zirveye yakın, güçlü']),('ikinci kırılım',pd.DataFrame(S0,C.index,C.columns)),('hacimli tavan',scan),('A hacim rejimi',A['A hacim rejimi (KBORU tipi)']),('C OBV zirvede',A['C OBV zirvede, fiyat değil']),('D EMA200 çıkışı',A['D EMA200 üstüne ilk çıkış'])): print('listenin ±5 günde bizim taramada görünme oranı |',nm,hit(S))
# tek hisseye bağımlılık + zamanlama
o=[]; 
for r_ in t.itertuples(): x=r_.hisse+'.IS'; i=T_.get_loc(r_.gun); o.append((r_.hisse,r_.ay,100*(C[x].iloc[i+60]/O[x].iloc[i+1]-1.004),100*(C[x].iloc[i+20]/O[x].iloc[i+1]-1.004),100*(MI.iloc[i+60]/MI.iloc[i]-1),100*(MI.iloc[i+20]/MI.iloc[i]-1)))
o=pd.DataFrame(o,columns=['h','ay','g60','g20','p60','p20']); print('ERTESİ AÇILIŞTAN alış: 20g %.1f (piyasa %.1f) 60g %.1f (piyasa %.1f); 60g en iyi 3 hariç %.1f, medyan %.1f'%(o.g20.mean(),o.p20.mean(),o.g60.mean(),o.p60.mean(),o.g60.sort_values().iloc[:-3].mean(),o.g60.median())); print(o.groupby('ay')[['g20','p20','g60','p60']].mean().round(1).to_string()); print('en iyi/kötü 60g',o.sort_values('g60').iloc[[0,1,2,-3,-2,-1]][['h','g60']].round(0).values.tolist())
