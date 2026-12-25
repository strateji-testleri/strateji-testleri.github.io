"""İzlerden sade kurallar. Seçim 2018-22, sınav 2023-25 ve 2026 ayrı. Alış ertesi açılış, 20 parça."""
import sys,contextlib,io,os; h=os.getcwd(); os.chdir('../bist-alsat'); sys.path.insert(0,'.')
with contextlib.redirect_stdout(io.StringIO()): exec(open('oz.py').read()); import portfoy as pf
os.chdir(h); from multiprocessing import Pool
n=pd.concat([pd.read_csv('nisan_k.csv',parse_dates=['gun'])[['gun','hisse']],pd.read_csv('kesin_tarihli.csv').query("not tarih.str.contains('[?]')",engine='python').assign(gun=lambda d:pd.to_datetime(d.tarih))[['gun','hisse']]]).drop_duplicates()
a20=V.rolling(20).mean(); R14=rsi(14); pat=(r>=.09)|((V>3*a20.shift())&(r>.03)); son=lambda x,a,b:x.shift(a).rolling(b-a+1).max()>0; ust=(C>E20)&(C>E50); h10=H.rolling(10).max(); bant=lambda k:H.rolling(k).max()/L.rolling(k).min()-1; up2=lambda a,b:(a>b)&(a.shift()<=b.shift()); mac=C.ewm(span=12,adjust=False).mean()-C.ewm(span=26,adjust=False).mean(); ms=mac.ewm(span=9,adjust=False).mean()
R_={'1 patlama + dinlenme (sakin hacim)':son(pat,2,10)&(V<.7*a20)&(r.abs()<.03)&ust&(C>.9*h10),
'2 patlama + dar yatay (son 5g bant<%8)':son(pat,5,15)&(bant(5)<.08)&(C>E50)&(V<a20),
'3 yatay tabandan ilk tavan':(r>=.09)&(bant(30).shift()<.25)&(V>3*a20.shift()),
'4 patlama sonrası ortalamaya geri çekilme':son(pat,2,15)&(L<=E20*1.01)&(C>E20)&(E20>E50)&(r.abs()<.04),
'5 patlama + MACD kesişim':son(pat,1,10)&up2(mac,ms)&ust,
'6 patlama + RSI 50-65 + yükselen EMA':son(pat,2,10)&R14.between(50,65).values if False else son(pat,2,10)&(R14>50)&(R14<65)&(E20>E50)&(r.abs()<.03),
'7 sert düşüşte yüksek hacim (PASEU tipi)':(r<-.07)&(V>3*a20.shift())}
SG={k:(x.fillna(False).astype(bool)&LQ) for k,x in R_.items()}; iy=[C.index.searchsorted(pd.Timestamp(x)) for x in ('2018-01-01','2023-01-01','2026-01-01')]
def jb(t): k,f_,hd=t; S=SG[k].values&(up.values[:,None] if f_ else True); g=lambda i,j:np.median([pf.sim(S,i0=i,i1=j,seed=s,hold=hd,stop=0,N=20) for s in range(3)],axis=0); return t,g(iy[0],iy[1]),g(iy[1],iy[2]),g(iy[2],len(C))
if __name__=='__main__':
    for k,x in SG.items(): s=x.shift().fillna(False).astype(bool); d3=x.shift().rolling(3).max().fillna(0)>0; print(f'{k:44s} yakalama aynı gün %{100*np.mean([s[c+".IS"][g] for g,c in zip(n.gun,n.hisse)]):.0f}, 3 gün içinde %{100*np.mean([d3[c+".IS"][g] for g,c in zip(n.gun,n.hisse)]):.0f} | likit hissede 3 günde %{100*d3.loc[n.gun.unique()].values[LQ.loc[n.gun.unique()].values].mean():.0f}')
    print('yıllık, düşüş, işlem/yıl, işlem net %, kazanan, sharpe'); 
    with Pool(4) as p: Z=p.map(jb,[(k,f_,hd) for k in SG for f_ in (0,1) for hd in (20,40)])
    for t,b,c,d_ in sorted(Z,key=lambda q:-q[1][5]): print(f'{t[0][:40]:41s} filtre {t[1]} {t[2]}g 18-22',np.round(b,1),'23-25',np.round(c,1),'2026',np.round(d_[[0,1]],0))
