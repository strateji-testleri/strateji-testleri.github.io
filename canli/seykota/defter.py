"""Seykota tarzı sanal defter: 100.000 TL, yarısı BIST (SR 140/20, risk %0,5), yarısı ABD 78 hisse (EMA15/150, risk %1).
Sinyal kapanışta, işlem ertesi açılışta. Sabah (08:00 TSİ sonrası) çalışır, her piyasanın işlenmemiş günlerini sırayla işler.
Fiyatlar düzeltilmiş seridir; bölünme/temettü olunca adet, son işlenen günün fiyat oranıyla düzeltilir."""
import os, sys, json, ast, re, numpy as np, pandas as pd, yfinance as yf, warnings; warnings.filterwarnings('ignore')
H_=os.path.dirname(os.path.abspath(__file__)); K=os.path.join(H_,'..','..','kod'); sys.path.insert(0,os.path.join(K,'seykota')); from sey import prep
D=os.environ.get('DEFTER',H_); DF=os.path.join(D,'durum.json'); BAS=pd.Timestamp(os.environ.get('BASLANGIC','2026-12-28')); BOS=bool(os.environ.get('BOS'))   # BOS: devralmadan başla (deneme)
SER=100000.0; AY={'BIST':dict(sy='SR',risk=.005,cost=.002,lim=.095),'ABD':dict(sy='EA',risk=.01,cost=.0005,lim=None)}; MX=.10; ESIK=.05
now=pd.Timestamp.now(tz='Europe/Istanbul'); bitis=now.date()-pd.Timedelta(days=0 if now.hour>=3 else 1); F=('Open','High','Low','Close','Volume')
def al(T,per,adj): d=yf.download(T,period=per,auto_adjust=adj,progress=False,threads=8); return d[[t.date()<bitis for t in d.index]]
def kirp(d,s,n):       # son günler eksikse o günden itibaren işleme
    ok=d['Close'][s].notna().sum(axis=1)>=n; ix=d.index
    while len(ix) and not ok[ix[-1]]: ix=ix[:-1]
    return d.loc[ix[ok[ix]]]
BT=list(pd.read_csv(os.path.join(K,'bist-hacimli-tavan','hisseler.csv')).iloc[:,0])
UT=re.search(r'P="([^"]+)"',open(os.path.join(K,'seykota','indir.py')).read()).group(1).split(); UT.remove('X')
b=al(BT,'2y',False); b=kirp(b,BT,500); u=al(UT+['SPY','BIL'],'3y',True); u=kirp(u,UT,70); xu=al(['XU100.IS'],'2y',False)['Close'].iloc[:,0].dropna(); fx=al(['TRY=X'],'2y',True)['Close'].iloc[:,0].dropna(); fx=fx[(fx/fx.rolling(5,min_periods=1).median()-1).abs()<.08]
if len(b)<200 or len(u)<400 or len(xu)<200 or len(fx)<200: sys.exit(f'Veri eksik (BIST {len(b)}, ABD {len(u)}, endeks {len(xu)}, kur {len(fx)}); defter işlenmedi.')
O,H,L,C,V=[b[k] for k in F]; C=C.where(C>0); r=C/C.shift(); J=(r<.795)|(r>1.205); f=r.where(J,1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.); O,H,L,C=[x*f for x in (O,H,L,C)]; V=V/f; O=O.where((O>0)&(O<=H*1.001)&(O>=L*.999),C)
LQ=((C*V).rolling(20).median().rank(axis=1,ascending=False)<=200)&(C.notna().rolling(120).sum()>=110); W={'BIST':(prep(O,H,L,C,LQ),list(C.columns),C),'ABD':(prep(*[u[k][UT] for k in F[:4]]),UT,u['Close'][UT])}
bil=u['Close']['BIL'].pct_change().fillna(0); asof=lambda s,t:float(s.loc[:t].iloc[-1]); kur=lambda t:asof(fx,t)
if os.path.exists(DF): st=json.load(open(DF))
else:
    k0=kur(BAS-pd.Timedelta(days=1)); st={'son':{'BIST':None,'ABD':None},'gun':None,'baz':{'kur':k0,'xu':asof(xu,BAS-pd.Timedelta(days=1)),'spy':asof(u['Close']['SPY'],BAS-pd.Timedelta(days=1))},'abd_islem':0,'taraf':{'BIST':{'nakit':SER/2,'poz':{}},'ABD':{'nakit':SER/2/k0,'poz':{}}}}
