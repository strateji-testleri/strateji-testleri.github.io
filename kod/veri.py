"""Yahoo'dan toplu indirme: gelmeyen hisseleri küçük gruplarla yeniden dener, hâlâ eksik varsa açıkça yazar."""
import time, pandas as pd, yfinance as yf
def indir(T,**kw):
    T=list(T); kw={**dict(auto_adjust=False,progress=False,threads=8),**kw}; d=yf.download(T,**kw); al=lambda x:set(x['Close'].columns[x['Close'].notna().any()]) if len(x) else set()
    for bekle in (8,15,25):
        ek=[t for t in T if t not in al(d)]
        if len(ek)<=3: break
        time.sleep(bekle); y=yf.download(ek,**{**kw,'threads':3}); g=[t for t in ek if t in al(y)]
        if g: y=y.loc[:,y.columns.get_level_values(1).isin(g)]; d=pd.concat([d.loc[:,~d.columns.get_level_values(1).isin(g)],y],axis=1).sort_index()
    ek=[t[:-3] for t in T if t not in al(d)]
    if ek: print(f"UYARI: {len(ek)} hissenin verisi gelmedi{', LİSTE EKSİK OLABİLİR' if len(ek)>3 else ''}: {' '.join(ek[:15])}{' ...' if len(ek)>15 else ''}")
    return d

# --- Eksik gün onarımı (29 Aralık 2026: Yahoo 28 Aralık'ı 624 hissede boş verdi) ---
import glob, os
YEDEK=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','canli','gunluk_yedek'); ALAN=['Open','High','Low','Close','Volume']; _ham=indir
def _saatlik(T,g):
    x=yf.download(T,interval='60m',start=g,end=str((pd.Timestamp(g)+pd.Timedelta(days=1)).date()),auto_adjust=False,progress=False,threads=6)
    if not len(x): return pd.DataFrame()
    return pd.DataFrame({'Open':x['Open'].bfill().iloc[0],'High':x['High'].max(),'Low':x['Low'].min(),'Close':x['Close'].ffill().iloc[-1],'Volume':x['Volume'].sum()}).dropna(subset=['Close'])
def indir(T,**kw):
    d=_ham(T,**kw)
    if not len(d) or kw.get('interval','1d')!='1d': return d
    say=d['Close'].notna().sum(axis=1); normal=say.iloc[-30:].median(); now=pd.Timestamp.now(tz='Europe/Istanbul')
    for t in say.index[-8:]:
        g=str(t.date())
        if g==str(now.date()):
            if now.hour*60+now.minute>=18*60+30 and len(say)>30 and normal>500 and say[t]>=.98*normal:      # günün tam verisini yedekle, son 8 gün kalsın
                os.makedirs(YEDEK,exist_ok=True); pd.DataFrame({a:d[a].loc[t] for a in ALAN}).dropna(subset=['Close']).round(4).to_csv(os.path.join(YEDEK,g+'.csv'))
                for f in sorted(glob.glob(os.path.join(YEDEK,'*.csv')))[:-8]: os.remove(f)
            continue
        if say[t]>=.9*normal:      # Yahoo bazen geçmiş günün hacmini eksik ya da sıfır verir (30 Aralık 2026): fiyat aynı, yedekteki hacim büyükse yedeği kullan
            f=os.path.join(YEDEK,g+'.csv')
            if os.path.exists(f):
                y=pd.read_csv(f,index_col=0); h=[x for x in d['Close'].columns if x in y.index]; c=d['Close'].loc[t,h]; v=d['Volume'].loc[t,h].fillna(0); b=y.Volume[h]
                e=[x for x in h if abs(c[x]/y.Close[x]-1)<.02 and b[x]>v[x]*1.02]
                if e: d.loc[t,[('Volume',x) for x in e]]=b[e].values; print(f'UYARI: {g} hacmi {len(e)} hissede eksikti, yedekten düzeltildi.')
            continue
        ek=list(d['Close'].columns[d['Close'].loc[t].isna()]); f=os.path.join(YEDEK,g+'.csv'); y=pd.read_csv(f,index_col=0) if os.path.exists(f) else _saatlik(ek,g); kay='akşam yedeğinden' if os.path.exists(f) else 'saatlik veriden (kapanış ve hacim yaklaşık)'
        ek=[h for h in ek if h in y.index]
        for a in ALAN: d.loc[t,[(a,h) for h in ek]]=y.loc[ek,a].values
        print(f'UYARI: Yahoo {g} gününü vermedi; {len(ek)} hisse {kay} tamamlandı.')
    return d
