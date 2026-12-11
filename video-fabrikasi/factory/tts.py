"""Türkçe seslendirme. Varsayılan motor: Coqui TTS (Türkçe Glow-TTS + HiFiGAN, tamamen yerel/offline).

Başka bir motor eklemek için `Voice` sınıfına benzer `synth(text) -> np.ndarray (48 kHz)` sağlayan bir
sınıf yazıp VF_TTS ortam değişkeniyle seçmek yeterli.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

from turkish import for_tts

SR = 48000
MODELS = Path(os.environ.get('VF_TTS_MODELS', Path(__file__).resolve().parent.parent / 'models'))
GLOW_URL = 'https://github.com/coqui-ai/TTS/releases/download/v0.6.1_models/tts_models--tr--common-voice--glow-tts.zip'
HIFI_URL = 'https://github.com/coqui-ai/TTS/releases/download/v0.6.1_models/vocoder_models--tr--common-voice--hifigan.zip'


def ensure_models() -> tuple[Path, Path]:
    g = MODELS / 'tts_models--tr--common-voice--glow-tts'
    v = MODELS / 'vocoder_models--tr--common-voice--hifigan'
    for d, url in ((g, GLOW_URL), (v, HIFI_URL)):
        if not (d / 'model_file.pth').exists():
            MODELS.mkdir(parents=True, exist_ok=True)
            z = MODELS / (d.name + '.zip')
            print(f'  model indiriliyor: {d.name}')
            subprocess.run(['curl', '-sSL', '-o', str(z), url], check=True)
            subprocess.run(['unzip', '-oq', str(z), '-d', str(MODELS)], check=True)
            z.unlink()
    return g, v


class Voice:
    def __init__(self, tempo: float = 1.08, pitch: float = 1.0):
        from TTS.api import TTS  # ağır import, sadece gerektiğinde
        g, v = ensure_models()
        self.tts = TTS(model_path=str(g / 'model_file.pth'), config_path=str(g / 'config.json'),
                       vocoder_path=str(v / 'model_file.pth'), vocoder_config_path=str(v / 'config.json'), progress_bar=False)
        self.sr_in = self.tts.synthesizer.output_sample_rate
        self.tempo = tempo
        self.pitch = pitch

    def synth(self, text: str) -> np.ndarray:
        spoken = for_tts(text)
        if not spoken.endswith(('.', '?', '!')):
            spoken += '.'
        wav = np.array(self.tts.tts(spoken), dtype=np.float32)
        with tempfile.TemporaryDirectory() as td:
            a, b = Path(td) / 'a.wav', Path(td) / 'b.wav'
            sf.write(a, wav, self.sr_in)
            # tempo (perde korunur) + hafif perde + yeniden örnekleme + ses temizliği
            pf = f'asetrate={int(self.sr_in * self.pitch)},aresample={self.sr_in},' if self.pitch != 1.0 else ''
            af = (f'{pf}atempo={self.tempo / self.pitch:.4f},aresample={SR},highpass=f=70,'
                  'equalizer=f=220:t=q:w=1.2:g=2.5,equalizer=f=3200:t=q:w=1.5:g=3,equalizer=f=7500:t=q:w=2:g=-2,'
                  'acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=3')
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(a), '-af', af, '-ac', '1', str(b)], check=True)
            out, _ = sf.read(b, dtype='float32')
        return trim(out)


def trim(x: np.ndarray, thr_db: float = -42, pad: float = 0.03) -> np.ndarray:
    """Baştaki/sondaki sessizliği kırp."""
    win = int(0.01 * SR)
    if len(x) < win * 3:
        return x
    frames = len(x) // win
    rms = np.sqrt(np.mean(x[: frames * win].reshape(frames, win) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms / (np.max(rms) + 1e-9))
    idx = np.where(db > thr_db)[0]
    if not len(idx):
        return x
    a = max(0, idx[0] * win - int(pad * SR))
    b = min(len(x), (idx[-1] + 1) * win + int(pad * SR))
    return x[a:b]


def speech_regions(x: np.ndarray, thr_db: float = -30) -> list[tuple[float, float]]:
    """Konuşma bölgeleri (sn) — kelime zamanlamasını sessizliklere hizalamak için."""
    win = int(0.01 * SR)
    frames = len(x) // win
    if frames == 0:
        return [(0, len(x) / SR)]
    rms = np.sqrt(np.mean(x[: frames * win].reshape(frames, win) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms / (np.max(rms) + 1e-9))
    on = db > thr_db
    regs, start, silent = [], None, 0
    for i, v in enumerate(on):
        if v:
            if start is None:
                start = i
            silent = 0
        elif start is not None:
            silent += 1
            if silent >= 12:  # >=120 ms sessizlik = duraklama
                regs.append((start * 0.01, (i - silent + 1) * 0.01)); start = None
    if start is not None:
        regs.append((start * 0.01, frames * 0.01))
    return regs or [(0, len(x) / SR)]