for m,(P,T,CC) in W.items():                     # bölünme / temettü düzeltmesi
    s0=st['son'][m]
    for h,q in st['taraf'][m]['poz'].items():
        k=h+('.IS' if m=='BIST' else ''); y=CC[k].loc[:q['son_gun']].dropna(); g=q['son']/y.iloc[-1]
        if abs(g-1)>1e-6: q['adet']*=g; q['alis']/=g; q['son']/=g
deger=lambda m:st['taraf'][m]['nakit']+sum(q['adet']*q['son'] for q in st['taraf'][m]['poz'].values())
isl=[]; gun=[]
def yaz(g,m,h,y,p,a,kz=''): isl.append([g,m,h,y,round(float(p),4),round(float(a),4),kz]); st['abd_islem']+=(m=='ABD')
for t in sorted(set(b.index)|set(u.index)):
    if t<BAS: continue
    g=str(t.date()); islendi=False
    for m,(P,T,CC) in W.items():
        ix=P['idx']; s0=st['son'][m]
        if t not in ix or (s0 and t<=pd.Timestamp(s0)): continue
        islendi=True; A=AY[m]; B=st['taraf'][m]; Z=B['poz']; i=ix.get_loc(t); ent,ex,dist=P[A['sy']]; op,cl,pc=P['O'][i],P['C'][i],P['PC'][i]; kod=lambda j:T[j][:-3] if m=='BIST' else T[j]; yer={kod(j):j for j in range(len(T))}; c=A['cost']; lim=A['lim']
        if m=='ABD': B['nakit']*=1+bil.iloc[i]
        ilk=s0 is None and not BOS
        gap=lambda j:op[j]/pc[j]-1 if pc[j]>0 and op[j]>0 else 0
        for h in list(Z):
            j=yer[h]; q=Z[h]
            if ex[i-1,j] and op[j]>0 and not (lim and gap(j)<-lim): B['nakit']+=q['adet']*op[j]*(1-c); yaz(g,m,h,'SAT',op[j],q['adet'],round(100*(op[j]*(1-c)/(q['alis']*(1+c))-1),2)); del Z[h]
        val=B['nakit']+sum(q['adet']*(op[yer[h]] if op[yer[h]]>0 else q['son']) for h,q in Z.items()); aday=[]
        if ilk: aday=[(yer[h],w*val,'DEVRAL') for h,w in json.load(open(os.path.join(H_,'baslangic.json')))[m].items() if not ex[i-1,yer[h]]]
        y=np.where(ent[i-1]&~ex[i-1]&(dist[i-1]>0))[0]; np.random.default_rng(int(g.replace('-',''))).shuffle(y); var={x[0] for x in aday}; aday+=[(j,min(A['risk']*val/(dist[i-1,j]/pc[j]),MX*val),'AL') for j in y if j not in var]
        for j,w,ad in aday:
            h=kod(j); w=min(w,B['nakit'])
            if h in Z or not op[j]>0 or (lim and gap(j)>lim) or w<.002*val: continue
            a=w/(op[j]*(1+c)); a=float(int(a)) if m=='BIST' else a
            if a<=0: continue
            B['nakit']-=a*op[j]*(1+c); Z[h]={'adet':a,'alis':float(op[j]),'son':float(op[j]),'son_gun':g,'tarih':g}; yaz(g,m,h,ad,op[j],a)
        for h,q in Z.items():
            if cl[yer[h]]>0: q['son']=float(cl[yer[h]]); q['son_gun']=g
        st['son'][m]=g
    if not islendi or (st['gun'] and g<=st['gun']): continue
    k=kur(t); vb,va=deger('BIST'),deger('ABD')*k; top=vb+va
    if st['gun'] and st['gun'][:7]!=g[:7] and abs(vb/top-.5)>ESIK:        # ay başı eşitleme
        for m,v,bol in (('BIST',vb,1),('ABD',va,k)):
            B=st['taraf'][m]; x=top/2/v; hed=top/2/bol; c=AY[m]['cost']; mas=0
            for h,q in B['poz'].items(): y=q['adet']*x; y=float(int(y)) if m=='BIST' else y; mas+=abs(y-q['adet'])*q['son']*c; st['abd_islem']+=(m=='ABD'); q['adet']=y
            B['poz']={h:q for h,q in B['poz'].items() if q['adet']>0}; B['nakit']=hed-mas-sum(q['adet']*q['son'] for q in B['poz'].values())
        isl.append([g,'-','-','ESITLEME',0,0,'']); vb,va=deger('BIST'),deger('ABD')*k; top=vb+va
    z=st['baz']; X=asof(xu,t)/z['xu']; S=asof(u['Close']['SPY'],t)*k/(z['spy']*z['kur']); gun.append([g,round(top,2),round(vb,2),round(va,2),len(st['taraf']['BIST']['poz']),len(st['taraf']['ABD']['poz']),round(k,4),round(SER*(X+S)/2,2),round(SER*S,2),round(SER*k/z['kur'],2)]); st['gun']=g
