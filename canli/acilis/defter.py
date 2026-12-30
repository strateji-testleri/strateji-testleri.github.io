"""Açılış sanal defteri: tavan kapatan liste hissesi en çok +%1 yukarıda açılırsa al, +%3 sat, dolmazsa gün sonu. Kurallar README.md'de, 30 Aralık 2026'da donduruldu.
Adaylar canli/vurkac/adaylar.csv'den okunur; önce vur-kaç defteri çalışmalı."""
import math,os,sys,pandas as pd,yfinance as yf,warnings; warnings.filterwarnings('ignore')
H_=os.path.dirname(os.path.abspath(__file__)); W=os.environ.get('DEFTER',H_); ILK=os.environ.get('ILK','2026-12-30')
BOS,TP,KAYMA,BAS,PAY=.01,.03,.002,10000.,.20
p=lambda f:os.path.join(W,f); oku=lambda f,s:pd.read_csv(p(f)).fillna('') if os.path.exists(p(f)) else pd.DataFrame(columns=s)
A=pd.read_csv(os.path.join(H_,'..','vurkac','adaylar.csv'),dtype=str).fillna(''); A=A[A.kapanis>=ILK]
I=oku('islemler.csv',['tarih','hisse','adet','alis','satis','saat','sonuc','brut_yuzde','kar_tl']); G=oku('gunluk.csv',['kapanis','islem_gunu','deger','islem','alinmayan'])
now=pd.Timestamp.now(tz='Europe/Istanbul'); BT=pd.read_csv(os.path.join(H_,'..','..','kod','brut_takas.csv'),dtype=str)
def brut(h,g): return any(q.hisse==h and (q.baslangic<g if q.kaynak=='GCM' else q.baslangic<=g) and g<=q.bitis for q in BT.itertuples())
def adim(x): return next((a for u,a in((20,.01),(50,.02),(100,.05),(250,.1),(500,.25),(1000,.5),(2500,1)) if x<u),2.5)
asagi=lambda x:round(math.floor(x/adim(x)+1e-6)*adim(x),2); yukari=lambda x:round(math.ceil(x/adim(x)-1e-6)*adim(x),2)
def veri(h,**k):
    x=yf.Ticker(h+'.IS').history(auto_adjust=False,**k)
    if len(x): x.index=x.index.tz_convert('Europe/Istanbul'); x=x.dropna(subset=['Open','High','Low','Close'])
    return x
def kapanis(h,g):      # g günü kapanışı: akşam yedeği, yoksa Yahoo
    f=os.path.join(H_,'..','gunluk_yedek',g+'.csv')
    if os.path.exists(f):
        z=pd.read_csv(f,index_col=0).Close
        if h+'.IS' in z.index: return float(z[h+'.IS'])
    x=veri(h,start=g,end=str((pd.Timestamp(g)+pd.Timedelta(days=1)).date())); return float(x.Close.iloc[-1]) if len(x) else None
son=pd.concat([veri(h,period='3mo') for h in('THYAO','AKBNK')]).index.normalize().unique().sort_values(); gunler=[str(t.date()) for t in son]; biten=[t for t in gunler if t<str(now.date()) or now.hour*60+now.minute>=18*60+30]
if not biten: sys.exit('HATA: işlem günleri okunamadı, hiçbir şey yazılmadı.')
deger=float(G.deger.iloc[-1]) if len(G) else BAS; yeni=[]
for x in A.sort_values('kapanis').itertuples():
    if x.kapanis in set(G.kapanis): continue
    g=next((b for b in biten if b>x.kapanis),None)
    if g is None: continue
    dun=next((b for b in reversed(gunler) if b<x.kapanis),None); atl=[]; al=[]; bekle=False
    for h in x.liste.split():
        if brut(h,g): atl.append(h+':brüt takas'); continue
        ref,onc=kapanis(h,x.kapanis),kapanis(h,dun); e=str((pd.Timestamp(g)+pd.Timedelta(days=1)).date())
        if ref and onc and ref/onc<1.09: atl.append(h+':tavan kapatmadı'); continue
        q=veri(h,interval='1m',start=g,end=e) if (now.date()-pd.Timestamp(g).date()).days<=6 else []
        if len(q)<60: q=veri(h,interval='5m',start=g,end=e)
        if len(q)<20 or not ref or not onc:
            bekle|=g==biten[-1]; atl.append(h+':veri yok'); continue
        a=float(q.Open.iloc[0]); lim=asagi(ref*(1+BOS))
        if a<ref*.88: atl.append(h+':bölünme/bedelsiz'); continue
        if a>lim+1e-9: atl.append(f'{h}:{a:.2f} açıldı (sınır {lim:.2f})'); continue
        al.append((h,a,q))
    if bekle: print(f'{g}: {" ".join(atl)} -> gün bekletildi, sonraki çalıştırmada yeniden denenecek'); break
    pay=min(PAY,1/len(al)) if al else 0; kar=0; n=0
    for h,a,q in al:
        ad=int(deger*pay/a)
        if ad<1: atl.append(h+':para yetmedi'); continue
        hd=yukari(a*(1+TP)); v=q[q.High>=hd-1e-9]
        s,t,ne=(hd,v.index[0],'kâr') if len(v) else (float(q.Close.iloc[-1]),q.index[-1],'gün sonu')
        k=ad*(s-a)-ad*a*KAYMA; kar+=k; n+=1; I.loc[len(I)]=[g,h,ad,round(a,4),round(s,4),t.strftime('%H:%M'),ne,round(100*(s/a-1),2),round(k,2)]; yeni.append(f'  {g} {h}: {ad} adet {a:.2f} -> {s:.2f} ({ne} {t:%H:%M}) {k:+.2f} TL')
    deger+=kar; G.loc[len(G)]=[x.kapanis,g,round(deger,2),n,'; '.join(atl).replace(',',';')]; yeni.append(f'  {g}: {n} işlem, defter {deger:,.0f} TL'+(f' | alınmayan: {"; ".join(atl)}' if atl else ''))
if len(A) and A.kapanis.iloc[-1]==biten[-1]:
    dun=next((b for b in reversed(gunler) if b<biten[-1]),None); o=[]
    for h in A.liste.iloc[-1].split():
        r,k=kapanis(h,biten[-1]),kapanis(h,dun)
        if r and k and r/k>=1.09: o.append(f'{h} en çok {asagi(r*(1+BOS)):.2f}'+(' (brüt takas, alınmaz)' if brut(h,str((pd.Timestamp(biten[-1])+pd.Timedelta(days=1)).date())) else ''))
    print('ertesi gün alış sınırları:',' · '.join(o) or 'tavan kapatan aday yok')
if yeni: I.to_csv(p('islemler.csv'),index=False); G.to_csv(p('gunluk.csv'),index=False)
print('\n'.join(yeni) or 'yeni işlem günü yok'); print(f"defter {deger:,.0f} TL ({100*(deger/BAS-1):+.2f}%) · toplam {len(I)} işlem"+(f" · kârlı %{100*(I.kar_tl>0).mean():.0f} · işlem ort. {I.brut_yuzde.mean()-100*KAYMA:+.2f}% (net)" if len(I) else ''))
