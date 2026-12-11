# Video Fabrikası 🎬

Türkçe, 3D animasyonlu, altyazılı ve ses tasarımı yapılmış **merak uyandıran bilgi videolarını**
(YouTube Shorts / Instagram Reels / TikTok, 1080×1920, ~60 sn) **otomatik ve sürekli** üreten sistem.

```
konu kuyruğu ──► Claude (senaryo JSON) ──► Türkçe seslendirme (yerel TTS)
                                                  │
              ┌───────────────────────────────────┘
              ▼
   zaman çizelgesi (sahne süreleri + kelime kelime altyazı zamanlaması)
              │
              ├──► 3D render: Three.js + headless Chromium, paralel işçiler, bloom/geçiş/grain
              │        └─► ses ipuçları (cues.json): her animasyon anı için efekt zamanı
              │
              └──► ses tasarımı: tüm efektler, ambiyans ve müzik koddan sentezlenir + ducking + -14 LUFS
                           │
                           ▼
              MP4 (H.264 + AAC) + SRT altyazı + paylaşım metni (başlık, açıklama, hashtag)
```

## Hızlı başlangıç

```bash
cd video-fabrikasi
./setup.sh                                                # python venv, npm, Chromium, TTS modelleri
.venv/bin/python factory/pipeline.py topics/yagmurda-kosmak.json   # örnek video
```

Çıktı: `output/<id>/<id>.mp4`, `<id>.srt`, `paylasim.txt`.

Hızlı önizleme (her sahneden bir kare, saniyeler sürer):

```bash
.venv/bin/python factory/pipeline.py topics/yagmurda-kosmak.json --stills
```

## Sürekli/otomatik üretim

```bash
ant auth login            # ya da: export ANTHROPIC_API_KEY=...
.venv/bin/python factory/auto.py --count 3 --every 8     # her 8 saatte 3 video, durmadan
.venv/bin/python factory/write_script.py "Kediler neden dört ayak üstüne düşer?"   # sadece senaryo
```

- **Kuyruk:** `topics/queue.txt` (satır başına bir konu). Boşalınca Claude yeni konular önerir; üretilenler `topics/done.txt`'ye yazılır.
- **GitHub Actions:** `.github/workflows/video-fabrikasi.yml` her gün bir video üretir ve "Artifacts" olarak yükler.
  Repo ayarlarına `ANTHROPIC_API_KEY` secret'ı eklemen yeterli (zamanlanmış iş varsayılan dalda çalışır).
- **Yayın kancası:** `VF_PUBLISH_CMD="python benim_yukleyicim.py"` tanımlarsan her videodan sonra
  `<komut> <mp4> <paylasim.txt>` çağrılır (YouTube Data API, TikTok Content Posting API, Instagram Graph API
  yükleyicilerini buraya bağlayabilirsin; bu platformlar kendi uygulama onayı/OAuth'larını ister).

## Senaryo formatı

Her video bir JSON dosyasıdır (`topics/*.json`). Sahne süreleri seslendirmeden otomatik hesaplanır.

```json
{
  "id": "yagmurda-kosmak-mi-yurumek-mi",
  "title": "...",
  "ambience": "rain",          // rain | air
  "music": "curious",          // curious | epic | none
  "scenes": [
    { "type": "hook", "say": "Yağmura yakalandın. Koşmalı mısın, yoksa yürümeli mi?",
      "emph": ["koşmalı", "yürümeli"],
      "params": { "title": "KOŞ MU?\nYÜRÜ MÜ?", "env": "rain", "character": "idle" } }
  ],
  "post": { "title": "...", "description": "...", "hashtags": ["#bilgi"] }
}
```

### Sahne kütüphanesi (`engine/scenes.js`)

| Tip | Ne yapar |
|---|---|
| `hook` | Harf harf dönerek gelen 3D başlık, ışık halkası, isteğe bağlı 3D karakter |
| `bigNumber` | Sayarak büyüyen 3D sayı, patlama vurgusu |
| `bars` | Sırayla yükselen 3D çubuk grafik (sıralama listeleri) |
| `versus` | İki değeri karşılaştıran 3D silindirler |
| `facts` | Sırayla uçarak gelen cam kartlar |
| `outro` | Büyük 3D cevap + yorum/takip çağrısı |
| `rainRace`, `rainPhysics`, `rainWind`, `rainGraph` | Örnek videoya özel sahneler (bölünmüş ekran yarışı, kutu-beden modeli, rüzgâr istisnası, hız-ıslanma grafiği) |

Ortamlar (`env`): `abstract`, `rain`, `city`, `space`, `mountains`, `ocean`, `desert`, `nature`.
Yeni bir sahne eklemek için `scenes.js`'e `{ scene, camera, update(t), draw(ov, t), cues }` döndüren bir fonksiyon yazıp
`SCENES`'e eklemek yeterli; `cues` listesine yazdığın efektler sesle otomatik senkronlanır.

## Ses tasarımı (`factory/sfx.py`)

Hiçbir hazır ses dosyası kullanılmaz; hepsi numpy/scipy ile sentezlenir:

- **Geçişler:** filtre taramalı gürültü "whoosh" + alt-bas düşüşü
- **Vurgular:** perde düşen sub-bas + gövde + çatırtı "impact", gerilim "riser", sayaç "tick", çubuk "pop", çan "ding" (inharmonik kısmi sesler)
- **Atmosfer:** pembe gürültü + tek tek sentezlenen damlalardan yağmur, uzak gök gürültüsü, rüzgâr, drone
- **Müzik yatağı:** detune testere pad, Karplus-Strong telli arpej, bas, kick/hi-hat, sidechain "pompa"
- **Miks:** konuşmaya göre otomatik kısma (ducking), yumuşak limiter, -14 LUFS / -1.5 dBTP

## Seslendirme

Varsayılan motor tamamen yerel çalışan Coqui TTS Türkçe modelidir (Glow-TTS + HiFiGAN, GitHub'dan indirilir).
Sayılar ve birimler okunuşa çevrilir (`1997'de` → "bin dokuz yüz doksan yedide", `%40` → "yüzde kırk").
Daha doğal bir ses istersen `factory/tts.py` içindeki `Voice.synth()` arayüzüne başka bir motor bağlanabilir.

## Dosyalar

```
engine/      index.html, main.js (render + post-processing), scenes.js, env.js (ortam/karakter/yağmur),
             overlay.js (altyazı, etiket, sayaç), core.js (3D metin, easing), render.mjs (paralel kare yakalama)
factory/     pipeline.py (uçtan uca), auto.py (sürekli döngü), write_script.py (Claude), tts.py, sfx.py, turkish.py
topics/      senaryolar (*.json), queue.txt, done.txt
assets/      Inter Display fontları (SIL OFL) ve 3D metin için Türkçe karakterli typeface JSON
```
