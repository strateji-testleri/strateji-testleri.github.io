"""Tarama sinyalleri (işlem günü = ertesi gün) ve gün içi mumlar. ONBELLEK klasörüne yazar."""
import os,sys,time,numpy as np,pandas as pd,yfinance as yf,warnings; warnings.filterwarnings('ignore')
D=os.path.dirname(os.path.abspath(__file__)); ON=os.environ['ONBELLEK']
def sinyaller():
    K=pd.read_csv(D+'/hisseler.csv',index_col=0).lot; d=pd.read_pickle(D+'/../bist-alsat/g.pkl'); C,H,V=[d[k] for k in('Close','High','Volume')]; C=C.where(C>0); ham=C
    r=C/C.shift(); k=r.where((r<.795)|(r>1.205),1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.); C,H,V=C*k,H*k,V/k; r=C/C.shift()
    m=(r>1)&(r<=1.11)&(C>=H*.9995)&(C>H.rolling(3).max().shift())&(C>C.ewm(span=20,adjust=False).mean())&(V>=2.3*V.shift())&(C*V>=5.3e6)&(C.notna().cumsum()>=20)&((C*K.reindex(C.columns)).fillna(9e9)>=6e8)
    R=[(C.index[i+1],C.columns[j],ham.iat[i,j],r.iat[i,j]>=1.09) for i,j in np.argwhere(m.values) if i+1<len(C) and C.index[i]>=pd.Timestamp('2024-02-15')]
    y=pd.read_csv(D+'/../../canli/gunluk_yedek/2026-12-28.csv',index_col=0).Close; k25=ham.loc['2026-12-25']
    R+=[(pd.Timestamp('2026-12-28'),h+'.IS',k25[h+'.IS'],True) for h in('KCAER',)]+[(pd.Timestamp('2026-12-29'),h+'.IS',y[h+'.IS'],h not in('AKSGY','ULUFA','ANSGR')) for h in 'AKSGY ANSGR BJKAS EDATA ESCAR FENER NETAS RTALB ULUFA'.split()]
    B=pd.read_csv(D+'/../brut_takas.csv'); R=pd.DataFrame(R,columns=['gun','t','ref','tavan']).drop_duplicates(['gun','t'])
    return R[[not any(q.hisse+'.IS'==x.t and q.baslangic<=str(x.gun.date())<=q.bitis for q in B.itertuples()) for x in R.itertuples()]]
if __name__=='__main__':
    s=sinyaller(); s.to_pickle(ON+'/sinyal.pkl'); print('sinyal',len(s),'son 3 ay',(s.gun>='2026-10-09').sum(),flush=True)
    for ara,per,T in(('15m','60d',sorted(s[s.gun>='2026-10-09'].t.unique())),('60m','730d',sorted(s.t.unique()))):
        o={}
        for tur in range(4):
            ek=[t for t in T if t not in o]
            for a in range(0,len(ek),40):
                x=yf.download(ek[a:a+40],interval=ara,period=per,auto_adjust=False,progress=False,threads=5,group_by='ticker')
                for t in ek[a:a+40]:
                    if t in x.columns.get_level_values(0):
                        q=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                        if len(q): q.index=q.index.tz_convert('Europe/Istanbul'); o[t]=q.astype('float32')
                time.sleep(1)
            if len(ek)==0: break
            time.sleep(5)
        pd.to_pickle(o,f'{ON}/{ara}.pkl'); print(ara,'hisse',len(T),'gelen',len(o),flush=True)
