"""Partición uniforme y cuadratura de una cuña cilíndrica."""

from itertools import product
from math import fsum, pi

LIMITES = ((1, 2), (pi / 6, 5 * pi / 12), (1, 2))
FRACCIONES = (0.3, 0.5, 0.5)
REFINAMIENTOS = (3, 4, 6, 8, 16, 24, 32)


def particion(n, limites=LIMITES):
    """Devuelve los tres ejes de n+1 bordes uniformes.

    n es un entero positivo. limites contiene pares ordenados para
    radio y altura en metros, y ángulo en radianes, en orden r, θ, z.
    """
    if n < 1:
        raise ValueError("n debe ser positivo")
    return tuple(
        tuple(inicio + (fin - inicio) * (i / n) for i in range(n + 1))
        for inicio, fin in limites
    )


def muestra(caja):
    """Devuelve (r*, θ*, z*) para los tres pares de bordes de caja.

    Se avanza el 30 % del intervalo radial y el 50 % de los otros dos.
    Se conservan metros y radianes.
    """
    return tuple(a + fraccion * (b - a)
                 for (a, b), fraccion in zip(caja, FRACCIONES))


def suma_riemann(n, f=None, limites=LIMITES):
    """Devuelve la suma de n³ términos con jacobiano r*.

    n y limites se pasan a particion. f recibe (r, θ, z) en metros
    y radianes. Si f es None se integra 1 y el resultado está en m³.
    """
    ejes = particion(n, limites)
    dr, dtheta, dz = ((e[-1] - e[0]) / n for e in ejes)
    cajas = product(*(zip(e[:-1], e[1:]) for e in ejes))
    puntos = (muestra(caja) for caja in cajas)
    if f is None:
        return dr * dtheta * dz * fsum(r for r, _, _ in puntos)
    return dr * dtheta * dz * fsum(r * f(r, theta, z) for r, theta, z in puntos)


def volumen_exacto(limites=LIMITES):
    """Devuelve el volumen en m³ para los límites r, θ, z de la cuña.

    Se supone radio no negativo, ángulo en radianes y r y z en metros.
    """
    (a, b), (alfa, beta), (c, d) = limites
    return (beta - alfa) * (b**2 - a**2) * (d - c) / 2