for ad,rows,cols in (('islemler.csv',isl,'tarih,taraf,hisse,yon,fiyat,adet,kar_yuzde'),('gunluk.csv',gun,'tarih,deger_tl,bist_tl,abd_tl,bist_poz,abd_poz,kur,yari_xu100_yari_spy,spy_tl,dolar_tl')):
    p=os.path.join(D,ad)
    if rows: pd.DataFrame(rows,columns=cols.split(',')).to_csv(p,mode='a',header=not os.path.exists(p),index=False)
if gun or isl: json.dump(st,open(DF,'w'),indent=1,ensure_ascii=False)
print(f"işlenen gün {len(gun)} · veri sonu BIST {b.index[-1].date()} ABD {u.index[-1].date()}"); [print('  ',*x) for x in isl[-40:]]
if not st['gun']: print('Defter henüz başlamadı; ilk alışlar',BAS.date(),'açılışından.'); sys.exit()
G=pd.read_csv(os.path.join(D,'gunluk.csv')); e=G.deger_tl; s=G.iloc[-1]; Yz=lambda v:f'{100*(v/SER-1):+.1f}%'; pk=np.maximum(e.cummax(),SER)
print(f"{s.tarih}: {s.deger_tl:,.0f} TL ({Yz(s.deger_tl)}) en büyük düşüş {100*(e/pk-1).min():.1f}% | BIST {s.bist_tl:,.0f} · ABD {s.abd_tl:,.0f} | yarı BIST100 yarı SPY {Yz(s.yari_xu100_yari_spy)} · SPY {Yz(s.spy_tl)} · dolar {Yz(s.dolar_tl)} | ABD işlem {st['abd_islem']} (Midas olsa {1.5*st['abd_islem']:.0f} $)")
for m,(P,T,CC) in W.items():
    B=st['taraf'][m]; print(f"{m}: nakit {B['nakit']:,.2f} {'TL' if m=='BIST' else '$'}"); lo=L.rolling(20).min()
    for h,q in B['poz'].items(): print(f"   {h} {q['adet']:.4g} adet, alış {q['alis']:.2f}, son {q['son']:.2f} ({100*(q['son']/q['alis']-1):+.1f}%)"+(f", çıkış {lo[h+'.IS'].iloc[-1]:.2f}" if m=='BIST' else ''))
