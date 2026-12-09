"""Compone el episodio vertical v1.1.0 y mezcla música propia CC0."""

import argparse
from functools import lru_cache
import io
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

RAIZ = Path(__file__).resolve().parents[1]
OUT = RAIZ / "out"
OUT.mkdir(exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(OUT / "matplotlib"))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
sys.path.insert(0, str(RAIZ / "src"))
sys.path.insert(0, str(RAIZ))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import pygame  # noqa: E402
from matplotlib import rc_context  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib.mathtext import math_to_image  # noqa: E402
from pygments import lex  # noqa: E402
from pygments.lexers import PythonLexer  # noqa: E402
from pygments.styles import get_style_by_name  # noqa: E402

from render.geometria import AZUL, BLANCO, DORADO, EJES, FONDO, ROSA, imagen_3d, imagen_arcos  # noqa: E402
from volumen.modelo import REFINAMIENTOS, suma_riemann, volumen_exacto  # noqa: E402

ANCHO, ALTO, FPS, TOTAL = 1080, 1920, 30, 45
VINO = "#80001e"
VINO_OSCURO = "#4a0a1b"
PANEL = "#1d1d22"
TARJETA = "#202025"
LINEA = "#34313b"
SUAVE = "#bfbbc4"
FUENTE = Path("/home/rixuko/.fonts/Montserrat-Variable.ttf")
FUENTE_RESP = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
FUENTE_RESP_NEG = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
FUENTE_MONO = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")
LOGO_V2 = RAIZ / "assets" / "logo-v2.png"
RUTA_MODELO = RAIZ / "src" / "volumen" / "modelo.py"
VIDEO = RAIZ / "video" / "volumen-cilindricas-9x16-v110.mp4"
FRAMES = OUT / "frames3d_v110"

DURACIONES = {
    "gancho": 3.0,
    "referencia": 7.0,
    "cambio": 10.0,
    "codigo": 4.0,
    "contraste": 12.0,
    "veredicto": 6.0,
    "cierre": 3.0,
}

# Secuencias pre-renderizadas con Matplotlib para el vídeo 9:16.
ESCENAS_3D = {
    "gancho": (90, -66.0, -34.0),
    "arcos": (60, 1.0, 2.0),
    "particion": (45, -62.0, -44.0),
    "celda": (60, -67.0, -47.0),
    "nucleo": (60, -64.0, -36.0),
    "ejemplo": (45, -60.0, -48.0),
}

FORMULAS = {
    "arco_ref": r"$s = r^*\,\Delta\theta$",
    "caja": r"$B_{ijk}=[r_{i-1},r_i]\times[\theta_{j-1},\theta_j]\times[z_{k-1},z_k]$",
    "volumen": r"$\Delta V\approx r^*\,\Delta r\,\Delta\theta\,\Delta z$",
    "suma": r"$S_n=\sum_{i,j,k} f(r_i^*,\theta_j^*,z_k^*)\,r_i^*\,\Delta r\,\Delta\theta\,\Delta z$",
    "integral": r"$\iiint_W f\,dV=\int_\alpha^\beta\!\int_a^b\!\int_c^d f(r,\theta,z)\,r\,dz\,dr\,d\theta$",
    "evaluacion": r"$V=\frac{1}{2}(\beta-\alpha)(b^2-a^2)(d-c)$",
    "resultado": rf"$V=\frac{{3\pi}}{{8}}\,\mathrm{{m}}^3\approx {volumen_exacto():.4f}\,\mathrm{{m}}^3$".replace(".", "{,}"),
}

ROTULOS = {
    "pregunta": "¿Por qué aparece una r extra?",
    "sub_gancho": "Elemento de volumen en cilíndricas · r, θ, z",
    "herramienta": "Simulado con Python",
    "ref_titulo": "Mismo ángulo Δθ, distinto radio",
    "ref_sub": "A mayor radio r*, más largo es el arco",
    "particion": "27 cajitas curvas",
    "celda": "Una cajita de cerca",
    "arco": "El arco mide r*Δθ: ahí nace la r extra",
    "nucleo_titulo": "Núcleo numérico en Python",
    "nucleo_sub": "Código real en ejecución · sin editar",
    "contraste_titulo": "Siete refinamientos",
    "veredicto_titulo": "La r extra viene del arco r*·Δθ",
    "suscribete": "¡Suscríbete!",
    "lema": "Ciencia y tecnología sin humo",
}


