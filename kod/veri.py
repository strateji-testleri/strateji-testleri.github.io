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
