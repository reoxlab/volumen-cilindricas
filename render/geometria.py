"""Representación tridimensional de la cuña, su partición y una celda."""

from itertools import product

import numpy as np
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from volumen.modelo import LIMITES, muestra, particion

FONDO = "#131315"
BLANCO = "#f5f2e9"
DORADO = "#cca757"
ROSA = "#f5849b"
AZUL = "#63adf2"
EJES = "#a7abb9"
BORDES = particion(3)
CAJA = tuple((eje[i], eje[i + 1]) for eje, i in zip(BORDES, (1, 0, 2)))
PUNTO = muestra(CAJA)


def cartesiano(r, theta, z):
    """Devuelve (x, y, z) en metros a partir de r, θ y z.

    r y z se expresan en metros y theta en radianes. Se admiten arreglos.
    """
    return r * np.cos(theta), r * np.sin(theta), z


def trazo(ax, extremos, color, grosor=1, capa=4, estilo="-"):
    """Dibuja una curva e interpola entre dos extremos cilíndricos.

    ax es el panel 3D, extremos contiene dos ternas (m, rad, m).
    color, grosor en puntos, capa y estilo controlan la línea.
    Devuelve None. Al variar solo θ se obtiene un arco de radio fijo.
    """
    r, theta, z = np.linspace(*extremos, 33).T
    ax.plot(*cartesiano(r, theta, z), color=color, lw=grosor,
            zorder=capa, linestyle=estilo)


def piel(ax, limites, color, opacidad, capa):
    """Añade la frontera de los intervalos r, θ, z al panel ax y devuelve None.

    color y opacidad se aplican a todas las caras en capa. Las superficies
    cilíndricas se aproximan mediante 32 caras planas por arco.
    """
    (a, b), (alfa, beta), (c, d) = limites
    angulos = np.linspace(alfa, beta, 33)
    caras = []
    for u, v in zip(angulos[:-1], angulos[1:]):
        for r in (a, b):
            caras.append([(r, u, c), (r, v, c), (r, v, d), (r, u, d)])
        for z in ((c, d) if c != d else (c,)):
            caras.append([(a, u, z), (a, v, z), (b, v, z), (b, u, z)])
    if c != d:
        for theta in (alfa, beta):
            caras.append([(a, theta, c), (b, theta, c), (b, theta, d), (a, theta, d)])
    vertices = [[cartesiano(*punto) for punto in cara] for cara in caras]
    ax.add_collection3d(Poly3DCollection(vertices, facecolors=color,
                                       linewidths=0, alpha=opacidad, zorder=capa))


def rejilla(ax, bordes, color, grosor, capa):
    """Dibuja los bordes de las celdas de ax y devuelve None.

    bordes contiene los nodos r, θ, z. color, grosor en puntos y capa
    se pasan al trazado. Las aristas radiales y verticales son rectas.
    """
    rs, angulos, zs = bordes
    for r, z in product(rs, zs):
        trazo(ax, ((r, angulos[0], z), (r, angulos[-1], z)), color, grosor, capa)
    for theta, z in product(angulos, zs):
        trazo(ax, ((rs[0], theta, z), (rs[-1], theta, z)), color, grosor, capa)
    for r, theta in product(rs, angulos):
        trazo(ax, ((r, theta, zs[0]), (r, theta, zs[-1])), color, grosor, capa)


def etiqueta(ax, punto, texto, color=BLANCO, tam=25):
    """Rotula punto cartesiano en metros sobre ax y devuelve None.

    texto admite fórmulas de MathText. color y tam fijan color y tamaño en puntos.
    """
    ax.text(*punto, texto, color=color, fontsize=tam, zorder=12, clip_on=False)


