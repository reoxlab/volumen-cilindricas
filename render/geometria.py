"""Representación tridimensional de la cuña, arcos, partición y una celda."""

from itertools import product

import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Arc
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


def etiqueta(ax, punto, texto, color=BLANCO, tam=26):
    """Rotula punto cartesiano en metros sobre ax y devuelve None.

    texto admite fórmulas de MathText. color y tam fijan color y tamaño en puntos.
    """
    ax.text(*punto, texto, color=color, fontsize=tam, zorder=12, clip_on=False)


def cuna(ax, modo):
    """Dibuja cuña y proyección roja en ax, con partición o arco destacado.

    modo distingue «cuna», «gancho», «particion» y «ejemplo». Devuelve None.
    """
    (a, b), (alfa, beta), (c, d) = LIMITES
    ax.set(xlim=(-0.22, 2.48), ylim=(-0.12, 2.48), zlim=(-0.10, 2.52))
    for x, y, z, letra in ((2.32, 0, 0, "x"), (0, 2.32, 0, "y"), (0, 0, 2.38, "z")):
        ax.quiver(0, 0, 0, x, y, z, color=EJES, linewidth=1.6,
                  arrow_length_ratio=0.06, zorder=2)
        etiqueta(ax, (x + 0.05, y + 0.05, z + 0.04), f"${letra}$", EJES, 26)
    piel(ax, (LIMITES[0], LIMITES[1], (0, 0)), ROSA, 0.44, 1)
    rejilla(ax, (LIMITES[0], LIMITES[1], (0, 0)), ROSA, 1.5, 2)
    piel(ax, LIMITES, AZUL, 0.16 if modo == "particion" else 0.24, 3)
    rejilla(ax, BORDES if modo in ("particion", "gancho") else LIMITES, AZUL,
            0.9 if modo in ("particion", "gancho") else 1.6, 4)
    if modo == "particion":
        piel(ax, CAJA, BLANCO, 0.18, 5)
        rejilla(ax, CAJA, BLANCO, 2.5, 6)
        p = cartesiano(*PUNTO)
        ax.scatter(*p, s=90, c=DORADO, depthshade=False, zorder=9)
        etiqueta(ax, (p[0] + 0.24, p[1] + 0.24, p[2] + 0.24),
                 r"$(r^*,\theta^*,z^*)$", DORADO, 23)
    elif modo == "gancho":
        piel(ax, CAJA, DORADO, 0.24, 5)
        rejilla(ax, CAJA, BLANCO, 2.2, 6)
        r_m = PUNTO[0]
        trazo(ax, ((r_m, CAJA[1][0], CAJA[2][1]), (r_m, CAJA[1][1], CAJA[2][1])),
              DORADO, 4.0, 8)
        trazo(ax, ((r_m, CAJA[1][0], 0), (r_m, CAJA[1][1], 0)),
              DORADO, 3.2, 8, estilo="--")
        etiqueta(ax, cartesiano(r_m + 0.18, PUNTO[1] + 0.08, CAJA[2][1] + 0.24),
                 r"$r^*\Delta\theta$", DORADO, 25)
    else:
        for r, letra in ((a, "a"), (b, "b")):
            etiqueta(ax, cartesiano(r, alfa - 0.18, 0), f"${letra}$", ROSA, 26)
        for theta, letra in ((alfa, r"\alpha"), (beta, r"\beta")):
            etiqueta(ax, cartesiano(0.55, theta, -0.04), f"${letra}$", ROSA, 26)
        for z, letra in ((c, "c"), (d, "d")):
            ax.plot([-0.035, 0.035], [0, 0], [z, z], c=EJES, zorder=3)
            etiqueta(ax, (-0.15, 0, z), f"${letra}$", EJES, 26)


def celda(ax):
    """Amplifica CAJA en ax y rotula tres longitudes. Devuelve None.

    El arco se dibuja a radio r* situado dentro de la celda; sus extremos
    se apoyan en las caras angulares, sobre la tapa superior.
    """
    (a, b), (alfa, beta), (c, d) = CAJA
    r, theta, _ = PUNTO
    ax.set(xlim=(0.76, 1.69), ylim=(0.53, 1.45), zlim=(c - 0.22, d + 0.25))
    piel(ax, CAJA, AZUL, 0.25, 2)
    rejilla(ax, CAJA, AZUL, 1.7, 3)
    trazo(ax, ((a, alfa, d), (b, alfa, d)), ROSA, 3.4, 7)
    etiqueta(ax, cartesiano((a + b) / 2, alfa - 0.19, d + 0.04), r"$\Delta r$", ROSA, 28)
    trazo(ax, ((r, alfa, d), (r, beta, d)), DORADO, 4.5, 8)
    etiqueta(ax, cartesiano(r, theta + 0.06, d + 0.09), r"$r^*\Delta\theta$", DORADO, 28)
    trazo(ax, ((b, alfa, c), (b, alfa, d)), BLANCO, 3.4, 7)
    etiqueta(ax, cartesiano(b + 0.06, alfa - 0.035, (c + d) / 2), r"$\Delta z$", BLANCO, 28)


