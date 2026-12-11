"""Senaryo (JSON) -> seslendirme -> zaman çizelgesi -> 3D render -> ses tasarımı/miks -> MP4 + SRT + paylaşım metni.

Kullanım:
    python factory/pipeline.py topics/yagmurda-kosmak.json [--workers 4] [--fps 30] [--stills]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
import zlib
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import sfx  # noqa: E402
from turkish import hece, tr_lower  # noqa: E402
from tts import SR, Voice, speech_regions  # noqa: E402

SENT_GAP = 0.16   # cümleler arası boşluk
LEAD = 0.28       # sahne başında konuşmadan önceki pay
TAIL = 0.42       # sahne sonunda konuşmadan sonraki pay


def log(msg):
    print(f'[{time.strftime("%H:%M:%S")}] {msg}', flush=True)


def split_sentences(text: str) -> list[str]:
    parts = re.split(r'(?<=[.!?…])\s+', text.strip())
    return [p for p in parts if p.strip()]


# ------------------------------------------------------------------ kelime zamanlaması
def word_timings(sentence: str, wav: np.ndarray, offset: float, emph: set[str]) -> list[dict]:
    """Kelimeleri hece ağırlığına göre, cümledeki duraklamalara (virgül vb.) hizalayarak zamanla."""
    words = sentence.split()
    # ifadelere böl (noktalama ile biten kelimede ifade biter)
    phrases, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r'[,;:.!?…]$', w):
            phrases.append(cur); cur = []
    if cur:
        phrases.append(cur)
    regs = speech_regions(wav)
    total = len(wav) / SR
    if len(regs) != len(phrases):
        # bölge sayısı uymuyorsa: tüm konuşmayı tek blok say, ifadeler arası doğal duraklama ekle
        a, b = regs[0][0], regs[-1][1]
        weights = [sum(hece(w) + 0.35 for w in ph) for ph in phrases]
        gaps = 0.18 * (len(phrases) - 1)
        avail = max(0.1, b - a - gaps)
        tot_w = sum(weights)
        regs, t = [], a
        for wgt in weights:
            d = avail * wgt / tot_w
            regs.append((t, t + d)); t += d + 0.18
    out = []
    for ph, (ra, rb) in zip(phrases, regs):
        ws = [hece(w) + 0.35 for w in ph]
        tw = sum(ws)
        t = ra
        for w, wt in zip(ph, ws):
            d = (rb - ra) * wt / tw
            clean = tr_lower(re.sub(r'[^\wçğıöşüÇĞİÖŞÜ%]', '', w))
            out.append({'w': w, 'start': round(offset + t, 3), 'end': round(offset + t + d, 3),
                        'emph': clean in emph})
            t += d
    return out


def chunk_captions(words: list[dict], max_words: int = 3, max_chars: int = 18) -> list[dict]:
    caps, cur = [], []
    for w in words:
        cur.append(w)
        chars = sum(len(x['w']) for x in cur) + len(cur) - 1
        if len(cur) >= max_words or chars >= max_chars or re.search(r'[,;:.!?…]$', w['w']):
            caps.append(cur); cur = []
    if cur:
        caps.append(cur)
    res = []
    for c in caps:
        res.append({'start': c[0]['start'], 'end': c[-1]['end'], 'text': ' '.join(x['w'] for x in c), 'words': c})
    # boşlukları kapat: altyazı bir sonrakine kadar ekranda kalsın (en fazla 0.4 sn)
    for a, b in zip(res, res[1:]):
        a['end'] = min(b['start'], a['end'] + 0.4)
    return res


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'


# ------------------------------------------------------------------ ses miksi
def place(track: np.ndarray, clip: np.ndarray, t: float, gain_db: float = 0.0):
    i = int(round(t * SR))
    if i < 0:
        clip = clip[-i:]; i = 0
    if i >= len(track) or len(clip) == 0:
        return
    n = min(len(clip), len(track) - i)
    track[i: i + n] += clip[:n] * (10 ** (gain_db / 20))


def envelope(x: np.ndarray, attack=0.02, release=0.35) -> np.ndarray:
    win = int(0.01 * SR)
    frames = int(np.ceil(len(x) / win))
    pad = np.pad(np.abs(x), (0, frames * win - len(x)))
    lvl = pad.reshape(frames, win).max(axis=1)
    out = np.zeros(frames)
    a, r = np.exp(-0.01 / attack), np.exp(-0.01 / release)
    v = 0.0
    for i, l in enumerate(lvl):
        v = a * v + (1 - a) * l if l > v else r * v + (1 - r) * l
        out[i] = v
    return np.repeat(out, win)[: len(x)]


def mix_audio(spec: dict, duration: float, voice: np.ndarray, cues: list[dict], out_wav: Path):
    n = int(duration * SR)
    music = np.zeros(n); amb = np.zeros(n); fx = np.zeros(n)
    # müzik yatağı
    mood = spec.get('music', 'curious')
    if mood != 'none':
        m = sfx.music_bed(duration, bpm=spec.get('bpm', 96), seed=zlib.crc32(spec['id'].encode()) % 1000, mood=mood)
        place(music, m, 0.0)
    # ambiyans
    ambience = spec.get('ambience', 'air')
    a = sfx.rain_ambience(duration) if ambience == 'rain' else sfx.air_ambience(duration)
    place(amb, a, 0.0)
    # efektler
    for i, c in enumerate(cues):
        f = sfx.EFFECTS.get(c['type'])
        if not f:
            continue
        clip = f(c, 100 + i)
        t = c['t'] + sfx.ALIGN.get(c['type'], 0.0)
        place(fx, clip, t, sfx.GAIN_DB.get(c['type'], -12) + c.get('gain', 0))
    # yan zincir (ducking): konuşma varken müzik ve ambiyans kısılır
    env = envelope(voice)
    env = env / (env.max() + 1e-9)
    duck = 1 - 0.62 * np.clip(env * 2.2, 0, 1)
    duck_amb = 1 - 0.4 * np.clip(env * 2.2, 0, 1)
    master = (voice * 1.0
              + music * 10 ** (-17 / 20) * duck
              + amb * 10 ** ((-19 if ambience == 'rain' else -24) / 20) * duck_amb
              + fx * 0.9)
    master = np.tanh(master * 1.1) / 1.1  # yumuşak limiter
    raw = out_wav.with_suffix('.raw.wav')
    sf.write(raw, master.astype(np.float32), SR)
    # yayın standardı ses yüksekliği (-14 LUFS, TikTok/YouTube/IG)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-af',
                    'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', str(SR), '-ac', '2', str(out_wav)], check=True)
    raw.unlink()


# ------------------------------------------------------------------ ana akış
def build(spec_path: Path, out_root: Path, workers: int, fps: int, stills: bool = False, voice: Voice | None = None) -> Path:
    spec = json.loads(spec_path.read_text(encoding='utf-8'))
    out = out_root / spec['id']
    out.mkdir(parents=True, exist_ok=True)
    log(f'▶ {spec["title"]}  ->  {out}')

    # 1) seslendirme
    log('1/5 seslendirme')
    cache = out / 'tts_cache'
    cache.mkdir(exist_ok=True)

    def synth_cached(s: str) -> np.ndarray:
        nonlocal voice
        f = cache / f'{zlib.crc32((s + str(spec.get("tempo", 1.08))).encode()):08x}.wav'
        if f.exists():
            return sf.read(f, dtype='float32')[0]
        voice = voice or Voice(tempo=spec.get('tempo', 1.08))
        w = voice.synth(s)
        sf.write(f, w, SR)
        return w

    scene_audio = []
    for sc in spec['scenes']:
        clips = [(s, synth_cached(s)) for s in split_sentences(sc['say'])]
        scene_audio.append(clips)

    # 2) zaman çizelgesi
    log('2/5 zaman çizelgesi')
    t = 0.0
    tl_scenes, all_words = [], []
    voice_track_parts = []
    for i, (sc, clips) in enumerate(zip(spec['scenes'], scene_audio)):
        lead = sc.get('lead', LEAD if i else 0.12)
        vt = t + lead
        emph = {tr_lower(e) for e in sc.get('emph', [])}
        for s, wav in clips:
            all_words += word_timings(s, wav, vt, emph)
            voice_track_parts.append((vt, wav))
            vt += len(wav) / SR + SENT_GAP
        voice_end = vt - SENT_GAP
        dur = max(sc.get('minDur', 0), voice_end - t + sc.get('tail', TAIL))
        tl_scenes.append({'type': sc['type'], 'start': round(t, 3), 'end': round(t + dur, 3), 'params': sc.get('params', {})})
        t += dur
    duration = round(t + 0.2, 3)
    tl_scenes[-1]['end'] = duration
    captions = chunk_captions(all_words)
    timeline = {'width': spec.get('width', 1080), 'height': spec.get('height', 1920), 'fps': fps, 'duration': duration,
                'brand': spec.get('brand'), 'bloom': spec.get('bloom', 0.55), 'scenes': tl_scenes, 'captions': captions}
    (out / 'timeline.json').write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding='utf-8')
    log(f'   süre {duration:.1f} sn, {len(tl_scenes)} sahne, {len(captions)} altyazı parçası')

    voice_track = np.zeros(int(duration * SR))
    for vt, wav in voice_track_parts:
        place(voice_track, wav, vt)

    if stills:
        times = ','.join(f'{(s["start"] + s["end"]) / 2:.2f}' for s in tl_scenes)
        subprocess.run(['node', str(ROOT / 'engine/render.mjs'), str(out / 'timeline.json'), str(out / 'stills'), '--stills', times], check=True)
        return out / 'stills'

    # 3) 3D render
    log('3/5 3D render (Three.js, headless Chromium)')
    subprocess.run(['node', str(ROOT / 'engine/render.mjs'), str(out / 'timeline.json'), str(out), '--workers', str(workers)], check=True)
    cues = json.loads((out / 'cues.json').read_text())

    # 4) ses tasarımı + miks
    log(f'4/5 ses tasarımı ({len(cues)} efekt ipucu) + miks')
    mix_audio(spec, duration, voice_track, cues, out / 'mix.wav')
    sf.write(out / 'voice.wav', voice_track.astype(np.float32), SR)

    # 5) birleştir + altyazı dosyası + paylaşım metni
    log('5/5 birleştirme')
    final = out / f'{spec["id"]}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(out / 'video_silent.mp4'), '-i', str(out / 'mix.wav'),
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                    '-movflags', '+faststart', str(final)], check=True)
    srt = []
    for k, c in enumerate(captions, 1):
        srt.append(f'{k}\n{srt_time(c["start"])} --> {srt_time(c["end"])}\n{c["text"]}\n')
    (out / f'{spec["id"]}.srt').write_text('\n'.join(srt), encoding='utf-8')
    post = spec.get('post', {})
    (out / 'paylasim.txt').write_text(
        f'{post.get("title", spec["title"])}\n\n{post.get("description", "")}\n\n{" ".join(post.get("hashtags", []))}\n',
        encoding='utf-8')
    (out / 'video_silent.mp4').unlink(missing_ok=True)
    log(f'✔ hazır: {final}')
    return final


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec', type=Path)
    ap.add_argument('--out', type=Path, default=ROOT / 'output')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--stills', action='store_true', help='sadece her sahneden bir önizleme karesi üret')
    a = ap.parse_args()
    build(a.spec, a.out, a.workers, a.fps, a.stills)


if __name__ == '__main__':
    main()
