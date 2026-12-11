#!/usr/bin/env bash
# Video Fabrikası kurulumu (Linux / macOS). Gerekli: python3.10+, node 18+, ffmpeg.
set -euo pipefail
cd "$(dirname "$0")"
command -v ffmpeg >/dev/null || { echo "ffmpeg gerekli (apt install ffmpeg / brew install ffmpeg)"; exit 1; }
python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt
npm install --silent
if [ -n "${CI:-}" ]; then npx playwright install --with-deps chromium; else npx playwright install chromium || true; fi
.venv/bin/python -c "import sys; sys.path.insert(0,'factory'); from tts import ensure_models; ensure_models()"
echo "Kurulum tamam. Deneme: .venv/bin/python factory/pipeline.py topics/yagmurda-kosmak.json"
