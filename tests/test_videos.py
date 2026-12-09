"""Verifica el contenedor, los fotogramas y la pista del MP4 final v1.1.0."""

import json
import subprocess
from fractions import Fraction

from render.video_pygame import ESCENAS_3D, FPS, TOTAL, VIDEO, ruta_3d


def test_secuencias_generadas():
    """Comprueba la presencia de cada PNG utilizado en el vídeo v1.1.0. Devuelve None."""
    for modo, (cantidad, _, _) in ESCENAS_3D.items():
        for indice in range(cantidad):
            ruta = ruta_3d(modo, indice)
            assert ruta.is_file() and ruta.stat().st_size > 0


def test_video_final():
    """Comprueba metadatos del MP4 v1.1.0 mediante FFprobe. Devuelve None."""
    assert VIDEO.is_file(), f"Falta el vídeo final en {VIDEO}"
    salida = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json",
        str(VIDEO),
    ])
    datos = json.loads(salida)
    video, = [s for s in datos["streams"] if s["codec_type"] == "video"]
    audio, = [s for s in datos["streams"] if s["codec_type"] == "audio"]
    duracion = float(datos["format"]["duration"])
    assert abs(duracion - TOTAL) <= 0.08
    assert (video["width"], video["height"]) == (1080, 1920)
    assert Fraction(video["avg_frame_rate"]) == Fraction(video["r_frame_rate"]) == FPS
    assert int(video["nb_frames"]) == TOTAL * FPS
    assert video["codec_name"] == "h264"
    assert audio["codec_name"] == "aac" and float(audio["duration"]) >= TOTAL - 0.1
