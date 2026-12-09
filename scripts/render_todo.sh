#!/usr/bin/env bash
# Ejecuta pruebas, render v1.1.0 y verificación del MP4 en Skynet.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
python_render=/home/rixuko/venvs/reoxlab-render/bin/python
"$python_render" -m pytest -q tests/test_modelo.py tests/test_render.py
"$python_render" render/video_pygame.py "$@"
"$python_render" -m pytest -q tests/test_videos.py
