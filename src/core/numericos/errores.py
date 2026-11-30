"""Errores absolutos, representación float y propagación de primer orden."""

import math
import sys
from dataclasses import dataclass
from fractions import Fraction

from src.core.exact_math import parsear_fraccion
from src.core.numericos.expresiones import numero_real


TIPOS_ERROR = (
    ("Inherente", "Incertidumbre presente en el dato original; una medición de 2.50 m puede tener resolución de 0.01 m."),
    ("Redondeo", "Al guardar 1/3 con cifras finitas se obtiene una aproximación."),
    ("Truncamiento", "Cortar una serie numérica, por ejemplo sin(x)≈x, omite términos posteriores."),
    ("Overflow", "Un cálculo supera el máximo representable del tipo float."),
    ("Underflow", "Una magnitud no nula cae por debajo de la precisión representable y puede llegar a cero."),
    ("Modelo", "Una ecuación simplifica el fenómeno: ignorar la resistencia del aire altera la predicción."),
)


@dataclass(frozen=True)
class MedicionError:
    verdadero: Fraction
    aproximado: Fraction
    absoluto: Fraction
    relativo: Fraction | None
    porcentual: Fraction | None


@dataclass(frozen=True)
class Propagacion:
    x: float
    delta_x: float
    fx: float
    derivada: float
    delta_aproximado: float
    delta_real: float
    diferencia: float
    expresion: str = "sin(x) + x**2"
    derivada_str: str = "cos(x) + 2*x"


@dataclass(frozen=True)
class PasoMaclaurin:
    termino: int
    valor_termino: float
    aproximacion: float
    error_verdadero_pct: float
    error_aproximado_pct: float | None


@dataclass(frozen=True)
class ResultadoMaclaurin:
    x: float
    verdadero: float
    tolerancia_pct: float
    pasos: tuple[PasoMaclaurin, ...]
    convergio: bool


@dataclass(frozen=True)
class RepresentacionFloat:
    suma: float
    comparacion: bool
    epsilon: float
    fuente_epsilon: str
    overflow: float
    underflow: float
    maximo: float
    minimo_normal: float


def calcular_errores(texto_verdadero: str, texto_aproximado: str) -> MedicionError:
    """Calcula errores exactos y deja indefinido el relativo si xv=0."""
    try:
        verdadero = parsear_fraccion(texto_verdadero.strip())
        aproximado = parsear_fraccion(texto_aproximado.strip())
    except (ValueError, ZeroDivisionError, OverflowError) as error:
        raise ValueError("Escribe valores verdaderos y aproximados numéricos.") from error
    absoluto = abs(verdadero - aproximado)
    relativo = absoluto / abs(verdadero) if verdadero else None
    porcentual = relativo * 100 if relativo is not None else None
    return MedicionError(verdadero, aproximado, absoluto, relativo, porcentual)


def calcular_propagacion(
    texto_x: str, texto_delta: str, expresion: str = "sin(x) + x**2"
) -> Propagacion:
    """Compara el diferencial lineal df = f'(x)·Δx con el cambio real f(x+Δx)-f(x)."""
    x = numero_real(texto_x, "x")
    delta = numero_real(texto_delta, "Δx")
    expr_limpia = expresion.strip() or "sin(x) + x**2"
    try:
        if expr_limpia == "sin(x) + x**2":
            fx = math.sin(x) + x * x
            derivada = math.cos(x) + 2 * x
            fx_delta = math.sin(x + delta) + (x + delta) ** 2
            deriv_str = "cos(x) + 2*x"
        else:
            from src.core.numericos.newton_raphson import compilar_expresion_sympy, evaluar_sympy

            f_sym, df_sym = compilar_expresion_sympy(expr_limpia)
            fx = evaluar_sympy(f_sym, x)
            derivada = evaluar_sympy(df_sym, x)
            fx_delta = evaluar_sympy(f_sym, x + delta)
            deriv_str = str(df_sym)
        aproximado = derivada * delta
        real = fx_delta - fx
        diferencia = abs(aproximado - real)
    except (ArithmeticError, OverflowError) as error:
        raise ValueError("x o Δx producen un resultado fuera del rango float.") from error
    if not all(math.isfinite(item) for item in (fx, derivada, aproximado, real, diferencia)):
        raise ValueError("x o Δx producen un resultado fuera del rango float.")
    return Propagacion(x, delta, fx, derivada, aproximado, real, diferencia, expr_limpia, deriv_str)


def serie_maclaurin_exp(
    texto_x: str, texto_tolerancia_pct: str, max_terminos: int = 50, texto_verdadero: str = ""
) -> ResultadoMaclaurin:
    """Aproxima e^x mediante serie de Maclaurin agregando un término a la vez hasta εₐ < εₛ."""
    x = numero_real(texto_x, "x")
    tol = numero_real(texto_tolerancia_pct, "Tolerancia εₛ (%)")
    if tol <= 0:
        raise ValueError("La tolerancia εₛ (%) debe ser positiva.")
    verdadero = numero_real(texto_verdadero, "Valor verdadero") if texto_verdadero.strip() else math.exp(x)
    if verdadero == 0:
        raise ValueError("El valor verdadero no puede ser cero para calcular εₜ (%).")

    pasos: list[PasoMaclaurin] = []
    aprox = 0.0
    anterior = None
    termino_actual = 1.0
    convergio = False

    for k in range(max_terminos):
        if k > 0:
            termino_actual *= x / k
        aprox += termino_actual
        et_pct = abs((verdadero - aprox) / verdadero) * 100.0
        ea_pct = (
            None if anterior is None or aprox == 0.0
            else abs((aprox - anterior) / aprox) * 100.0
        )
        pasos.append(PasoMaclaurin(k + 1, termino_actual, aprox, et_pct, ea_pct))
        if ea_pct is not None and ea_pct < tol:
            convergio = True
            break
        anterior = aprox

    return ResultadoMaclaurin(x, verdadero, tol, tuple(pasos), convergio)


def representar_float() -> RepresentacionFloat:
    """Muestra fenómenos de doble precisión en la plataforma actual."""
    try:
        import numpy as np
    except ImportError:
        epsilon = sys.float_info.epsilon
        maximo = sys.float_info.max
        minimo = sys.float_info.min
        fuente = "sys.float_info.epsilon (NumPy no instalado)"
        overflow = maximo * 2
        underflow = minimo * epsilon / 4
    else:
        informacion = np.finfo(float)
        epsilon = float(informacion.eps)
        maximo = float(informacion.max)
        minimo = float(informacion.tiny)
        fuente = "numpy.finfo(float).eps"
        with np.errstate(over="ignore", under="ignore"):
            overflow = float(np.float64(maximo) * np.float64(2))
            underflow = float(np.float64(minimo) * np.float64(epsilon) / np.float64(4))
    return RepresentacionFloat(
        0.1 + 0.2, 0.1 + 0.2 == 0.3, epsilon, fuente,
        overflow, underflow, maximo, minimo,
    )
