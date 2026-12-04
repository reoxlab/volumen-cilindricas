"""Compone el episodio vertical y mezcla la pista instrumental."""

import io
import os
from functools import lru_cache
from pathlib import Path
import subprocess
import sys

RAIZ = Path(__file__).resolve().parents[1]
OUT = RAIZ / "out"
OUT.mkdir(exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(OUT / "matplotlib"))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
sys.path.insert(0, str(RAIZ / "src"))
sys.path.insert(0, str(RAIZ))

import pygame
from matplotlib import rc_context
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import math_to_image

from render.geometria import FONDO, BLANCO, DORADO, ROSA, AZUL, EJES, imagen_3d
from volumen.modelo import REFINAMIENTOS, suma_riemann, volumen_exacto

ANCHO, ALTO, FPS, TOTAL = 1080, 1920, 30, 46
VINO = "#80001e"
VINO_OSCURO = "#4a0a1b"
PANEL = "#1d1d22"
LINEA = "#34313b"
FUENTE = Path("/home/rixuko/.fonts/Montserrat-Variable.ttf")
VIDEO = RAIZ / "video" / "volumen-cilindricas-v010-9x16.mp4"
MUSICA = RAIZ / "assets" / "heroic-age.mp3"
FRAMES = OUT / "frames3d"
ESCENAS_3D = {"cuna": (80, -61, -43), "particion": (1, -54, -54),
              "celda": (1, -59, -59), "ejemplo": (1, -54, -54)}
FORMULAS = {
    "caja": r"$B_{ijk}=[r_{i-1},r_i]\times[\theta_{j-1},\theta_j]\times[z_{k-1},z_k]$",
    "arco": r"$r^*\Delta\theta$",
    "volumen": r"$\Delta V\approx r^*\,\Delta r\,\Delta\theta\,\Delta z$",
    "suma": r"$S_n=\sum_{i,j,k} f(r_i^*,\theta_j^*,z_k^*)\,r_i^*\,\Delta r\,\Delta\theta\,\Delta z$",
    "integral": r"$\iiint_W f\,dV=\int_\alpha^\beta\!\int_a^b\!\int_c^d f(r,\theta,z)\,r\,dz\,dr\,d\theta$",
    "dominio": r"$1\leq r\leq 2,\quad\frac{\pi}{6}\leq\theta\leq\frac{5\pi}{12},\quad1\leq z\leq2$",
    "evaluacion": r"$V=\frac{1}{2}(\beta-\alpha)(b^2-a^2)(d-c)$",
    "resultado": rf"$V=\frac{{3\pi}}{{8}}\,\mathrm{{m}}^3\approx {volumen_exacto():.4f}\,\mathrm{{m}}^3$".replace(".", "{,}"),
}
ROTULOS = {
    "titulo": "¿Por qué la r extra?",
    "subtitulo": "El volumen en coordenadas cilíndricas",
    "cuna": "La cuña cilíndrica",
    "particion": "27 cajitas curvas",
    "celda": "Una cajita de cerca",
    "arco": "El arco mide r*Δθ: ahí nace la r extra",
    "suma": "Suma de Riemann",
    "ejemplo": "Volumen de la cuña",
    "lema": "Ciencia y tecnología sin humo",
    "musica": "Música · «Heroic Age» — Kevin MacLeod",
}


def ruta_3d(modo, indice):
    """Devuelve la ruta del PNG de modo e indice, numerado desde cero."""
    return FRAMES / modo / f"{indice:03d}.png"


def preparar_3d():
    """Renderiza la secuencia tridimensional a PNG en out y devuelve None."""
    for modo, (cantidad, inicio, fin) in ESCENAS_3D.items():
        ruta_3d(modo, 0).parent.mkdir(parents=True, exist_ok=True)
        for indice in range(cantidad):
            azimut = inicio + (fin - inicio) * indice / max(1, cantidad - 1)
            imagen_3d(ruta_3d(modo, indice), modo, azimut)


@lru_cache(maxsize=12)
def panel_3d(modo, indice):
    """Carga el PNG de modo e indice y devuelve una superficie opaca."""
    return pygame.image.load(ruta_3d(modo, indice)).convert()


@lru_cache(maxsize=200)
def rotulo(cadena, tam, color, negrita):
    """Rasteriza cadena en Montserrat y devuelve una superficie transparente.

    tam se expresa en píxeles. color y negrita fijan la apariencia.
    """
    fuente = pygame.font.Font(FUENTE, tam)
    fuente.set_bold(negrita or tam < 55)
    return fuente.render(cadena, True, color)