def _color(hexadecimal):
    """Convierte un color #RRGGBB en tupla RGB entera."""
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def decimal(valor, digitos=4):
    """Devuelve valor redondeado a digitos decimales con coma decimal española."""
    return f"{valor:.{digitos}f}".replace(".", ",")


FILAS = tuple((n, f"{n**3:_}".replace("_", " "), decimal(suma_riemann(n)))
              for n in REFINAMIENTOS)


def ruta_3d(modo, indice):
    """Devuelve la ruta del PNG para modo e indice, numerado desde cero."""
    return FRAMES / modo / f"{indice:03d}.png"


def preparar_3d():
    """Renderiza todas las secuencias Matplotlib en out/ si faltan y devuelve None."""
    for modo, (cantidad, inicio, fin) in ESCENAS_3D.items():
        ruta_3d(modo, 0).parent.mkdir(parents=True, exist_ok=True)
        for indice in range(cantidad):
            destino = ruta_3d(modo, indice)
            if destino.is_file() and destino.stat().st_size > 0:
                continue
            parametro = inicio + (fin - inicio) * indice / max(1, cantidad - 1)
            if modo == "arcos":
                imagen_arcos(destino, r_estrella=parametro, tam=(1000, 960))
            elif modo == "nucleo":
                imagen_3d(destino, "gancho", parametro, tam=(1000, 1020))
            elif modo == "celda":
                imagen_3d(destino, "celda", parametro, tam=(1000, 880))
            elif modo == "ejemplo":
                imagen_3d(destino, "ejemplo", parametro, tam=(1000, 780))
            else:
                imagen_3d(destino, modo, parametro, tam=(1000, 980))


@lru_cache(maxsize=24)
def panel_3d(modo, indice):
    """Carga el PNG de modo e indice y devuelve una superficie pygame opaca."""
    return pygame.image.load(ruta_3d(modo, indice)).convert()


@lru_cache(maxsize=8)
def cargar_logo_v2(tam):
    """Carga el logo v2 circuito dorado recortando su fondo oscuro sin halo."""
    imagen = Image.open(LOGO_V2).convert("RGB").crop((275, 260, 1355, 1340))
    imagen = imagen.resize((tam, tam), Image.Resampling.LANCZOS)
    pixeles = np.array(imagen, dtype=np.float32)
    alfa = np.clip((pixeles[:, :, 1] - 24.0) / 52.0, 0.0, 1.0)
    fondo_logo = np.array([34.0, 12.0, 24.0], dtype=np.float32)
    frente = np.where(
        alfa[:, :, None] > 0.02,
        np.clip(
            (pixeles - fondo_logo * (1.0 - alfa[:, :, None]))
            / np.maximum(alfa[:, :, None], 0.02),
            0.0,
            255.0,
        ),
        0.0,
    )
    rgba = np.dstack((frente.astype(np.uint8), (alfa * 255).astype(np.uint8)))
    return pygame.image.frombytes(rgba.tobytes(), (tam, tam), "RGBA").convert_alpha()


@lru_cache(maxsize=32)
def _fuente_pil(tam, negrita=False):
    """Carga Montserrat variable con peso 700 (negrita) o 500 (normal)."""
    if FUENTE.is_file():
        fuente = ImageFont.truetype(str(FUENTE), tam)
        try:
            fuente.set_variation_by_axes([700 if negrita else 500])
        except OSError:
            pass
        return fuente
    return ImageFont.load_default()


@lru_cache(maxsize=16)
def fuente_mono(tam):
    """Devuelve la fuente monoespaciada en negrita para fragmentos reales de código."""
    if FUENTE_MONO.is_file():
        return pygame.font.Font(str(FUENTE_MONO), tam)
    return pygame.font.SysFont("monospace", tam, bold=True)


@lru_cache(maxsize=1)
def _mapa_montserrat():
    """Devuelve el conjunto de códigos Unicode disponibles en Montserrat."""
    if not FUENTE.is_file():
        return set()
    from fontTools.ttLib import TTFont
    return set(TTFont(str(FUENTE)).getBestCmap())


