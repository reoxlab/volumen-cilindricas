"""Pruebas de geometría, esqueleto maestro v1.1.0, audio CC0 y composición."""

import ast
import wave

import numpy as np
import pygame
import pytest
from matplotlib.figure import Figure

from render import geometria as G
from render import video_pygame as V


@pytest.fixture(scope="module", autouse=True)
def _pygame_init():
    """Inicializa pygame una sola vez para todas las pruebas del módulo."""
    pygame.display.init()
    pygame.font.init()
    pygame.display.set_mode((1, 1))
    yield
    pygame.quit()


def _superficie_rgb(t_s, monkeypatch=None):
    """Dibuja el fotograma en t_s y devuelve arreglo (ALTO, ANCHO, 3) uint8."""
    idx = min(V.TOTAL * V.FPS - 1, max(0, int(round(t_s * V.FPS))))
    surf = V.fotograma(*V.estado(idx))
    return np.transpose(pygame.surfarray.array3d(surf), (1, 0, 2)).copy()


@pytest.mark.parametrize("modo,tam", [
    ("gancho", (1000, 980)),
    ("particion", (1000, 980)),
    ("celda", (1000, 880)),
    ("ejemplo", (1000, 780)),
])
def test_imagen_3d(tmp_path, modo, tam):
    """Genera un PNG temporal de modo y comprueba tamaño y trazos. Devuelve None."""
    ruta = tmp_path / f"{modo}.png"
    G.imagen_3d(ruta, modo, -55.0, tam=tam)
    imagen = pygame.image.load(ruta)
    assert imagen.get_size() == tam
    assert pygame.transform.average_color(imagen) != pygame.Color(G.FONDO)


def test_imagen_arcos(tmp_path):
    """Genera el diagrama 2D de comparación de arcos y verifica dimensiones."""
    ruta = tmp_path / "arcos.png"
    G.imagen_arcos(ruta, r_estrella=1.5, tam=(1000, 960))
    imagen = pygame.image.load(ruta)
    assert imagen.get_size() == (1000, 960)
    assert pygame.transform.average_color(imagen) != pygame.Color(G.FONDO)


@pytest.mark.parametrize("modo, rotulos", [
    ("cuna", (r"$x$", r"$y$", r"$z$", r"$a$", r"$b$", r"$\alpha$", r"$\beta$", r"$c$", r"$d$")),
    ("gancho", (r"$x$", r"$y$", r"$z$", r"$r^*\Delta\theta$")),
    ("particion", (r"$(r^*,\theta^*,z^*)$",)),
    ("celda", (r"$\Delta r$", r"$r^*\Delta\theta$", r"$\Delta z$")),
])
def test_rotulos_3d(modo, rotulos):
    """Comprueba que se añaden los rótulos de modo al panel 3D. Devuelve None."""
    ax = Figure().add_subplot(projection="3d")
    if modo == "celda":
        G.celda(ax)
    else:
        G.cuna(ax, modo)
    assert set(rotulos) <= {t.get_text() for t in ax.texts}


def test_duracion_total_exacta_45s():
    """El vídeo dura exactamente 45,0 s y la tarjeta final dura 3,0 s."""
    assert sum(V.DURACIONES.values()) == pytest.approx(45.0, abs=1e-9)
    assert V.DURACIONES["cierre"] == pytest.approx(3.0, abs=1e-9)
    assert V.TOTAL == 45


def test_primer_fotograma_movimiento_logo_y_pastilla(monkeypatch):
    """Verifica t=0 en movimiento, logo v2 en cabecera, pastilla arriba y pie limpio."""
    def panel_falso(modo, indice):
        """Devuelve panel sintético que cambia con indice para probar movimiento."""
        surf = pygame.Surface((1000, 980))
        surf.fill(V._color(G.FONDO))
        pygame.draw.circle(surf, V._color(G.DORADO), (300 + indice * 5, 450), 90)
        return surf

    monkeypatch.setattr(V, "panel_3d", panel_falso)
    f0 = _superficie_rgb(0.0)
    f1 = _superficie_rgb(0.4)
    bg = np.array(V._color(G.FONDO), dtype=np.uint8)

    # Desde t=0 hay movimiento en la zona de simulación (no portada estática).
    assert np.any(f0[355:1335, 40:1040] != f1[355:1335, 40:1040])
    # Logo v2 presente en cabecera (y=48..116, x=56..124).
    assert np.any(f0[48:116, 56:124] != bg)
    # Pastilla bajo la cabecera (y=134..184, x=56..400), dentro de y ≈ 130–200.
    assert np.any(f0[134:184, 56:400] != bg)
    # Pie libre de pastillas y créditos (zona segura inferior y >= 1750).
    assert np.all(f0[1750:, :] == bg)


