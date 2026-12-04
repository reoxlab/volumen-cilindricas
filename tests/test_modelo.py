"""Verificaciones independientes de la cuadratura y su regla radial."""

from itertools import product
from math import isclose, pi

import pytest

from volumen.modelo import LIMITES, REFINAMIENTOS, muestra, particion, suma_riemann, volumen_exacto


def test_volumen_exacto():
    """Compara fórmula cerrada, área por altura y 3π/8. Devuelve None."""
    area = (pi * 2**2 - pi * 1**2) / 8
    assert isclose(volumen_exacto(), area * (2 - 1))
    assert isclose(volumen_exacto(), 3 * pi / 8)


@pytest.mark.parametrize("n", (3, 4, 6, 8, 16, 24, 32))
def test_suma(n):
    """Compara la suma para n subdivisiones con la forma cerrada. Devuelve None."""
    assert isclose(suma_riemann(n), (1.5 - 0.2 / n) * pi / 4, rel_tol=1e-12)


def test_anclas_y_convergencia():
    """Comprueba anclas redondeadas y errores decrecientes. Devuelve None."""
    assert abs(suma_riemann(3) - 1.1257) < 1e-4
    assert abs(suma_riemann(32) - 1.1732) < 1e-4
    errores = [3 * pi / 8 - suma_riemann(n) for n in REFINAMIENTOS]
    assert all(a > b > 0 for a, b in zip(errores, errores[1:]))
    assert errores[-1] < 0.005


def test_muestreo():
    """Contrasta cada muestra con el 30 % radial y los puntos medios. Devuelve None."""
    n = 3
    ejes = particion(n)
    for eje, (a, b) in zip(ejes, LIMITES):
        assert eje == pytest.approx([a + i * (b - a) / n for i in range(n + 1)])
    intervalos = [list(zip(eje[:-1], eje[1:])) for eje in ejes]
    for caja in product(*intervalos):
        (a, b), (alfa, beta), (c, d) = caja
        assert muestra(caja) == pytest.approx((a + 0.3 * (b - a),
                                              (alfa + beta) / 2, (c + d) / 2))


def test_integrando():
    """Comprueba el uso de las tres coordenadas en una función. Devuelve None."""
    assert suma_riemann(1, sumatoria) == pytest.approx(
        1.3 * (1.3 + 7 * pi / 24 + 1.5) * pi / 4
    )


def sumatoria(r, theta, z):
    """Suma los valores numéricos r, theta y z para la prueba. Devuelve escalar."""
    return r + theta + z