@lru_cache(maxsize=32)
def _fuente_respaldo(tam, negrita=False):
    """Carga DejaVuSans como respaldo para glifos ausentes en Montserrat (p. ej. θ)."""
    ruta = FUENTE_RESP_NEG if negrita else FUENTE_RESP
    if ruta.is_file():
        return ImageFont.truetype(str(ruta), tam)
    return _fuente_pil(tam, negrita)


@lru_cache(maxsize=300)
def rotulo(cadena, tam, color, negrita):
    """Rasteriza cadena en Montserrat (con respaldo DejaVu para glifos faltantes).

    tam se expresa en píxeles. color y negrita fijan el peso tipográfico.
    """
    if FUENTE.is_file():
        fuente_p = _fuente_pil(tam, negrita)
        cmap = _mapa_montserrat()
        tramos = []
        for ch in cadena:
            es_principal = (ord(ch) in cmap) or ch.isspace()
            if tramos and tramos[-1][0] == es_principal:
                tramos[-1][1].append(ch)
            else:
                tramos.append([es_principal, [ch]])
        fuente_r = _fuente_respaldo(tam, negrita) if any(not m for m, _ in tramos) else None
        asc_p, desc_p = fuente_p.getmetrics()
        asc_r, desc_r = fuente_r.getmetrics() if fuente_r else (asc_p, desc_p)
        asc_max = max(asc_p, asc_r)
        desc_max = max(desc_p, desc_r)
        piezas = [
            (fuente_p if m else fuente_r, asc_p if m else asc_r, "".join(chs))
            for m, chs in tramos
        ]
        ancho = max(1, int(math.ceil(sum(f.getlength(txt) for f, _, txt in piezas))) + 6)
        alto = max(1, asc_max + desc_max + 6)
        img = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        x = 3.0
        fill = _color(color) + (255,)
        for f, asc, txt in piezas:
            draw.text((x, 3 + (asc_max - asc)), txt, fill=fill, font=f)
            x += f.getlength(txt)
        return pygame.image.frombytes(img.tobytes(), (ancho, alto), "RGBA").convert_alpha()
    fuente = pygame.font.Font(None, tam)
    fuente.set_bold(negrita or tam < 55)
    return fuente.render(cadena, True, color)


def texto(lienzo, cadena, tam, y, color=BLANCO, x=540, negrita=False):
    """Centra el rótulo (cadena, tam en píxeles, color y negrita) en (x, y)."""
    imagen = rotulo(cadena, tam, color, negrita)
    lienzo.blit(imagen, imagen.get_rect(center=(x, y)))


def texto_izq(lienzo, cadena, tam, x, y, color=BLANCO, negrita=False):
    """Dibuja el rótulo alineado a la izquierda desde (x, y)."""
    imagen = rotulo(cadena, tam, color, negrita)
    lienzo.blit(imagen, (x, y))


@lru_cache(maxsize=32)
def ecuacion(clave, ancho, color, tam_base=20):
    """Rasteriza la fórmula de clave y devuelve una superficie con alfa.

    ancho limita su anchura en píxeles sin deformar la proporción.
    """
    buffer = io.BytesIO()
    with rc_context({"savefig.transparent": True, "mathtext.fontset": "stix"}):
        tam = 13.0 if clave == "arco" else tam_base
        math_to_image(FORMULAS[clave], buffer, prop=FontProperties(size=tam),
                      dpi=240, format="png", color=color)
    buffer.seek(0)
    imagen = pygame.image.load(buffer, "formula.png").convert_alpha()
    if imagen.get_width() > ancho:
        alto = round(imagen.get_height() * ancho / imagen.get_width())
        imagen = pygame.transform.smoothscale(imagen, (ancho, alto))
    return imagen


def formula(lienzo, clave, y, color=BLANCO, ancho=915, tam_base=20):
    """Centra en (540, y) la fórmula clave sobre lienzo."""
    imagen = ecuacion(clave, ancho, color, tam_base)
    lienzo.blit(imagen, imagen.get_rect(center=(540, y)))


def cuadro(lienzo, y, alto, color=PANEL, borde=LINEA, grosor=2, x=56, ancho=968):
    """Dibuja un panel redondeado en lienzo con bordes limpios."""
    rect = pygame.Rect(x, y, ancho, alto)
    pygame.draw.rect(lienzo, _color(color) if isinstance(color, str) else color,
                     rect, border_radius=24)
    pygame.draw.rect(lienzo, _color(borde) if isinstance(borde, str) else borde,
                     rect, width=grosor, border_radius=24)