def texto(lienzo, cadena, tam, y, color=BLANCO, x=540, negrita=False):
    """Centra el rótulo (cadena, tam en píxeles, color y negrita) en x, y.

    lienzo es la superficie de destino. Devuelve None.
    """
    imagen = rotulo(cadena, tam, color, negrita)
    lienzo.blit(imagen, imagen.get_rect(center=(x, y)))


@lru_cache(maxsize=30)
def ecuacion(clave, ancho, color):
    """Rasteriza la fórmula de clave y devuelve una superficie con alfa.

    ancho limita su anchura en píxeles sin modificar la proporción.
    color se aplica a todos sus símbolos.
    """
    buffer = io.BytesIO()
    with rc_context({"savefig.transparent": True, "mathtext.fontset": "stix"}):
        tam = 12.5 if clave == "arco" else 20
        math_to_image(FORMULAS[clave], buffer, prop=FontProperties(size=tam),
                      dpi=240, format="png", color=color)
    buffer.seek(0)
    imagen = pygame.image.load(buffer, "formula.png").convert_alpha()
    if imagen.get_width() > ancho:
        alto = round(imagen.get_height() * ancho / imagen.get_width())
        imagen = pygame.transform.smoothscale(imagen, (ancho, alto))
    return imagen


def formula(lienzo, clave, y, color=BLANCO, ancho=915):
    """Centra en (540, y) la fórmula clave sobre lienzo, con color y ancho máximo.

    Las posiciones y dimensiones se expresan en píxeles. Devuelve None.
    """
    imagen = ecuacion(clave, ancho, color)
    lienzo.blit(imagen, imagen.get_rect(center=(540, y)))


def cuadro(lienzo, y, alto, color=PANEL):
    """Dibuja un panel a partir de y con alto en píxeles y devuelve None.

    lienzo es la superficie destino. Se aplica color al interior y se
    mantienen fijos los márgenes laterales.
    """
    rect = pygame.Rect(66, y, 948, alto)
    pygame.draw.rect(lienzo, color, rect, border_radius=28)
    pygame.draw.rect(lienzo, LINEA, rect, width=2, border_radius=28)


def cabecera(lienzo, titulo):
    """Dibuja la marca y el titulo de la escena sobre lienzo. Devuelve None."""
    texto(lienzo, "REOX LAB", 30, 200, DORADO, x=181, negrita=True)
    pygame.draw.line(lienzo, LINEA, (70, 248), (1010, 248), 2)
    texto(lienzo, titulo, 65, 378, negrita=True)


def decimal(valor):
    """Devuelve valor redondeado a cuatro decimales con coma decimal."""
    return f"{valor:.4f}".replace(".", ",")


FILAS = tuple((n, f"{n**3:_}".replace("_", " "), decimal(suma_riemann(n)))
              for n in REFINAMIENTOS)


def tabla(lienzo, visibles):
    """Dibuja en lienzo las primeras visibles filas de refinamiento.

    Se destaca la fila más reciente. Devuelve None.
    """
    cuadro(lienzo, 500, 722)
    columnas = (205, 545, 870)
    for x, nombre in zip(columnas, ("n", "Cajitas", "Suma (m³)")):
        texto(lienzo, nombre, 33, 556, DORADO, x=x, negrita=True)
    for i, fila in enumerate(FILAS[:visibles]):
        y = 646 + 82 * i
        actual = i == visibles - 1
        if actual:
            pygame.draw.rect(lienzo, VINO_OSCURO, (88, y - 37, 904, 74), border_radius=15)
        else:
            pygame.draw.line(lienzo, LINEA, (102, y + 39), (978, y + 39))
        for x, dato in zip(columnas, fila):
            texto(lienzo, str(dato), 39, y, BLANCO if actual else EJES, x=x)


