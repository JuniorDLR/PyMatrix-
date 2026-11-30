"""Pruebas unitarias de los requisitos del Examen Final (Guía 1-131)."""

from fractions import Fraction
import pytest

from src.core.exact_math import crear_matriz, resolver_cramer
from src.core.teoremas_matrices import verificar_teorema
from src.core.numericos.biseccion import biseccion_programa7
from src.core.numericos.iterativos import comparar_metodos
from src.core.numericos.errores import calcular_propagacion, serie_maclaurin_exp


def test_cramer_2x2_y_singular():
    # Ejercicio 90: 3x1 - 4x2 = 15; -2x1 + 3x2 = -12
    A = crear_matriz([[3, -4], [-2, 3]])
    b = [Fraction(15), Fraction(-12)]
    sol, pasos = resolver_cramer(A, b)
    assert sol == [Fraction(-3), Fraction(-6)]
    assert any("VERIFICACIÓN EXITOSA" in p for p in pasos)

    # Ejercicio 92 (fracciones): 2x1 - 4x2 = 5; 4x1 + 12x2 = 15
    A2 = crear_matriz([[2, -4], [4, 12]])
    b2 = [Fraction(5), Fraction(15)]
    sol2, _ = resolver_cramer(A2, b2)
    assert sol2 == [Fraction(3), Fraction(1, 4)]

    # Matriz singular
    A_sing = crear_matriz([[1, 2], [2, 4]])
    with pytest.raises(ValueError, match="singular"):
        resolver_cramer(A_sing, [Fraction(1), Fraction(2)])


def test_teorema_traspuesta_escalar_suma():
    # Ejercicio 66: (r(A+B))^T = r(A^T + B^T)
    res = verificar_teorema(
        "traspuesta_escalar_suma",
        [["2", "-1"], ["0", "3"], ["-4", "5"]],
        [["-1", "4"], ["2", "-2"], ["1", "0"]],
        escalar="-2",
    )
    assert res.se_cumple


def test_biseccion_criterio_porcentual_guia():
    # Ejercicio 109: x^3 - 2x - 5 en [2, 3], εs = 0.01%
    res = biseccion_programa7("x**3 - 2*x - 5", "2", "3", "0.01", 100, criterio_error="relativo_pct")
    assert res.cumplio_tolerancia
    assert abs(float(res.raiz) - 2.094551) < 1e-3

    # Ejercicio 114: x^3 - x - 2 en [1, 2], εs = 1.5%, max 6 iteraciones
    res2 = biseccion_programa7("x**3 - x - 2", "1", "2", "1.5", 6, criterio_error="relativo_pct")
    assert len(res2.pasos) <= 6
    assert res2.cumplio_tolerancia


def test_iterativos_criterio_porcentual_guia():
    # Ejercicio 126: 10x1 + 2x2 - x3 = 27; -3x1 - 6x2 + 2x3 = -61.5; x1 + x2 + 5x3 = -21.5; εs = 5%
    comp = comparar_metodos(
        [["10", "2", "-1"], ["-3", "-6", "2"], ["1", "1", "5"]],
        ["27", "-61.5", "-21.5"],
        ["0", "0", "0"],
        "5",
        "50",
        reordenar=False,
        criterio="relativo_pct",
    )
    assert comp.seidel.estado == "tolerancia"
    assert comp.jacobi.estado == "tolerancia"
    assert len(comp.seidel.pasos[-1].errores_pct) == 3
    assert all(e < 5.0 for e in comp.seidel.pasos[-1].errores_pct)


def test_propagacion_libre_y_maclaurin():
    # Ejercicio 106: f(x) = x^3, x = 2.5, dx = 0.01
    prop = calcular_propagacion("2.5", "0.01", "x**3")
    assert abs(prop.derivada - 18.75) < 1e-9
    assert abs(prop.delta_aproximado - 0.1875) < 1e-9

    # Ejercicio 108: e^0.5 con εs = 0.05%
    mc = serie_maclaurin_exp("0.5", "0.05", texto_verdadero="1.648721")
    assert mc.convergio
    assert len(mc.pasos) == 6
    assert mc.pasos[-1].error_aproximado_pct < 0.05
