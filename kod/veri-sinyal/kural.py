"""Günlük veride parmak izi. y = o gün listede; karşılaştırma aynı günün diğer hisseleri. Ö = önceki kapanışta bilinen."""
import sys,contextlib,io,os; h=os.getcwd(); os.chdir('../bist-alsat'); sys.path.insert(0,'.')
with contextlib.redirect_stdout(io.StringIO()): exec(open('oz.py').read())
os.chdir(h); n=pd.read_csv('nisan_k.csv',parse_dates=['gun']); k=pd.read_csv('kesin_tarihli.csv'); k=k[~k.tarih.str.contains(r'\?')]; k['gun']=pd.to_datetime(k.tarih); k=k[~((k.gun>='2026-04-01')&(k.gun<='2026-04-21'))]
def mask(z): M=pd.DataFrame(False,C.index,C.columns); [M.__setitem__(x+'.IS',M[x+'.IS'].where(M.index!=g,True)) for g,x in zip(z.gun,z.hisse)]; return M
Y=mask(n); YS=mask(n[n.tur=='S']); YY=mask(n[n.tur=='Y']); YK=mask(k); EV=C.notna()&(C.shift(1).notna())
for ad,z in (('nisan',n),('diğer',k)): q=[(H[x+'.IS'].iloc[(i:=C.index.get_loc(g)):i+25].max()/C[x+'.IS'].iloc[i]-1, (H.iloc[i:i+25].max()/C.iloc[i]-1)[LQ.iloc[i]].median(),C[x+'.IS'].iloc[i+20]/C[x+'.IS'].iloc[i]-1,(C.iloc[i+20]/C.iloc[i]-1)[LQ.iloc[i]].mean(),C[x+'.IS'].iloc[i+5]/C[x+'.IS'].iloc[i]-1,(C.iloc[i+5]/C.iloc[i]-1)[LQ.iloc[i]].mean()) for g,x in zip(z.gun,z.hisse)]; q=100*np.array(q); print(ad,len(z),'25g zirve medyan %.1f (likit medyan %.1f) | 20g ort %.1f medyan %.1f (piyasa %.1f) | 5g ort %.1f (piyasa %.1f)'%(np.nanmedian(q[:,0]),np.nanmean(q[:,1]),np.nanmean(q[:,2]),np.nanmedian(q[:,2]),np.nanmean(q[:,3]),np.nanmean(q[:,4]),np.nanmean(q[:,5])))
print('listede likit200 payı',np.mean([LQ[x+'.IS'][g] for g,x in zip(n.gun,n.hisse)]).round(2))
F2={a:b for a,b in FX.items() if a!='tarama'}
macd=C.ewm(span=12,adjust=False).mean()-C.ewm(span=26,adjust=False).mean(); ms=macd.ewm(span=9,adjust=False).mean()
F2.update({'macd-sinyal':(macd-ms)/C,'hacim/dün':V/V.shift(),'max hac 10g/ort60':V.rolling(10).max()/V.rolling(60).mean(),'max gün% 10g':r.rolling(10).max(),'g5':C/C.shift(5)-1,'g3':C/C.shift(3)-1,'EMA5':C/e(5)-1,'EMA10':C/E10-1,'gün konumu':(C-L)/(H-L),'oynaklık20':vol,'gün aralığı':(H-L)/C,'yaş(gün)':C.notna().cumsum()})
def auc(x,y):
    a=[]
    for g in y.index[y.any(axis=1)]:
        m=EV.loc[g]&x.loc[g].notna(); rk=x.loc[g][m].rank(pct=True); a+=list(rk[y.loc[g][m]].values)
    a=np.array(a); return a.mean(),(a.mean()-.5)/(a.std()/len(a)**.5) if len(a)>3 else np.nan
R_=[]
for a,x in F2.items(): R_.append((a,*auc(x.shift(),Y),*auc(x,Y),auc(x.shift(),YS)[0],auc(x.shift(),YY)[0],*auc(x.shift(),YK)))
print(pd.DataFrame(R_,columns=['özellik','Ö auc','Ö t','gün auc','gün t','Ö süper','Ö yük.risk','diğer Ö','diğer t']).sort_values('Ö t',key=abs,ascending=False).round(2).to_string(index=False))
# olaylar
def x_up(a,b): return (a>b)&(a.shift()<=b.shift())
def st_(n,m):
    tr=np.maximum(H-L,np.maximum((H-C.shift()).abs(),(L-C.shift()).abs())); a=tr.ewm(alpha=1/n,adjust=False).mean(); mid=(H+L)/2; up_,dn=(mid+m*a).values,(mid-m*a).values; c=C.values; fu,fd=up_.copy(),dn.copy(); d_=np.zeros(c.shape)
    for t in range(1,len(c)):
        fu[t]=np.where((up_[t]<fu[t-1])|(c[t-1]>fu[t-1])|np.isnan(fu[t-1]),up_[t],fu[t-1]); fd[t]=np.where((dn[t]>fd[t-1])|(c[t-1]<fd[t-1])|np.isnan(fd[t-1]),dn[t],fd[t-1]); d_[t]=np.where(c[t]>fu[t-1],1,np.where(c[t]<fd[t-1],-1,d_[t-1]))
    return pd.DataFrame(d_,C.index,C.columns)
s1=st_(10,3); s2=st_(10,2); m20_=C.rolling(20).mean(); sd=C.rolling(20).std(); R14=rsi(14)
E_={'SuperTrend(10,3) yönü yukarı':s1>0,'SuperTrend(10,3) dönüş son3g':((s1>0)&(s1.shift()<0)).rolling(3).max()>0,'SuperTrend(10,2) dönüş son3g':((s2>0)&(s2.shift()<0)).rolling(3).max()>0,'MACD kesişim son3g':x_up(macd,ms).rolling(3).max()>0,'EMA5/20 kesişim son5g':x_up(e(5),E20).rolling(5).max()>0,'EMA20 üstü':C>E20,'EMA50 üstü':C>E50,'EMA200 üstü':C>E200,'EMA20>50>200':(E20>E50)&(E50>E200),'RSI>50':R14>50,'RSI 50 kesişim son3g':x_up(R14,R14*0+50).rolling(3).max()>0,'20g zirve kırılımı son3g':(C>hh(20)).rolling(3).max()>0,'Bollinger üst kırılım son3g':(C>m20_+2*sd).rolling(3).max()>0,'son 10g tavan':(r>.09).rolling(10).max()>0,'dün tavan':r>.09,'dün hacim>2x20g':V>2*V.rolling(20).mean().shift(),'bizim tarama son10g':scan.rolling(10).max()>0,'son10g hacim>3x':(V>3*V.rolling(20).mean().shift()).rolling(10).max()>0,'fiyat<50TL':C<50}
print('olay (önceki kapanışta) | listede % | aynı günlerde tüm hisseler % | likit200 % | diğer sinyallerde %')
for a,x in E_.items():
    x=x.shift().fillna(False).astype(bool); gu=Y.any(axis=1); gk=YK.any(axis=1); print(f'{a:32s} {100*x[Y].stack().mean() if 0 else 100*x.values[Y.values].mean():5.0f} {100*x[gu].values[EV[gu].values].mean():5.0f} {100*x[gu].values[LQ[gu].values].mean():5.0f} | {100*x.values[YK.values].mean():5.0f} (likit {100*x[gk].values[LQ[gk].values].mean():.0f}) | süper {100*x.values[YS.values].mean():.0f} riskli {100*x.values[YY.values].mean():.0f}')
