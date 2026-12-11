"""Bir konudan, render hattının anladığı senaryo JSON'unu Claude ile yazar.

Kullanım:
    python factory/write_script.py "Türkiye'nin en yüksek 10 dağı"  -> topics/<id>.json
Kimlik bilgisi: `ant auth login` ya da ANTHROPIC_API_KEY ortam değişkeni.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parent.parent
MODEL = 'claude-opus-5-5'
FALLBACK_BETA = ['server-side-fallback-2026-07-01']

SYSTEM = """Sen Türkçe kısa video (YouTube Shorts / Instagram Reels / TikTok) senaristisin. Merak uyandıran, \
doğru ve kaynağı sağlam bilgi videoları yazarsın. Çıktın doğrudan bir 3D render motoruna girer; sadece istenen JSON'u üret.

İzlenme kuralları:
- İlk 2 saniyede güçlü bir merak kancası (soru, şaşırtıcı iddia ya da "bunu bilmiyordun" anı).
- Kısa, konuşma dilinde cümleler; her sahne 1-2 cümle. Toplam seslendirme 130-155 kelime (~60 sn).
- Bilgiyi bir gerilim eğrisiyle ver: kanca -> beklenti -> açıklama -> sürpriz/istisna -> net cevap -> yorum sorusu.
- Yalnızca doğrulanabilir bilgiler. Emin olmadığın sayıyı "yaklaşık" diye ver ya da hiç verme.
- Seslendirme metninde (say) emoji, kısaltma, parantez kullanma. Sayıları rakamla yazabilirsin (motor okur).

Kullanabileceğin sahne tipleri ve parametreleri (params):
- hook: {"title": "2-3 kısa satır, \\n ile, BÜYÜK HARF", "env": ORTAM, "character": "idle"|"walk"|"run"|null, "subtitle": "opsiyonel kısa"}
- bigNumber: {"value": sayı, "prefix": "%"|"", "suffix": " m"|"" , "decimals": 0, "label": "kısa açıklama", "env": ORTAM, "header": "opsiyonel"}
- bars: {"items": [{"label": "kısa", "value": sayı, "display": "5.137 m"}], "header": "BAŞLIK", "env": ORTAM}  (en fazla 7 öğe, sıralı)
- versus: {"left": {"label": "...", "value": sayı, "display": "%{v}"}, "right": {...}, "header": "...", "env": ORTAM}
- facts: {"items": ["en fazla 4 kısa madde, her biri <= 28 karakter"], "header": "...", "env": ORTAM}
- outro: {"title": "1-2 kelimelik net cevap/kapanış, BÜYÜK HARF", "cta": "yorum sorusu", "follow": "Daha fazlası için takip et", "env": ORTAM, "character": null}
ORTAM: "abstract" | "rain" | "city" | "space" | "mountains" | "ocean" | "desert" | "nature".
İlk sahne hook, son sahne outro olmalı. Toplam 6-9 sahne.
Her sahnede "emph": seslendirmede vurgulanacak 1-3 kelime (say içinde birebir geçen, küçük harf).
"header" ve "title" alanlarında Türkçe büyük harf (İ, Ş, Ğ, Ü, Ö, Ç) kullan.

