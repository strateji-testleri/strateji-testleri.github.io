"""Sürekli üretim döngüsü: kuyruktan konu al -> Claude ile senaryo yaz -> videoyu üret -> sıradakine geç.

Örnekler:
    python factory/auto.py --count 1                 # kuyruktaki ilk konudan 1 video
    python factory/auto.py --count 3 --every 6       # her 6 saatte bir 3'er video, durmadan
    python factory/auto.py --spec topics/x.json      # hazır senaryodan üret (API gerekmez)

Kuyruk: topics/queue.txt (satır başına bir konu). Boşalırsa Claude yeni konular önerir.
Yayın kancası: VF_PUBLISH_CMD tanımlıysa her videodan sonra `$VF_PUBLISH_CMD <mp4> <paylasim.txt>` çalıştırılır.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from pipeline import build, log  # noqa: E402

QUEUE = ROOT / 'topics' / 'queue.txt'
DONE = ROOT / 'topics' / 'done.txt'


def read_lines(p: Path) -> list[str]:
    return [ln.strip() for ln in p.read_text(encoding='utf-8').splitlines() if ln.strip()] if p.exists() else []


def next_topic() -> str:
    q = read_lines(QUEUE)
    if not q:
        from write_script import suggest_topics
        log('kuyruk boş: Claude yeni konular öneriyor')
        q = suggest_topics(10, read_lines(DONE))
    topic, rest = q[0], q[1:]
    QUEUE.write_text('\n'.join(rest) + ('\n' if rest else ''), encoding='utf-8')
    return topic


def produce_one(args, voice=None) -> Path:
    if args.spec:
        spec = Path(args.spec)
        topic = spec.stem
    else:
        from write_script import write_script
        topic = next_topic()
        log(f'konu: {topic} -> senaryo yazılıyor')
        spec = write_script(topic)
    final = build(spec, Path(args.out), args.workers, args.fps, voice=voice)
    with DONE.open('a', encoding='utf-8') as f:
        f.write(topic + '\n')
    cmd = os.environ.get('VF_PUBLISH_CMD')
    if cmd:
        subprocess.run([*cmd.split(), str(final), str(final.parent / 'paylasim.txt')], check=False)
    return final


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--count', type=int, default=1, help='her turda üretilecek video sayısı')
    ap.add_argument('--every', type=float, default=0, help='saat cinsinden tur aralığı; 0 = tek tur')
    ap.add_argument('--spec', help='hazır senaryo JSON (Claude çağrılmaz)')
    ap.add_argument('--out', default=str(ROOT / 'output'))
    ap.add_argument('--workers', type=int, default=os.cpu_count() or 4)
    ap.add_argument('--fps', type=int, default=30)
    args = ap.parse_args()
    from tts import Voice
    voice = Voice()  # model bir kez yüklenir
    while True:
        for i in range(args.count):
            try:
                produce_one(args, voice)
            except Exception as e:  # bir video bozulsa da döngü sürsün
                log(f'HATA: {e!r}')
            if args.spec:
                break
        if args.every <= 0:
            break
        log(f'{args.every} saat bekleniyor')
        time.sleep(args.every * 3600)


if __name__ == '__main__':
    main()