def test_nucleo_tecnico_codigo_real(monkeypatch):
    """Verifica 1–6 líneas reales de modelo.py fijas sobre simulación móvil."""
    codigo_fuente = V.RUTA_MODELO.read_text(encoding="utf-8")
    filas = V.lineas_codigo()
    assert 1 <= len(filas) <= 6
    for fila in filas:
        linea = "".join(fragmento for fragmento, _ in fila)
        assert linea in codigo_fuente

    def panel_falso(modo, indice):
        """Devuelve panel sintético móvil para la escena del núcleo técnico."""
        surf = pygame.Surface((1000, 1020))
        surf.fill(V._color(G.FONDO))
        pygame.draw.rect(surf, V._color(G.AZUL), (150 + indice * 6, 60, 260, 880))
        return surf

    monkeypatch.setattr(V, "panel_3d", panel_falso)
    f20 = _superficie_rgb(20.5)
    f22 = _superficie_rgb(22.5)
    # La simulación detrás se mueve arriba y abajo de la tarjeta.
    assert np.any(f20[355:620, 40:1040] != f22[355:620, 40:1040])
    # El interior de la tarjeta de código permanece fijo.
    diff_max = np.abs(
        f20[740:1090, 70:1010].astype(int) - f22[740:1090, 70:1010].astype(int)
    ).max(axis=2)
    assert np.mean(diff_max <= 15) > 0.99


def test_tarjeta_final_solo_ultimos_3s():
    """La tarjeta final vino #80001E aparece solo en 42–45 s y sin créditos."""
    bg = np.array(V._color(G.FONDO), dtype=np.uint8)
    vino = np.array(V._color(V.VINO), dtype=np.uint8)
    dorado = np.array(V._color(G.DORADO), dtype=np.uint8)
    blanco = np.array(V._color(G.BLANCO), dtype=np.uint8)

    # Evaluamos sin depender de PNGs externos en t=41.9 usando estado de contraste/cierre.
    f_antes = V.fotograma("contraste", 11.9)
    arr_antes = np.transpose(pygame.surfarray.array3d(f_antes), (1, 0, 2))
    f_inicio = _superficie_rgb(42.0)
    f_medio = _superficie_rgb(43.5)

    assert np.array_equal(arr_antes[10, 10], bg)
    assert np.array_equal(f_inicio[10, 10], vino)
    assert np.array_equal(f_medio[10, 10], vino)
    assert np.any(np.all(f_medio == dorado, axis=2))
    assert np.any(np.all(f_medio == blanco, axis=2))
    # Pie limpio sin leyenda de música ni créditos.
    assert np.all(f_medio[1560:, :] == vino)


def test_sin_leyenda_credito_ni_audio_en_render():
    """Ningún literal en render/ menciona al autor original ni música de terceros."""
    prohibidos = ("inspirado", "matheorems", "heroic age", "macleod", "cc by", "incompetech")
    for ruta in (V.RAIZ / "render" / "geometria.py", V.RAIZ / "render" / "video_pygame.py"):
        arbol = ast.parse(ruta.read_text(encoding="utf-8"))
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str):
                cadena = nodo.value.lower()
                for palabra in prohibidos:
                    assert palabra not in cadena, f"{ruta.name} contiene literal prohibido: {palabra!r}"


def test_soundtrack_cc0_sintetizado(tmp_path):
    """La música propia CC0 genera 45,0 s en WAV mono a 48 kHz con nivel audible."""
    ruta_wav = tmp_path / "musica.wav"
    V.soundtrack(ruta_wav, duracion=45.0)
    assert ruta_wav.is_file()
    with wave.open(str(ruta_wav), "rb") as pista:
        assert pista.getnchannels() == 1
        assert pista.getsampwidth() == 2
        assert pista.getframerate() == 48000
        assert pista.getnframes() == 48000 * 45
        muestras = np.frombuffer(pista.readframes(pista.getnframes()), dtype="<i2")
    rms = float(np.sqrt(np.mean((muestras / 32767.0) ** 2)))
    assert 0.02 < rms < 0.5


def test_composicion(monkeypatch):
    """Verifica que todas las escenas renderizan fórmulas y rótulos sin desbordar."""
    ecuaciones, textos = set(), set()
    ecuacion_original, rotulo_original = V.ecuacion, V.rotulo

    def panel(modo, indice):
        """Devuelve una superficie de prueba acorde al modo solicitado."""
        alto = {"arcos": 960, "celda": 880, "ejemplo": 780, "nucleo": 1020}.get(modo, 980)
        return pygame.Surface((1000, alto))

    def ecuacion(clave, ancho, color, tam_base=20):
        """Registra clave y verifica ancho de fórmula renderizada."""
        ecuaciones.add(clave)
        imagen = ecuacion_original(clave, ancho, color, tam_base)
        assert imagen.get_bounding_rect().width > 0
        assert imagen.get_width() <= ancho
        return imagen

    def rotulo(cadena, tam, color, negrita):
        """Registra cadena y verifica que quepa en el ancho vertical."""
        textos.add(cadena)
        imagen = rotulo_original(cadena, tam, color, negrita)
        assert imagen.get_width() < V.ANCHO - 60
        return imagen

    monkeypatch.setattr(V, "panel_3d", panel)
    monkeypatch.setattr(V, "ecuacion", ecuacion)
    monkeypatch.setattr(V, "rotulo", rotulo)
    V.capa_cabecera.cache_clear()
    V.tarjeta_final.cache_clear()
    for segundo in (0.0, 5.0, 11.0, 16.0, 22.0, 32.0, 39.0, 43.5):
        idx = min(V.TOTAL * V.FPS - 1, int(round(segundo * V.FPS)))
        assert V.fotograma(*V.estado(idx)).get_size() == (1080, 1920)
    assert ecuaciones == set(V.FORMULAS)
    assert V.ROTULOS["pregunta"] in textos
    assert V.ROTULOS["herramienta"] in textos
    assert V.ROTULOS["suscribete"] in textos
    assert "@reoxlab" in textos
    assert {fila[-1] for fila in V.FILAS} <= textos