@lru_cache(maxsize=1)
def capa_cabecera():
    """Genera la capa fija RGBA con logo v2, REOX LAB y pastilla bajo cabecera."""
    capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    pygame.draw.rect(capa, (36, 8, 18, 255), (56, 48, 68, 68), border_radius=16)
    pygame.draw.rect(capa, _color(DORADO) + (255,), (56, 48, 68, 68), width=2,
                     border_radius=16)
    capa.blit(cargar_logo_v2(54), (63, 55))
    texto_izq(capa, "REOX LAB", 34, 142, 62, DORADO, negrita=True)
    tag = fuente_mono(24).render("/  CILÍNDRICAS", True, _color(SUAVE))
    capa.blit(tag, (356, 70))

    # Pastilla de herramienta bajo la cabecera (y = 134..184, dentro de 130–200).
    pygame.draw.rect(capa, (32, 27, 34, 245), (56, 134, 344, 50), border_radius=25)
    pygame.draw.rect(capa, _color(DORADO) + (255,), (56, 134, 344, 50), width=2,
                     border_radius=25)
    texto(capa, ROTULOS["herramienta"], 22, 159, BLANCO, x=228, negrita=False)
    return capa


@lru_cache(maxsize=1)
def lineas_codigo():
    """Extrae 5 líneas reales consecutivas de modelo.py con color Monokai."""
    lineas = RUTA_MODELO.read_text(encoding="utf-8").splitlines()
    inicio = next(
        (idx for idx, linea in enumerate(lineas) if "dr, dtheta, dz = " in linea),
        None,
    )
    if inicio is None:
        raise RuntimeError("No se encontró el bloque suma_riemann() en modelo.py")
    bloque = [linea[4:] for linea in lineas[inicio:inicio + 5]]
    codigo = "\n".join(bloque)
    estilo = get_style_by_name("monokai")
    filas = [[]]
    for token, texto_tok in lex(codigo, PythonLexer()):
        color = estilo.style_for_token(token)["color"]
        color_hex = f"#{color}" if color else BLANCO
        for idx, parte in enumerate(texto_tok.split("\n")):
            if idx:
                filas.append([])
            if parte:
                filas[-1].append((parte, color_hex))
    return filas[:-1] if filas and not filas[-1] else filas