JSON şeması:
{
  "id": "kebab-case-ascii-kimlik",
  "title": "video başlığı",
  "ambience": "rain" | "air",
  "music": "curious" | "epic",
  "scenes": [{"type": "...", "say": "seslendirme", "emph": ["..."], "params": {...}}],
  "post": {"title": "platform başlığı (emoji olabilir)", "description": "1-2 cümle", "hashtags": ["#..."]}
}"""

SCENE_TYPES = {'hook', 'bigNumber', 'bars', 'versus', 'facts', 'outro'}


def validate(spec: dict) -> list[str]:
    errs = []
    for k in ('id', 'title', 'scenes', 'post'):
        if k not in spec:
            errs.append(f'eksik alan: {k}')
    sc = spec.get('scenes', [])
    if not 5 <= len(sc) <= 10:
        errs.append('sahne sayısı 5-10 olmalı')
    for i, s in enumerate(sc):
        if s.get('type') not in SCENE_TYPES:
            errs.append(f'sahne {i}: bilinmeyen tip {s.get("type")}')
        if not s.get('say'):
            errs.append(f'sahne {i}: say boş')
    if sc and sc[0].get('type') != 'hook':
        errs.append('ilk sahne hook olmalı')
    if sc and sc[-1].get('type') != 'outro':
        errs.append('son sahne outro olmalı')
    words = sum(len(s.get('say', '').split()) for s in sc)
    if not 100 <= words <= 185:
        errs.append(f'toplam kelime {words}; 130-155 arası olmalı')
    return errs


def extract_json(text: str) -> dict:
    m = re.search(r'\{.*\}', text, re.S)
    if not m:
        raise ValueError('JSON bulunamadı')
    return json.loads(m.group(0))


def write_script(topic: str, out_dir: Path = ROOT / 'topics') -> Path:
    client = anthropic.Anthropic()
    messages = [{'role': 'user', 'content': f'Konu: {topic}\n\nBu konu için senaryo JSON\'unu yaz. Sadece JSON döndür.'}]
    for attempt in range(3):
        with client.beta.messages.stream(
            model=MODEL, max_tokens=16000, system=SYSTEM, messages=messages,
            thinking={'type': 'adaptive'}, output_config={'effort': 'high'},
            betas=FALLBACK_BETA, fallbacks='default',  # güvenlik reddinde sunucu tarafı yedek model
        ) as stream:
            msg = stream.get_final_message()
        if msg.stop_reason == 'refusal':
            raise RuntimeError(f'Model konuyu reddetti: {topic}')
        text = next((b.text for b in msg.content if b.type == 'text'), '')
        try:
            spec = extract_json(text)
            errs = validate(spec)
        except (ValueError, json.JSONDecodeError) as e:
            spec, errs = None, [f'geçersiz JSON: {e}']
        if not errs:
            spec['id'] = re.sub(r'[^a-z0-9-]', '', spec['id'].lower())[:60] or 'video'
            out_dir.mkdir(parents=True, exist_ok=True)
            path = out_dir / f'{spec["id"]}.json'
            path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding='utf-8')
            return path
        print(f'  deneme {attempt + 1}: düzeltme isteniyor -> {errs}', file=sys.stderr)
        messages += [{'role': 'assistant', 'content': msg.content},
                     {'role': 'user', 'content': 'Şu sorunları düzelt ve JSON\'un tamamını tekrar ver:\n- ' + '\n- '.join(errs)}]
    raise RuntimeError('Geçerli senaryo üretilemedi')


def suggest_topics(n: int, done: list[str]) -> list[str]:
    """Kuyruk boşalınca yeni viral konu önerileri üretir."""
    client = anthropic.Anthropic()
    prompt = (f'Türkçe Shorts/Reels/TikTok için {n} yeni merak uyandıran bilgi videosu konusu öner. '
              'Bilim, coğrafya, tarih, insan vücudu, uzay, günlük hayatın fiziği gibi alanlardan; başlıklar soru ya da '
              '"en ..." listesi biçiminde, kısa ve tıklatan olsun. Şunları tekrar etme:\n'
              + '\n'.join(done[-200:]) + '\n\nHer satıra bir konu yaz, numara ya da başka metin ekleme.')
    msg = client.beta.messages.create(model=MODEL, max_tokens=4000, messages=[{'role': 'user', 'content': prompt}],
                                      output_config={'effort': 'low'}, betas=FALLBACK_BETA, fallbacks='default')
    text = next((b.text for b in msg.content if b.type == 'text'), '')
    return [ln.strip(' -•\t') for ln in text.splitlines() if ln.strip()][:n]


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('topic')
    a = ap.parse_args()
    print(write_script(a.topic))
