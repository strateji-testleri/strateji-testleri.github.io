"""Güncel brüt takas listesini gcmyatirim.com.tr'den okur, brut_takas.csv'yi günceller.
Sitedeki başlangıç tarihi ilk tedbirin tarihidir; yeni görülen hissede başlangıç olarak bugün yazılır."""
import os, re, html, sys, urllib.request, pandas as pd
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'brut_takas.csv'); U='https://www.gcmyatirim.com.tr/borsa/tedbir-kapsamindaki-pay-senetleri'
try: s=urllib.request.urlopen(urllib.request.Request(U,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read().decode('utf-8','replace')
except Exception as e: sys.exit(f'BRÜT TAKAS LİSTESİ OKUNAMADI ({e}); eski liste geçerli.')
tb=re.search(r'<table.*?</table>',s,re.S); R=[[re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',c))).strip() for c in re.findall(r'<t[hd].*?</t[hd]>',r,re.S)] for r in re.findall(r'<tr.*?</tr>',tb.group(0) if tb else '',re.S)]
if len(R)<5 or 'BRÜT TAKAS' not in R[0]: sys.exit('BRÜT TAKAS LİSTESİ OKUNAMADI (sayfa yapısı değişmiş); eski liste geçerli.')
j,b=R[0].index('BRÜT TAKAS'),R[0].index('BİTİŞ TARİHİ'); bugun=str(pd.Timestamp.now(tz='Europe/Istanbul').date()); d=pd.read_csv(P,dtype=str); yeni=[]; uz=[]; akt=set()
for r in R[1:]:
    if len(r)<=j or not r[j] or not re.fullmatch(r'[A-Z0-9]{3,6}',r[0]): continue
    try: son=str(pd.to_datetime(r[b],format='%d.%m.%Y').date())
    except ValueError: continue
    if son<bugun: continue
    akt.add(r[0]); m=(d.hisse==r[0])&(d.baslangic<=bugun)&(d.bitis>=bugun)
    if m.any():
        if d.loc[m,'bitis'].max()!=son: uz.append(r[0]); d.loc[m,'bitis']=son
    else: d.loc[len(d)]=[r[0],bugun,son,'GCM']; yeni.append(r[0])
d.to_csv(P,index=False); print(f'{bugun} brüt takasta {len(akt)} hisse (sitedeki toplam tedbirli {len(R)-1}): '+' '.join(sorted(akt))); print('yeni:',' '.join(yeni) or '-','| bitişi güncellenen:',' '.join(uz) or '-','| bizde olup sitede olmayan:',' '.join(sorted(set(d.hisse[(d.baslangic<=bugun)&(d.bitis>=bugun)])-akt)) or '-')
if len(sys.argv)>1: T={r[0]:r for r in R[1:]}; [print(h,dict(zip(R[0][1:],T[h][1:])) if h in T else 'tedbir listesinde yok') for h in sys.argv[1:]]
