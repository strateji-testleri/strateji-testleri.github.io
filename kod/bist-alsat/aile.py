import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
d=pd.read_pickle('g.pkl'); d=d.loc[:'2026-12-24']; O,H,L,C,V=[d[k] for k in ('Open','High','Low','Close','Volume')]; C=C.where(C>0)
r=C/C.shift(); J=((r<.795)|(r>1.205)).where(r.notna(),False); f=r.where(J,1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.); O,H,L,C=[x*f for x in (O,H,L,C)]; V=V/f
O=O.where((O>0)&(O<=H*1.001)&(O>=L*.999),C); r=C/C.shift()-1; tl=(C*V); lq=tl.rolling(20).median(); LQ=(lq.rank(axis=1,ascending=False)<=200)&(C.notna().rolling(120).sum()>=110); near=(J.rolling(25).max().shift(-21).fillna(0)>0)
e=lambda n:C.ewm(span=n,adjust=False).mean(); s=lambda n:C.rolling(n).mean(); hh=lambda n:H.rolling(n).max().shift(); dl=C.diff(); rsi=lambda n:100-100/(1+dl.clip(lower=0).ewm(alpha=1/n,adjust=False).mean()/(-dl.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean())
E10,E20,E50,E200=e(10),e(20),e(50),e(200); R2=rsi(2); mk=r.where(LQ).mean(axis=1); MI=(1+mk.fillna(0)).cumprod(); up=MI>MI.ewm(span=50).mean(); UP=pd.DataFrame(np.repeat(up.values[:,None],C.shape[1],1),C.index,C.columns)
scan=(C>=H*.9995)&(r>0)&(C>hh(3))&(V>=2.3*V.shift())&(C>E20); rec=lambda n:scan.shift().rolling(n).max().fillna(0)>0; vol=r.rolling(20).std(); tr=(H-L)/C; m126=C.shift(5)/C.shift(130)-1; m20=C/C.shift(20)-1
SG={'1 tarama, ertesi açılış':scan,
'2 tarama + EMA10a geri çekilme':rec(10)&(L<=E10)&(C>E20)&(r<0),
'3 tarama + 3-15 gün sonra zirve kırılımı':(scan.shift(3).rolling(13).max()>0)&(C>H.shift().rolling(15).max())&(r<.09),
'4 1 yıllık zirve, hacimli, tavansız':(C>hh(250))&(V>1.5*V.rolling(20).mean())&(r<.09)&(r>0),
'5 sert düşüş tepkisi (-%7), EMA200 üstü':(r<-.07)&(C>E200),
'6 yükselen trendde RSI2<10':(C>E50)&(E50>E200)&(R2<10),
'7 dar bant sonrası kırılım':(vol.shift()<=vol.shift().rolling(120).quantile(.2))&(C>hh(20))&(r<.09),
'8 6 aylık momentum ilk 20 + geri çekilme':(m126.where(LQ).rank(axis=1,ascending=False)<=20)&(R2<20)&(C>E50)}
def fwd(n,buy=1): return C.shift(-(n))/O.shift(-1)-1
gap=O.shift(-1)/C-1; ok=LQ&(gap<.09)&(gap>-.09)&~near; TR=slice('2018-01-01','2022-12-31'); TE=slice('2023-01-01','2026-12-24'); cost=.004
def ev(S,n):
    F=fwd(n); b=F.where(ok).mean(axis=1); x=F.where(S&ok); a=x.sub(b,axis=0); out=[]
    for p in (TR,TE):
        q=x.loc[p].stack().dropna(); y=a.loc[p].mean(axis=1).dropna(); z=a.loc[p].stack().dropna(); out+= [len(q),100*(q.mean()-cost),100*(z.mean()-cost),y.mean()/y.std()*(len(y)/max(1,n))**.5 if len(y)>5 else np.nan,100*(q>cost).mean()]
    return out
if __name__=='__main__':
    print('likit evren ortalama gün getirisi %.3f'%(100*mk.loc['2018':].mean()))
    c_=['n','net%','fazla%','t','kaz%']; rows=[]
    for k,S in SG.items():
        for flt,m in (('',True),(' +piyasa>EMA50',UP)):
            for n in (1,3,5,10,20): rows.append([k+flt,n]+ev(S&m if flt else S,n))
    T=pd.DataFrame(rows,columns=['strateji','gün']+['S_'+x for x in c_]+['T_'+x for x in c_]); T.to_pickle('T.pkl'); pd.set_option('display.width',230); print(T.round(2).to_string(index=False))