@lru_cache(maxsize=1)
def tarjeta_final():
    """Genera la tarjeta final única (42–45 s) en fondo vino #80001E sin créditos."""
    lienzo = pygame.Surface((ANCHO, ALTO))
    lienzo.fill(_color(VINO))
    pygame.draw.rect(lienzo, _color(DORADO), (52, 260, 976, 1280), 4,
                     border_radius=46)
    logo = cargar_logo_v2(220)
    lienzo.blit(logo, ((ANCHO - logo.get_width()) // 2, 360))
    texto(lienzo, ROTULOS["suscribete"], 68, 700, DORADO, negrita=True)
    texto(lienzo, "Ciencia y tecnología", 64, 885, BLANCO, negrita=True)
    texto(lienzo, "sin humo", 66, 975, BLANCO, negrita=True)
    texto(lienzo, "@reoxlab", 54, 1210, DORADO, negrita=True)
    return lienzo


def _indice_secuencia(modo, fraccion):
    """Convierte una fracción [0, 1] al índice válido de la secuencia modo."""
    cantidad = ESCENAS_3D[modo][0]
    return min(cantidad - 1, max(0, int(round(fraccion * (cantidad - 1)))))


def _escena_gancho(lienzo, t):
    """Escena 1 (0–3 s): cuña girando desde el fotograma 0 con la pregunta en 1 línea."""
    texto(lienzo, ROTULOS["pregunta"], 56, 236, BLANCO, negrita=True)
    texto(lienzo, ROTULOS["sub_gancho"], 30, 302, DORADO, negrita=True)
    idx = _indice_secuencia("gancho", t / DURACIONES["gancho"])
    lienzo.blit(panel_3d("gancho", idx), (40, 355))
    cuadro(lienzo, 1385, 295, TARJETA, DORADO)
    texto(lienzo, "Al girar la cuña, cada arco recorre r·Δθ", 34, 1465, BLANCO, negrita=True)
    texto(lienzo, "Proyección curva sobre el plano xy", 30, 1545, ROSA, negrita=True)
    texto(lienzo, "¿Por qué el radio r multiplica al elemento de volumen?", 27, 1618, DORADO)


def _escena_referencia(lienzo, t):
    """Escena 2 (3–10 s): comparación de dos arcos con igual abertura Δθ."""
    texto_izq(lienzo, ROTULOS["ref_titulo"], 48, 56, 212, BLANCO, negrita=True)
    texto_izq(lienzo, ROTULOS["ref_sub"], 30, 56, 278, DORADO, negrita=True)
    if t < 4.5:
        fraccion = t / 4.5
    else:
        # Regresa suavemente al punto medio r* = 1,5 m y se fija ahí.
        p = min(1.0, (t - 4.5) / 1.5)
        fraccion = 1.0 - 0.5 * p
    idx = _indice_secuencia("arcos", fraccion)
    lienzo.blit(panel_3d("arcos", idx), (40, 345))
    cuadro(lienzo, 1350, 335, PANEL, DORADO)
    formula(lienzo, "arco_ref", 1435, DORADO, ancho=520, tam_base=24)
    texto(lienzo, "El arco de radio r* mide r*·Δθ", 37, 1545, BLANCO, negrita=True)
    texto(lienzo, "Mismo ángulo Δθ, mayor radio → arco más largo", 28, 1622, SUAVE)


def _escena_cambio(lienzo, t):
    """Escena 3 (10–20 s): partición y cajita aislada con crecimiento radial de ΔV."""
    if t < 3.5:
        texto_izq(lienzo, ROTULOS["particion"], 50, 56, 212, BLANCO, negrita=True)
        texto_izq(lienzo, "Muestra (r*, θ*, z*) al 30 % radial", 30, 56, 280, DORADO, negrita=True)
        idx = _indice_secuencia("particion", t / 3.5)
        lienzo.blit(panel_3d("particion", idx), (40, 345))
        cuadro(lienzo, 1365, 315, PANEL, LINEA)
        texto(lienzo, "Celda en el espacio de parámetros", 32, 1432, EJES)
        formula(lienzo, "caja", 1525, BLANCO, ancho=900)
        texto(lienzo, "θ* y z* se toman en el punto medio de su intervalo", 26, 1625, SUAVE)
        return

    t_celda = t - 3.5
    texto_izq(lienzo, ROTULOS["celda"], 50, 56, 212, BLANCO, negrita=True)
    texto_izq(lienzo, ROTULOS["arco"], 30, 56, 280, DORADO, negrita=True)
    idx = _indice_secuencia("celda", t_celda / 6.5)
    lienzo.blit(panel_3d("celda", idx), (40, 330))

    cuadro(lienzo, 1255, 435, VINO_OSCURO, DORADO)
    formula(lienzo, "volumen", 1345, BLANCO, ancho=880, tam_base=23)
    pygame.draw.line(lienzo, _color(DORADO), (92, 1418), (988, 1418), 1)
    texto(lienzo, "Cómo crece ΔV con el radio r* (Δr, Δθ, Δz fijos)",
          28, 1465, DORADO, negrita=True)

    # Barra animada que muestra cómo la longitud del arco y ΔV se duplican con r*.
    progreso = min(1.0, t_celda / 4.5)
    escala_r = 1.0 + progreso
    ancho_barra = int(380 * escala_r)
    pygame.draw.rect(lienzo, _color(PANEL), (100, 1520, 760, 54), border_radius=14)
    pygame.draw.rect(lienzo, _color(DORADO), (100, 1520, ancho_barra, 54), border_radius=14)
    texto_izq(lienzo, f"×{decimal(escala_r, 1)}", 34, 886, 1524, BLANCO, negrita=True)
    texto(lienzo, "Al duplicar el radio r*, se duplica el volumen de la cajita",
          27, 1632, BLANCO)


def _escena_codigo(lienzo, t):
    """Escena 4 (20–24 s): fragmento fijo de 5 líneas reales sobre simulación activa."""
    texto_izq(lienzo, ROTULOS["nucleo_titulo"], 50, 56, 212, BLANCO, negrita=True)
    texto_izq(lienzo, ROTULOS["nucleo_sub"], 30, 56, 280, DORADO, negrita=True)
    idx = _indice_secuencia("nucleo", t / DURACIONES["codigo"])
    lienzo.blit(panel_3d("nucleo", idx), (40, 345))

    # Tarjeta fija semi-transparente con 5 líneas consecutivas de src/volumen/modelo.py.
    capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    pygame.draw.rect(capa, (22, 22, 26, 244), (44, 650, 992, 560), border_radius=24)
    pygame.draw.rect(capa, _color(DORADO) + (235,), (44, 650, 992, 560), 3,
                     border_radius=24)
    pygame.draw.rect(capa, (56, 36, 43, 245), (44, 650, 992, 68), border_radius=24)
    pygame.draw.rect(capa, (56, 36, 43, 245), (44, 686, 992, 32))
    lienzo.blit(capa, (0, 0))

    f_mono = fuente_mono(24)
    lienzo.blit(f_mono.render("src/volumen/modelo.py  ·  suma_riemann()",
                              True, _color(DORADO)), (74, 672))
    for fila_idx, tokens in enumerate(lineas_codigo()):
        y = 758 + fila_idx * 66
        x = 74
        for fragmento, color_hex in tokens:
            img = f_mono.render(fragmento, True, _color(color_hex))
            lienzo.blit(img, (x, y))
            x += img.get_width()

    pygame.draw.line(lienzo, _color("#4B4146"), (74, 1110), (1006, 1110), 2)
    texto(lienzo, "r* al 30 % radial · θ*, z* en el punto medio",
          25, 1158, DORADO, negrita=True)
    texto(lienzo, "Archivo completo enlazado en la descripción",
          27, 1660, SUAVE)


def _tabla_refinamientos(lienzo, visibles):
    """Dibuja las primeras visibles filas de refinamientos en el panel superior."""
    cuadro(lienzo, 345, 620, PANEL, DORADO)
    columnas = (180, 510, 840)
    for x, nombre in zip(columnas, ("n", "Cajitas", "Suma (m³)")):
        texto(lienzo, nombre, 32, 395, DORADO, x=x, negrita=True)
    for i, fila in enumerate(FILAS[:visibles]):
        y = 472 + 76 * i
        actual = i == visibles - 1
        if actual:
            pygame.draw.rect(lienzo, _color(VINO_OSCURO), (84, y - 34, 912, 68),
                             border_radius=14)
        else:
            pygame.draw.line(lienzo, _color(LINEA), (96, y + 36), (984, y + 36))
        for x, dato in zip(columnas, fila):
            texto(lienzo, str(dato), 36, y, BLANCO if actual else EJES, x=x,
                  negrita=actual)


def _grafica_convergencia(lienzo, visibles):
    """Dibuja barras de convergencia de S_n frente al valor exacto 1,1781 m³."""
    cuadro(lienzo, 985, 420, TARJETA, LINEA)
    texto_izq(lienzo, "Convergencia hacia V exacto = 1,1781 m³", 28, 86, 1012, DORADO,
              negrita=True)
    x0, y0, ancho, alto = 110, 1085, 860, 260
    v_min, v_max = 1.11, 1.185
    y_exacto = y0 + alto - int((volumen_exacto() - v_min) / (v_max - v_min) * alto)
    for px in range(x0, x0 + ancho, 22):
        pygame.draw.line(lienzo, _color(DORADO), (px, y_exacto), (min(px + 12, x0 + ancho), y_exacto), 3)
    paso_x = ancho // len(REFINAMIENTOS)
    for i, n in enumerate(REFINAMIENTOS[:visibles]):
        val = suma_riemann(n)
        cx = x0 + i * paso_x + paso_x // 2
        y_top = y0 + alto - int((val - v_min) / (v_max - v_min) * alto)
        color_bar = DORADO if i == visibles - 1 else AZUL
        pygame.draw.rect(lienzo, _color(color_bar),
                         (cx - 28, y_top, 56, (y0 + alto) - y_top), border_radius=8)
        texto(lienzo, f"n={n}", 22, y0 + alto + 26, BLANCO if i == visibles - 1 else SUAVE, x=cx)


def _escena_contraste(lienzo, t):
    """Escena 5 (24–36 s): tabla animada de 7 refinamientos y convergencia."""
    texto_izq(lienzo, ROTULOS["contraste_titulo"], 50, 56, 212, BLANCO, negrita=True)
    texto_izq(lienzo, "27 cajitas → 1,1257 m³  vs  32 768 → 1,1732 m³",
              29, 56, 280, DORADO, negrita=True)
    visibles = min(len(REFINAMIENTOS), 1 + int(t / 1.15))
    _tabla_refinamientos(lienzo, visibles)
    _grafica_convergencia(lienzo, visibles)
    cuadro(lienzo, 1428, 268, PANEL, LINEA)
    formula(lienzo, "suma", 1502, BLANCO, ancho=880, tam_base=18)
    formula(lienzo, "integral", 1622, DORADO, ancho=900, tam_base=18)


def _escena_veredicto(lienzo, t):
    """Escena 6 (36–42 s): respuesta a la pregunta inicial con los números medidos."""
    texto_izq(lienzo, ROTULOS["veredicto_titulo"], 48, 56, 212, DORADO, negrita=True)
    texto_izq(lienzo, "Cuña 1 ≤ r ≤ 2 m · π/6 ≤ θ ≤ 5π/12 · 1 ≤ z ≤ 2 m · f = 1",
              26, 56, 278, BLANCO, negrita=True)
    idx = _indice_secuencia("ejemplo", t / DURACIONES["veredicto"])
    lienzo.blit(panel_3d("ejemplo", idx), (40, 330))

    cuadro(lienzo, 1135, 555, VINO_OSCURO, DORADO, grosor=3)
    formula(lienzo, "evaluacion", 1225, BLANCO, ancho=880, tam_base=21)
    formula(lienzo, "resultado", 1375, DORADO, ancho=880, tam_base=23)
    pygame.draw.line(lienzo, _color(DORADO), (96, 1470), (984, 1470), 1)
    texto(lienzo, "32 768 cajitas (n = 32) → 1,1732 m³", 34, 1545, BLANCO, negrita=True)
    texto(lienzo, "Frente a 27 cajitas (n = 3) → 1,1257 m³", 28, 1622, SUAVE)


def estado(i):
    """Devuelve (escena, tiempo_local) para el índice i de fotograma a 30 fps."""
    t_global = i / FPS
    acumulado = 0.0
    for nombre in ("gancho", "referencia", "cambio", "codigo", "contraste", "veredicto", "cierre"):
        dur = DURACIONES[nombre]
        if t_global < acumulado + dur or nombre == "cierre":
            return nombre, round(max(0.0, t_global - acumulado), 6)
        acumulado += dur
    return "cierre", 0.0


def fotograma(modo, tiempo_local):
    """Devuelve la superficie 1080 × 1920 para la escena modo en tiempo_local."""
    if modo == "cierre":
        return tarjeta_final()
    lienzo = pygame.Surface((ANCHO, ALTO))
    lienzo.fill(_color(FONDO))
    lienzo.blit(capa_cabecera(), (0, 0))
    if modo == "gancho":
        _escena_gancho(lienzo, tiempo_local)
    elif modo == "referencia":
        _escena_referencia(lienzo, tiempo_local)
    elif modo == "cambio":
        _escena_cambio(lienzo, tiempo_local)
    elif modo == "codigo":
        _escena_codigo(lienzo, tiempo_local)
    elif modo == "contraste":
        _escena_contraste(lienzo, tiempo_local)
    elif modo == "veredicto":
        _escena_veredicto(lienzo, tiempo_local)
    return lienzo


def soundtrack(ruta, duracion=TOTAL):
    """Genera música propia CC0 1.0 sintetizada (variante pulso rítmico) en WAV.

    Replica la arquitectura de síntesis aditiva de pong-ia/render.py en
    variante pulso rítmico: arpegio armónico con pulso grave periódico a
    48 kHz mono y fundidos de entrada y salida.
    """
    frecuencia_muestreo = 48000
    n_muestras = int(round(frecuencia_muestreo * duracion))
    senal = np.zeros(n_muestras, dtype=np.float64)

    melodia = (60, 63, 67, 72, 58, 62, 65, 70, 56, 60, 63, 68, 55, 58, 62, 67)
    bajo = (36, 36, 34, 34, 32, 32, 31, 31)
    paso = 0.375

    t_nota = np.arange(int(frecuencia_muestreo * 0.9)) / frecuencia_muestreo
    env_nota = (
        np.minimum(t_nota * 60.0, 1.0)
        * np.exp(-5.2 * t_nota)
        * np.clip((0.9 - t_nota) * 15.0, 0.0, 1.0)
    )
    n_pasos = int(round(duracion / paso))
    for i in range(n_pasos):
        midi = melodia[i % len(melodia)]
        freq = 440.0 * 2.0 ** ((midi - 69) / 12.0)
        nota = env_nota * (
            np.sin(2.0 * np.pi * freq * t_nota)
            + 0.22 * np.sin(4.0 * np.pi * freq * t_nota)
        )
        acento = 1.25 if (i % 4 == 0) else 0.85
        inicio = int(round(frecuencia_muestreo * paso * i))
        fin = min(n_muestras, inicio + len(nota))
        senal[inicio:fin] += 0.14 * acento * nota[:fin - inicio]

    t_bajo = np.arange(int(frecuencia_muestreo * 0.72)) / frecuencia_muestreo
    env_bajo = np.minimum(t_bajo * 45.0, 1.0) * np.exp(-3.8 * t_bajo)
    for j in range(n_pasos // 2):
        midi_b = bajo[j % len(bajo)]
        freq_b = 440.0 * 2.0 ** ((midi_b - 69) / 12.0)
        pulso = env_bajo * (
            np.sin(2.0 * np.pi * freq_b * t_bajo)
            + 0.30 * np.sin(4.0 * np.pi * freq_b * t_bajo)
        )
        inicio = int(round(frecuencia_muestreo * (2 * paso) * j))
        fin = min(n_muestras, inicio + len(pulso))
        senal[inicio:fin] += 0.16 * pulso[:fin - inicio]

    n_in = int(0.5 * frecuencia_muestreo)
    n_out = int(1.5 * frecuencia_muestreo)
    senal[:n_in] *= np.linspace(0.0, 1.0, n_in)
    senal[-n_out:] *= np.linspace(1.0, 0.0, n_out)

    pico = float(np.max(np.abs(senal)))
    if pico > 0.85:
        senal *= 0.85 / pico

    ruta = Path(ruta)
    with wave.open(str(ruta), "wb") as pista:
        pista.setparams((1, 2, frecuencia_muestreo, 0, "NONE", "not compressed"))
        pista.writeframes((senal * 32767.0).astype("<i2").tobytes())
    return ruta


def renderizar(fotogramas_prueba=None):
    """Escribe el MP4 final de 45,0 s con música propia CC0 y devuelve su ruta."""
    pygame.display.init()
    pygame.font.init()
    pygame.display.set_mode((1, 1))
    preparar_3d()
    VIDEO.parent.mkdir(exist_ok=True)
    if fotogramas_prueba:
        for t_s in fotogramas_prueba:
            idx = min(TOTAL * FPS - 1, max(0, int(round(t_s * FPS))))
            surf = fotograma(*estado(idx))
            pygame.image.save(surf, str(OUT / f"check_{t_s:.2f}.png"))
    temporal = OUT / "mezcla_v110.mp4"
    with tempfile.TemporaryDirectory() as directorio:
        pista_wav = Path(directorio) / "musica_cc0.wav"
        soundtrack(pista_wav, duracion=TOTAL)
        comando = [
            "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pixel_format", "rgb24",
            "-video_size", f"{ANCHO}x{ALTO}", "-framerate", str(FPS), "-i", "-",
            "-i", str(pista_wav), "-map", "0:v:0", "-map", "1:a:0", "-t", str(TOTAL),
            "-c:v", "libx264", "-threads", "4", "-preset", "fast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
            str(temporal),
        ]
        print("Geometría lista. Se compone el vídeo v1.1.0.", flush=True)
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fotogramas", type=str, default=None,
                        help="Lista de tiempos en segundos separados por comas para guardar PNG")
    args = parser.parse_args()
    tiempos = [float(x) for x in args.fotogramas.split(",")] if args.fotogramas else None
    print(renderizar(fotogramas_prueba=tiempos))
