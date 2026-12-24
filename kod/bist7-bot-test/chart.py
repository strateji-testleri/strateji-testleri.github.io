import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
BG='#111216'; INK='#ededed'; MUT='#8a8a8a'; GRN='#3dbf8f'; RED='#e5534b'; GOLD='#f2b84b'; GRY='#5a5b62'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':INK,'font.size':13})
rows=[('MAG-7 V2','bugünkü Mag-7 listesi',66.6,-27.8,GOLD),
      ('MAG-7 V2 kuralları','2014 başının en büyük 7 hissesi',22.8,-27.2,GRN),
      ('MAG-10','bugünkü liste',53.3,-48.4,GOLD),
      ('MAG-10 kuralları','2014 başının en büyük 10 hissesi',19.8,-29.0,GRN),
      ('QQQ al-tut','kıyas',18.0,-35.1,GRY),
      ('BIST-7 V2 (TL)','bugünkü 7 hisse',35.3,-45.2,RED),
      ('Aynı 7 BIST hissesi al-tut (TL)','kıyas',42.4,-31.8,GRY),
      ('TL altın al-tut','kıyas',39.6,-34.4,GRY)]
fig=plt.figure(figsize=(16,9),dpi=100,facecolor=BG)
fig.text(.05,.915,'Bugünün kazananlarıyla +%67, o günün listesiyle +%23',fontsize=28,weight='bold')
fig.text(.05,.873,'Yıllık getiri ve en büyük düşüş · 2014–2026 · maliyet dahil · sinyal 1 gün gecikmeli',fontsize=16,color=MUT)
fig.text(.05,.03,'Yatırım tavsiyesi değildir',fontsize=12,color=MUT); fig.text(.95,.03,'@tolgaa_demirtas · Strateji Testleri',fontsize=15,color=MUT,ha='right')
ax=fig.add_axes([.36,.1,.56,.72],facecolor=BG); n=len(rows)
tf=matplotlib.transforms.blended_transform_factory(fig.transFigure,ax.transData)
for i,(a,b,v,dd,c) in enumerate(rows):
    y=n-1-i; ax.barh(y,v,height=.6,color=c)
    ax.text(v+.8,y,f"+%{v:.1f}/yıl".replace('.',',')+f"   düşüş −%{abs(dd):.0f}",va='center',fontsize=14,weight='bold' if c!=GRY else 'normal')
    ax.text(.345,y+.14,a,ha='right',va='center',fontsize=15,transform=tf); ax.text(.345,y-.22,b,ha='right',va='center',fontsize=12,color=MUT,transform=tf)
ax.axhline(2.5,color='#2a2b30',lw=1.5)
ax.set_xlim(0,95); ax.set_ylim(-.6,n-.4)
for s in ax.spines.values(): s.set_visible(False)
ax.set_xticks([]); ax.set_yticks([])
fig.savefig('/home/user/strateji-testleri.github.io/img/18_botlar.png',facecolor=BG)