def cuna(ax, modo):
    """Dibuja cuña y proyección roja en ax, con partición si modo lo pide.

    modo distingue «cuna», «particion» y «ejemplo». Devuelve None.
    """
    (a, b), (alfa, beta), (c, d) = LIMITES
    ax.set(xlim=(-0.07, 2.48), ylim=(-0.07, 2.48), zlim=(-0.08, 2.55))
    for x, y, z, letra in ((2.32, 0, 0, "x"), (0, 2.32, 0, "y"), (0, 0, 2.4, "z")):
        ax.quiver(0, 0, 0, x, y, z, color=EJES, linewidth=1.5,
                  arrow_length_ratio=0.06, zorder=2)
        etiqueta(ax, (x + 0.05, y + 0.05, z + 0.04), f"${letra}$", EJES)
    piel(ax, (LIMITES[0], LIMITES[1], (0, 0)), ROSA, 0.44, 1)
    rejilla(ax, (LIMITES[0], LIMITES[1], (0, 0)), ROSA, 1.4, 2)
    piel(ax, LIMITES, AZUL, 0.15 if modo == "particion" else 0.23, 3)
    rejilla(ax, BORDES if modo == "particion" else LIMITES, AZUL,
            0.8 if modo == "particion" else 1.5, 4)
    if modo == "particion":
        piel(ax, CAJA, BLANCO, 0.16, 5)
        rejilla(ax, CAJA, BLANCO, 2.4, 6)
        p = cartesiano(*PUNTO)
        ax.scatter(*p, s=80, c=DORADO, depthshade=False, zorder=9)
        etiqueta(ax, (p[0] + 0.12, p[1] + 0.12, p[2] + 0.15),
                 r"$(r^*,\theta^*,z^*)$", DORADO, 21)
    else:
        for r, letra in ((a, "a"), (b, "b")):
            etiqueta(ax, cartesiano(r, alfa - 0.17, 0), f"${letra}$", ROSA)
        for theta, letra in ((alfa, r"\alpha"), (beta, r"\beta")):
            etiqueta(ax, cartesiano(0.53, theta, -0.04), f"${letra}$", ROSA)
        for z, letra in ((c, "c"), (d, "d")):
            ax.plot([-0.035, 0.035], [0, 0], [z, z], c=EJES, zorder=3)
            etiqueta(ax, (-0.14, 0, z), f"${letra}$", EJES)


def celda(ax):
    """Amplifica CAJA en ax y rotula tres longitudes. Devuelve None.

    El arco se dibuja a radio r* situado dentro de la celda; sus extremos
    se apoyan en las caras angulares, sobre la tapa superior.
    """
    (a, b), (alfa, beta), (c, d) = CAJA
    r, theta, _ = PUNTO
    ax.set(xlim=(0.78, 1.67), ylim=(0.55, 1.43), zlim=(c - 0.23, d + 0.24))
    piel(ax, CAJA, AZUL, 0.23, 2)
    rejilla(ax, CAJA, AZUL, 1.5, 3)
    trazo(ax, ((a, alfa, d), (b, alfa, d)), ROSA, 3, 7)
    etiqueta(ax, cartesiano((a + b) / 2, alfa - 0.14, d + 0.085), r"$\Delta r$", ROSA)
    trazo(ax, ((r, alfa, d), (r, beta, d)), DORADO, 4, 8)
    etiqueta(ax, cartesiano(r, theta + 0.06, d + 0.085), r"$r^*\Delta\theta$", DORADO)
    trazo(ax, ((b, alfa, c), (b, alfa, d)), BLANCO, 3, 7)
    etiqueta(ax, cartesiano(b + 0.05, alfa - 0.035, (c + d) / 2), r"$\Delta z$")


def imagen_3d(ruta, modo, azimut):
    """Escribe un PNG de 1000 × 900 px en ruta y devuelve None.

    modo selecciona la geometría y azimut fija el ángulo de cámara en grados.
    La proyección ortográfica usa igual escala física en las tres direcciones.
    """
    figura = Figure(figsize=(10, 9), dpi=100, facecolor=FONDO)
    ax = figura.add_axes([0, 0, 1, 1], projection="3d", computed_zorder=False,
                         facecolor=FONDO, proj_type="ortho")
    ax.set_axis_off()
    ax.view_init(elev=26, azim=azimut)
    if modo == "celda":
        celda(ax)
    else:
        cuna(ax, modo)
    ax.set_box_aspect((np.diff(ax.get_xlim())[0], np.diff(ax.get_ylim())[0],
                       np.diff(ax.get_zlim())[0]), zoom=1.88 if modo == "celda" else 1.14)
    figura.savefig(ruta, dpi=100)