def imagen_3d(ruta, modo, azimut, tam=(1000, 1000)):
    """Escribe un PNG de tamaño tam (px) en ruta y devuelve None.

    modo selecciona la geometría («cuna», «gancho», «particion», «celda» o
    «ejemplo») y azimut fija el ángulo de cámara en grados. La proyección
    ortográfica usa igual escala física en las tres direcciones.
    """
    ancho_px, alto_px = tam
    dpi = 100
    figura = Figure(figsize=(ancho_px / dpi, alto_px / dpi), dpi=dpi, facecolor=FONDO)
    ax = figura.add_axes([0, 0, 1, 1], projection="3d", computed_zorder=False,
                         facecolor=FONDO, proj_type="ortho")
    ax.set_axis_off()
    ax.view_init(elev=25, azim=azimut)
    if modo == "celda":
        celda(ax)
        zoom = 1.98
    else:
        cuna(ax, modo)
        zoom = 1.18
    ax.set_box_aspect((np.diff(ax.get_xlim())[0], np.diff(ax.get_ylim())[0],
                       np.diff(ax.get_zlim())[0]), zoom=zoom)
    figura.savefig(ruta, dpi=dpi)


def imagen_arcos(ruta, r_estrella=1.5, tam=(1000, 1000)):
    """Dibuja en 2D la comparación de arcos con igual abertura angular Δθ.

    Muestra los radios interior r1 y exterior r2 de la cuña y resalta en
    dorado el arco móvil de radio r_estrella con longitud r*Δθ.
    """
    (r1, r2), (alfa, beta), _ = LIMITES
    ancho_px, alto_px = tam
    dpi = 100
    figura = Figure(figsize=(ancho_px / dpi, alto_px / dpi), dpi=dpi, facecolor=FONDO)
    ax = figura.add_axes([0.05, 0.05, 0.90, 0.90], facecolor=FONDO)
    ax.set_aspect("equal")
    ax.set_xlim(-0.18, 2.32)
    ax.set_ylim(-0.18, 2.32)
    ax.axis("off")

    # Ejes cartesianos de referencia.
    ax.annotate("", xy=(2.18, 0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>,head_width=0.3,head_length=0.5",
                                color=EJES, lw=1.8))
    ax.annotate("", xy=(0, 2.18), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>,head_width=0.3,head_length=0.5",
                                color=EJES, lw=1.8))
    ax.text(2.20, -0.08, "$x$", color=EJES, fontsize=26)
    ax.text(-0.10, 2.16, "$y$", color=EJES, fontsize=26)

    # Sector sombreado y rayos radiales desde el origen.
    angulos = np.linspace(alfa, beta, 80)
    poly_x = np.concatenate([[0.0], r2 * np.cos(angulos), [0.0]])
    poly_y = np.concatenate([[0.0], r2 * np.sin(angulos), [0.0]])
    ax.fill(poly_x, poly_y, color=AZUL, alpha=0.11, zorder=1)
    for theta in (alfa, beta):
        ax.plot([0, r2 * np.cos(theta)], [0, r2 * np.sin(theta)],
                color=EJES, lw=1.6, ls="--", zorder=2)

    # Sector del ángulo Δθ cerca del origen.
    ang_deg1, ang_deg2 = np.degrees(alfa), np.degrees(beta)
    ax.add_patch(Arc((0, 0), 0.78, 0.78, angle=0, theta1=ang_deg1, theta2=ang_deg2,
                     color=BLANCO, lw=2.8, zorder=4))
    theta_mid = 0.5 * (alfa + beta)
    ax.text(0.49 * np.cos(theta_mid), 0.49 * np.sin(theta_mid),
            r"$\Delta\theta$", color=BLANCO, fontsize=28, ha="center", va="center", zorder=6)

    # Arco interior (menor radio) y arco exterior (mayor radio).
    ax.plot(r1 * np.cos(angulos), r1 * np.sin(angulos), color=ROSA, lw=4.5, zorder=5)
    ax.text(r1 * np.cos(alfa - 0.10), r1 * np.sin(alfa - 0.10),
            r"$r_1$", color=ROSA, fontsize=26, ha="center", va="center")
    ax.plot(r2 * np.cos(angulos), r2 * np.sin(angulos), color=AZUL, lw=4.5, zorder=5)
    ax.text(r2 * np.cos(alfa - 0.08), r2 * np.sin(alfa - 0.08),
            r"$r_2$", color=AZUL, fontsize=26, ha="center", va="center")

    # Arco dorado en r* que se alarga linealmente con el radio.
    ax.plot(r_estrella * np.cos(angulos), r_estrella * np.sin(angulos),
            color=DORADO, lw=7.0, zorder=7)
    ax.scatter([r_estrella * np.cos(theta_mid)], [r_estrella * np.sin(theta_mid)],
               s=120, color=DORADO, zorder=8)
    ax.text((r_estrella + 0.15) * np.cos(theta_mid), (r_estrella + 0.15) * np.sin(theta_mid),
            r"$r^*\Delta\theta$", color=DORADO, fontsize=30,
            ha="left", va="bottom", zorder=9)

    figura.savefig(ruta, dpi=dpi)
