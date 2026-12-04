#!/usr/bin/env bash
# Ejecuta pruebas, render y verificación del MP4 en Magi.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
python_render=/home/rixuko/venvs/wifi-es-luz/bin/python
nice -n 19 "$python_render" -m pytest -q tests/test_modelo.py tests/test_render.py
nice -n 19 "$python_render" render/video_pygame.py
nice -n 19 "$python_render" -m pytest -q tests/test_videos.py