def estado(i):
    """Devuelve (escena, variante) para el índice i a 30 fps.

    La variante controla el revelado, el giro o la fila visible. Se
    conserva el mismo estado cuando dos fotogramas son idénticos.
    """
    if i < 90:
        return "titulo", min(len(ROTULOS["titulo"]), i // 2 + 1)
    if i < 330:
        return "cuna", (i - 90) // 3
    if i < 570:
        return "particion", 0
    if i < 810:
        return "celda", 0
    if i < 1080:
        return "suma", min(7, 1 + (i - 810) // 30)
    if i < 1290:
        return "ejemplo", 0
    return "cierre", 0


def fotograma(modo, variante):
    """Devuelve la superficie 1080 × 1920 del modo y variante de estado."""
    lienzo = pygame.Surface((ANCHO, ALTO))
    lienzo.fill(FONDO)
    if modo == "titulo":
        pygame.draw.rect(lienzo, VINO, (66, 439, 948, 872), border_radius=45)
        pygame.draw.line(lienzo, DORADO, (480, 581), (600, 581), 5)
        texto(lienzo, ROTULOS["titulo"][:variante], 82, 756, negrita=True)
        texto(lienzo, ROTULOS["subtitulo"], 44, 897)
        texto(lienzo, "@reoxlab", 39, 1162, DORADO)
    elif modo == "cierre":
        lienzo.fill(VINO)
        pygame.draw.line(lienzo, DORADO, (469, 536), (611, 536), 5)
        texto(lienzo, "Suscríbete", 36, 655, DORADO, negrita=True)
        primera, segunda = ROTULOS["lema"].split(" sin ")
        texto(lienzo, primera, 72, 821, negrita=True)
        texto(lienzo, "sin " + segunda, 81, 925, negrita=True)
        texto(lienzo, "@reoxlab", 53, 1091, DORADO)
        texto(lienzo, ROTULOS["musica"], 33, 1503)
        texto(lienzo, "CC BY 3.0 · incompetech.com", 29, 1561)
    else:
        cabecera(lienzo, ROTULOS[modo])
        if modo in ESCENAS_3D:
            lienzo.blit(panel_3d(modo, variante), (40, 440))
        if modo == "cuna":
            cuadro(lienzo, 1370, 185)
            texto(lienzo, "Proyección de la cuña sobre el plano xy", 38, 1462, ROSA)
        elif modo == "particion":
            cuadro(lienzo, 1350, 226)
            texto(lienzo, "Celda en el espacio de parámetros", 35, 1408, EJES)
            formula(lienzo, "caja", 1496)
        elif modo == "celda":
            cuadro(lienzo, 1340, 252, VINO_OSCURO)
            antes, despues = ROTULOS["arco"].split("r*Δθ")
            partes = (rotulo(antes, 38, DORADO, True), ecuacion("arco", 140, DORADO),
                      rotulo(despues, 38, DORADO, True))
            x = (ANCHO - sum(parte.get_width() for parte in partes)) // 2
            for parte in partes:
                lienzo.blit(parte, parte.get_rect(midleft=(x, 1413)))
                x += parte.get_width()
            formula(lienzo, "volumen", 1511)
        elif modo == "suma":
            tabla(lienzo, variante)
            cuadro(lienzo, 1273, 305)
            formula(lienzo, "suma", 1352, ancho=850)
            formula(lienzo, "integral", 1482, DORADO)
        elif modo == "ejemplo":
            texto(lienzo, "f = 1 · radios y alturas en metros", 35, 469, EJES)
            formula(lienzo, "dominio", 546, ancho=870)
            cuadro(lienzo, 1340, 280, VINO_OSCURO)
            formula(lienzo, "evaluacion", 1430)
            formula(lienzo, "resultado", 1540, DORADO)
    return lienzo


def renderizar():
    """Escribe el MP4 final con música y devuelve su ruta absoluta.

    Envía los fotogramas RGB a FFmpeg y mueve el archivo al destino solo
    cuando termina la codificación. La música se recorta y funde al final.
    """
    pygame.display.init()
    pygame.font.init()
    pygame.display.set_mode((1, 1))
    preparar_3d()
    VIDEO.parent.mkdir(exist_ok=True)
    temporal = OUT / "mezcla.mp4"
    comando = [
        "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pixel_format", "rgb24",
        "-video_size", f"{ANCHO}x{ALTO}", "-framerate", str(FPS), "-i", "-",
        "-i", str(MUSICA), "-map", "0:v:0", "-map", "1:a:0", "-t", str(TOTAL),
        "-af", "volume=0.65,afade=t=in:st=0:d=0.6,afade=t=out:st=44:d=2",
        "-c:v", "libx264", "-threads", "3", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
        str(temporal),
    ]
    print("Geometría 3D lista. Se compone el vídeo.", flush=True)
    anterior = None
    with subprocess.Popen(comando, stdin=subprocess.PIPE) as proceso:
        with proceso.stdin as entrada:
            for i in range(TOTAL * FPS):
                actual = estado(i)
                if actual != anterior:
                    imagen = pygame.image.tobytes(fotograma(*actual), "RGB")
                    anterior = actual
                entrada.write(imagen)
        if proceso.wait():
            raise RuntimeError("FFmpeg no pudo codificar el vídeo")
    temporal.replace(VIDEO)
    return VIDEO


if __name__ == "__main__":
    print(renderizar())
