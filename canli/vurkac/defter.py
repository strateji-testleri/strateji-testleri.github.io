"""Vur-kaç sanal defteri. Her akşam: (1) önceki kapanışta yazılmış adayların o günkü işlemlerini 1 dakikalık (yoksa 5 dakikalık) veriyle işler,
(2) o günün kapanış taramasını ertesi gün için adaylar.csv'ye yazar. Kurallar README.md'de, 25 Aralık 2026'da donduruldu."""
import os,re,subprocess,sys,pandas as pd,yfinance as yf,warnings; warnings.filterwarnings('ignore')
H_=os.path.dirname(os.path.abspath(__file__)); W=os.environ.get('DEFTER',H_); KOD=os.path.join(H_,'..','..','kod')
TP,SL,KAYMA,BAS,PAY=.02,.01,.002,10000.,.20
p=lambda f:os.path.join(W,f); oku=lambda f,s:pd.read_csv(p(f),dtype={'liste':str}).fillna('') if os.path.exists(p(f)) else pd.DataFrame(columns=s)
A=oku('adaylar.csv',['kapanis','liste','not']); I=oku('islemler.csv',['tarih','hisse','adet','alis','satis','saat','sonuc','brut_yuzde','kar_tl']); G=oku('gunluk.csv',['kapanis','islem_gunu','deger','islem','atlanan'])
now=pd.Timestamp.now(tz='Europe/Istanbul'); BT=pd.read_csv(os.path.join(KOD,'brut_takas.csv'),dtype=str)
def brut(h,g):   # GCM satırında başlangıç = ilk görüldüğü akşam; o sabah bilinmiyordu
    return any(q.hisse==h and (q.baslangic<g if q.kaynak=='GCM' else q.baslangic<=g) and g<=q.bitis for q in BT.itertuples())
def cik(a,q):
    for n,(t,b) in enumerate(q.iterrows()):
        if n and b.Open<=a*(1-SL): return b.Open,t,'stop (boşluk)'
        if n and b.Open>=a*(1+TP): return b.Open,t,'kâr (boşluk)'
        if b.Low<=a*(1-SL): return a*(1-SL),t,'stop'          # aynı mumda ikisi de varsa önce stop
        if b.High>=a*(1+TP): return a*(1+TP),t,'kâr'
    return q.Close.iloc[-1],q.index[-1],'gün sonu'
def veri(h,**k):
    x=yf.Ticker(h+'.IS').history(auto_adjust=False,**k)
    if len(x): x.index=x.index.tz_convert('Europe/Istanbul')
    return x
son=pd.concat([veri(h,period='3mo') for h in('THYAO','AKBNK')]).index.normalize().unique().sort_values(); biten=[str(t.date()) for t in son if t.date()<now.date() or now.hour*60+now.minute>=18*60+30]
if not biten: sys.exit('HATA: işlem günleri okunamadı, hiçbir şey yazılmadı.')
deger=float(G.deger.iloc[-1]) if len(G) else BAS; yeni=[]
for x in A.sort_values('kapanis').itertuples():
    if x.kapanis in set(G.kapanis): continue
    g=next((b for b in biten if b>x.kapanis),None)
    if g is None: continue
    L=x.liste.split(); atl=[]; al=[]; bekle=False
    for h in L:
        if brut(h,g): atl.append(h+':brüt takas'); continue
        e=str((pd.Timestamp(g)+pd.Timedelta(days=1)).date()); q=veri(h,interval='1m',start=g,end=e) if (now.date()-pd.Timestamp(g).date()).days<=6 else []
        if len(q)<60: q=veri(h,interval='5m',start=g,end=e)
        q=q[q.Volume.notna()].dropna(subset=['Open','High','Low','Close']) if len(q) else q
        d=veri(h,start=str((pd.Timestamp(x.kapanis)-pd.Timedelta(days=5)).date()),end=g)
        d=d.dropna(subset=['Close']); yd=os.path.join(H_,'..','gunluk_yedek',x.kapanis+'.csv')
        if (not len(d) or str(d.index[-1].date())!=x.kapanis) and os.path.exists(yd):      # Yahoo önceki günü vermediyse akşam yedeği
            z=pd.read_csv(yd,index_col=0); d=z.loc[[h+'.IS']] if h+'.IS' in z.index else d.iloc[:0]
        elif len(d) and str(d.index[-1].date())!=x.kapanis: d=d.iloc[:0]
        if len(q)<20 or not len(d):
            if g==biten[-1]: bekle=True
            atl.append(h+':veri yok'); continue
        a=q.Open.iloc[0]; ref=d.Close.iloc[-1]
        if a>=ref*1.095: atl.append(h+':tavandan açıldı'); continue
        if a<ref*.88: atl.append(h+':bölünme/bedelsiz'); continue
        al.append((h,a,q))
    if bekle: print(f'{g}: {" ".join(atl)} -> gün bekletildi, sonraki çalıştırmada yeniden denenecek'); break
    pay=min(PAY,1/len(al)) if al else 0; kar=0; n=0
    for h,a,q in al:
        ad=int(deger*pay/a)
        if ad<1: atl.append(h+':para yetmedi'); continue
        s,t,ne=cik(a,q); k=ad*(s-a)-ad*a*KAYMA; kar+=k; n+=1; I.loc[len(I)]=[g,h,ad,round(a,4),round(s,4),t.strftime('%H:%M'),ne,round(100*(s/a-1),2),round(k,2)]; yeni.append(f'  {g} {h}: {ad} adet {a:.2f} -> {s:.2f} ({ne} {t:%H:%M}) {k:+.2f} TL')
    deger+=kar; G.loc[len(G)]=[x.kapanis,g,round(deger,2),n,' '.join(atl).replace(',',';')]; yeni.append(f'  {g}: {n} işlem, defter {deger:,.0f} TL'+(f' | alınmayan: {"; ".join(atl)}' if atl else ''))
if biten[-1] not in set(A.kapanis) and '--tarama-yok' not in sys.argv:
    o=subprocess.run([sys.executable,os.path.join(KOD,'bist-hacimli-tavan','tarama.py'),biten[-1]],capture_output=True,text=True); m=re.search(r'^\d{4}-\d\d-\d\d (\d+) hisse',o.stdout,re.M); L=re.findall(r'^([A-Z0-9]{4,6}) +[\d.]',o.stdout,re.M)
    if o.returncode or not m or int(m[1])!=len(L): print('HATA: tarama okunamadı, aday yazılmadı.',o.stderr[-300:])
    else: nt='veri eksik' if 'LİSTE EKSİK' in o.stdout else ''; A.loc[len(A)]=[biten[-1],' '.join(L),nt]; print(f'{biten[-1]} kapanışı, ertesi güne aday: {" ".join(L) or "yok"} {nt}')
A.to_csv(p('adaylar.csv'),index=False); I.to_csv(p('islemler.csv'),index=False); G.to_csv(p('gunluk.csv'),index=False)
print('\n'.join(yeni) or 'yeni işlem günü yok'); print(f"defter {deger:,.0f} TL ({100*(deger/BAS-1):+.2f}%) · toplam {len(I)} işlem"+(f" · hedef %{100*I.sonuc.str.startswith('kâr').mean():.0f} · işlem ort. {I.brut_yuzde.mean()-100*KAYMA:+.2f}% (net)" if len(I) else ''))
