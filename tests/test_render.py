"""Pruebas de geometría tridimensional y composición gráfica."""

import pygame
import pytest
from matplotlib.figure import Figure

from render import geometria as G
from render import video_pygame as V


@pytest.mark.parametrize("modo", ("cuna", "particion", "celda", "ejemplo"))
def test_imagen_3d(tmp_path, modo):
    """Genera un PNG temporal de modo y comprueba tamaño y trazos. Devuelve None."""
    ruta = tmp_path / f"{modo}.png"
    G.imagen_3d(ruta, modo, V.ESCENAS_3D[modo][1])
    imagen = pygame.image.load(ruta)
    assert imagen.get_size() == (1000, 900)
    assert pygame.transform.average_color(imagen) != pygame.Color(G.FONDO)


@pytest.mark.parametrize("modo, rotulos", [
    ("cuna", (r"$x$", r"$y$", r"$z$", r"$a$", r"$b$", r"$\alpha$", r"$\beta$", r"$c$", r"$d$")),
    ("particion", (r"$(r^*,\theta^*,z^*)$",)),
    ("celda", (r"$\Delta r$", r"$r^*\Delta\theta$", r"$\Delta z$")),
])
def test_rotulos_3d(modo, rotulos):
    """Comprueba que se añaden los rotulos de modo al panel 3D. Devuelve None."""
    ax = Figure().add_subplot(projection="3d")
    if modo == "celda":
        G.celda(ax)
    else:
        G.cuna(ax, modo)
    assert set(rotulos) <= {texto.get_text() for texto in ax.texts}


def test_composicion(monkeypatch):
    """Verifica que las escenas dibujan ecuaciones y rótulos legibles. Devuelve None.

    monkeypatch evita cargar PNG persistentes. Se registran las fórmulas
    al rasterizarlas y los textos que se envían a Montserrat.
    """
    pygame.display.init()
    pygame.font.init()
    pygame.display.set_mode((1, 1))
    ecuaciones, textos = set(), set()
    ecuacion_original, rotulo_original = V.ecuacion, V.rotulo

    def panel(modo, indice):
        """Devuelve una superficie vacía para el modo e indice solicitados."""
        return pygame.Surface((1000, 900))

    def ecuacion(clave, ancho, color):
        """Registra clave y devuelve la fórmula con el ancho y color solicitados."""
        ecuaciones.add(clave)
        imagen = ecuacion_original(clave, ancho, color)
        assert imagen.get_bounding_rect().width > 0
        assert imagen.get_width() <= ancho
        return imagen

    def rotulo(cadena, tam, color, negrita):
        """Registra cadena y comprueba el ancho del texto. Devuelve la superficie.

        tam, color y negrita se pasan a la función de producción.
        """
        textos.add(cadena)
        imagen = rotulo_original(cadena, tam, color, negrita)
        assert imagen.get_width() < V.ANCHO - 100
        return imagen

    monkeypatch.setattr(V, "panel_3d", panel)
    monkeypatch.setattr(V, "ecuacion", ecuacion)
    monkeypatch.setattr(V, "rotulo", rotulo)
    for segundo in (2, 5, 15, 23, 35, 39, 45):
        assert V.fotograma(*V.estado(segundo * V.FPS)).get_size() == (1080, 1920)
    assert ecuaciones == set(V.FORMULAS)
    assert set(V.ROTULOS.values()) - {V.ROTULOS["lema"], V.ROTULOS["arco"]} <= textos
    assert {"Ciencia y tecnología", "sin humo", "El arco mide ", ": ahí nace la r extra", "@reoxlab", "Suscríbete"} <= textos
    assert {fila[-1] for fila in V.FILAS} <= textos
