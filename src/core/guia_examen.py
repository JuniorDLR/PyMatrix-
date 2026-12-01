"""Catálogo completo de los 131 ejercicios de la Guía de Examen Final (III Corte).

Permite cargar cualquier ejercicio por su número (ej. '1', '12a', '50', '80', '126')
directamente en el módulo correspondiente de PyMatrix con sus datos y guía de defensa.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class EjercicioGuia:
    """Especificación de un ejercicio oficial de la guía de defensa."""

    codigo: str
    titulo: str
    modulo: str
    tipo: str
    formato: str = "fraccion"
    datos: dict[str, Any] = field(default_factory=dict)
    guia: str = ""


def _build_catalogo() -> dict[str, EjercicioGuia]:
    cat: dict[str, EjercicioGuia] = {}

    def reg(
        codigo: str,
        titulo: str,
        modulo: str,
        tipo: str,
        datos: dict[str, Any],
        guia: str,
        formato: str = "fraccion",
        alias: tuple[str, ...] = (),
    ) -> None:
        ej = EjercicioGuia(
            codigo=codigo,
            titulo=titulo,
            modulo=modulo,
            tipo=tipo,
            formato=formato,
            datos=datos,
            guia=guia,
        )
        cat[codigo.lower()] = ej
        for al in alias:
            cat[al.lower()] = ej

    # =========================================================================
    # UNIDAD I · Sistemas de ecuaciones y operaciones por filas (1 al 11)
    # =========================================================================
    sistemas_1_11 = {
        "1": ([[1, 2, 1, -6], [4, -2, -1, -4], [2, -1, 3, 19]], "Resuelve por Gauss-Jordan y verifica Ax = b."),
        "2": ([[1, 2, -3, 16], [3, 1, -1, 1], [2, -3, -4, 3]], "Resuelve por Gauss-Jordan y verifica Ax = b."),
        "3": ([[2, 3, 1, 1], [5, 3, 4, 2], [1, 1, -1, 1]], "Clasifica consistencia (única/infinitas/ninguna) y resuelve por filas."),
        "4": ([[3, 1, -1, 1], [1, -1, 2, 3], [2, 1, 1, 2]], "Clasifica consistencia y resuelve con operaciones elementales por filas."),
        "5": ([[2, 1, 1, 2], [1, -1, 2, 4], [3, 1, -1, 1]], "Clasifica consistencia y resuelve con operaciones elementales por filas."),
        "6": ([[2, -1, 1, 3], [1, 1, 1, 6], [1, 2, -1, 2]], "Clasifica consistencia y resuelve con operaciones elementales por filas."),
        "7": ([[1, 2, -1, 3], [2, 4, -2, 5], [1, -1, 1, 2]], "Observa la fila de contradicción 0 = k en la RREF (inconsistente)."),
        "8": ([[1, 5, 7], [-2, -7, -5]], "Sistema 2×2 resuelto sobre la matriz aumentada [A | b]."),
        "9": ([[3, 6, -3], [5, 7, 10]], "Sistema 2×2 resuelto sobre la matriz aumentada [A | b]."),
        "10": ([[1, 2, -13], [3, -2, 1]], "Intersección de las dos rectas: la solución (x₁, x₂) es el punto común."),
        "11": ([[1, 2, 4], [1, -1, 1]], "Intersección de x₁ + 2x₂ = 4 y x₁ − x₂ = 1 → punto (2, 1) en el primer cuadrante."),
    }
    for num, (mat, nota) in sistemas_1_11.items():
        reg(
            num,
            f"Ej. {num} · Sistema lineal por Gauss-Jordan",
            "gauss",
            "gauss_sistema",
            {"matriz": mat, "metodo": "Gauss-Jordan"},
            f"{nota}\n• Revisa 'Visualización Paso a Paso' para explicar cada operación elemental y 'Detalle de Operaciones' para la comprobación Ax = b.",
        )

    # =========================================================================
    # UNIDAD I · Forma escalonada (REF) vs reducida (RREF) (12 al 13)
    # =========================================================================
    nota_12 = (
        "CLASIFICACIÓN COMPLETA DEL EJERCICIO 12:\n"
        "• a) RREF (escalonada reducida): pivotes iguales a 1, escalera estricta a la derecha y ceros arriba y abajo de cada pivote.\n"
        "• b) RREF (escalonada reducida): pivotes 1 en cols 1, 2 y 4; ceros arriba y abajo de cada pivote.\n"
        "• c) NI SIQUIERA ESCALONADA: la fila 3 es de puros ceros y está encima de la fila 4 no nula.\n"
        "• d) SOLO ESCALONADA (REF): los pivotes (1, 2, 3, 4) no son todos 1 y encima de los pivotes de cols 4 y 5 no hay ceros.\n"
        "• e) SOLO ESCALONADA (REF): los pivotes son 1, pero encima de los pivotes de cols 3 y 5 hay entradas distintas de cero."
    )
    ej12_mats = {
        "12a": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 1]],
        "12b": [[1, 0, 1, 0], [0, 1, 1, 0], [0, 0, 0, 1]],
        "12c": [[1, 0, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 1]],
        "12d": [[1, 1, 0, 1, 1], [0, 2, 0, 2, 2], [0, 0, 0, 3, 3], [0, 0, 0, 0, 4]],
        "12e": [[0, 1, 1, 1, 1], [0, 0, 1, 1, 1], [0, 0, 0, 0, 1], [0, 0, 0, 0, 0]],
    }
    reg("12", "Ej. 12 · Análisis REF vs RREF (incisos a–e)", "gauss", "gauss_rref_analisis",
        {"matriz": ej12_mats["12d"], "resolver": True}, nota_12)
    for sub, mat in ej12_mats.items():
        reg(sub, f"Ej. {sub} · Análisis REF vs RREF", "gauss", "gauss_rref_analisis",
            {"matriz": mat, "resolver": True}, nota_12)

    nota_13 = (
        "CLASIFICACIÓN COMPLETA DEL EJERCICIO 13:\n"
        "• a) RREF (escalonada reducida): fila de ceros al fondo, pivotes iguales a 1 en cols 1 y 2 con ceros arriba/abajo.\n"
        "• b) SOLO ESCALONADA (REF): el pivote de la fila 2 vale 2 (debe ser 1 para ser RREF).\n"
        "• c) NI SIQUIERA ESCALONADA: la fila 1 es de ceros y aparece arriba de filas no nulas."
    )
    ej13_mats = {
        "13a": [[1, 0, 1, 1], [0, 1, 1, 1], [0, 0, 0, 0]],
        "13b": [[1, 0, 0, 0], [0, 2, 0, 0], [0, 0, 1, 1]],
        "13c": [[0, 0, 0, 0], [1, 2, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
    }
    reg("13", "Ej. 13 · Análisis REF vs RREF (incisos a–c)", "gauss", "gauss_rref_analisis",
        {"matriz": ej13_mats["13b"], "resolver": True}, nota_13)
    for sub, mat in ej13_mats.items():
        reg(sub, f"Ej. {sub} · Análisis REF vs RREF", "gauss", "gauss_rref_analisis",
            {"matriz": mat, "resolver": True}, nota_13)

    # =========================================================================
    # UNIDAD I · Reducción a RREF, pivotes y solución paramétrica (14 al 27)
    # =========================================================================
    sistemas_14_27 = {
        "14": ([[1, 2, 4, 8], [2, 4, 6, 8], [3, 6, 9, 12]],
               "Posiciones pivote: (1,1) y (2,3). Columnas pivote de la matriz 3×4: columnas 1 y 3 (y columna 4 también tendría pivote si se reduce como matriz ordinaria: RREF tiene pivotes en (1,1), (2,3) y (3,4))."),
        "15": ([[1, 2, 4, 5], [2, 4, 5, 4], [4, 5, 4, 2]],
               "Posiciones pivote: (1,1), (2,2) y (3,3). Columnas pivote: 1, 2 y 3."),
        "16": ([[1, -3, -5, 0], [0, 1, 1, 3]],
               "Matriz aumentada 2×4: x₁ y x₂ son básicas (cols pivote 1 y 2); x₃ es variable libre."),
        "17": ([[0, 0, 0, 1, 1, 2], [1, 2, 3, 4, 5, 10], [0, 1, 1, 1, 1, 3], [0, 0, 1, 2, 3, 4]],
               "5 incógnitas (x₁..x₅). Identifica básicas (con pivote), libres (sin pivote), consistencia y solución paramétrica."),
        "18": ([[1, 1, 1, 1, 1, 5], [1, 1, 1, 1, 1, 5], [0, 0, 1, 2, 1, 3], [0, 0, 0, 1, 1, 2]],
               "Las ecuaciones 1 y 2 son idénticas → genera una fila de ceros y dos variables libres."),
        "19": ([[1, 1, 1, 1, 1, 5], [0, 1, 2, 1, 0, 4], [0, 0, 1, 2, 1, 3], [0, 0, 0, 1, 1, 2]],
               "4 pivotes para 5 variables → consistente indeterminado con x₅ libre."),
        "20": ([[1, 1, 1, 1, 6], [2, 2, 2, 2, 12], [1, -1, 1, -1, 0], [3, 1, 2, 1, 10]],
               "Revisa las tarjetas inferiores para leer directamente variables básicas, libres y solución parametrizada."),
        "21": ([[1, 2, 1, 0, 1, 3], [2, 4, 0, 1, 2, 6], [1, 2, 1, 1, 1, 4], [3, 6, 2, 1, 4, 9]],
               "Observa que x₂ carece de pivote (variable libre) mientras x₁, x₃, x₄ son básicas."),
        "22": ([[1, 0, 2, 1, 3, 4], [0, 1, 1, 2, 1, 3], [2, 0, 4, 2, 6, 8], [1, 1, 3, 3, 4, 7]],
               "Ecuaciones 3 y 4 son combinaciones de las dos primeras → múltiples variables libres."),
        "23": ([[1, 2, 3, 0, 1, 4], [2, 4, 6, 0, 2, 8], [1, 2, 3, 0, 1, 5]],
               "Nota que x₄ tiene coeficiente 0. Entre ec. 1 (=4) y ec. 3 (=5) surge 0 = 1 → Sistema INCONSISTENTE."),
        "24": ([[1, 2, 0, 1, 1, 4], [0, 1, 1, 0, 0, 2], [0, 0, 1, 1, -1, 3], [0, 0, 0, 1, 2, 5], [0, 0, 0, 0, 1, 1]],
               "Matriz triangular superior 5×5 con 5 pivotes → solución única (ninguna variable libre)."),
        "25": ([[1, 2, 1, 0, 3, 6], [2, 4, 2, 0, 6, 12], [1, 0, -1, 1, 0, 0], [0, 1, 1, 1, 0, 3], [2, 2, 1, 1, 3, 5]],
               "Revisa en la RREF si aparece fila contradictoria [0 0 0 0 0 | k≠0] para justificar inconsistencia."),
        "26": ([[1, 2, 1, -1, 5], [2, 4, 3, 1, 14], [1, 2, 2, 2, 9]],
               "Sistema de 3 ecuaciones y 4 variables: consistente con infinitas soluciones parametrizadas."),
        "27": ([[1, -2, -1, 3, 0], [-2, 4, 5, -5, 3], [3, -6, -6, 8, 2]],
               "Analiza la última fila de la RREF para decidir consistencia y justificar tu respuesta."),
    }
    for num, (mat, nota) in sistemas_14_27.items():
        reg(num, f"Ej. {num} · RREF, pivotes y solución general", "gauss", "gauss_sistema",
            {"matriz": mat, "metodo": "Gauss-Jordan"}, nota)

    # =========================================================================
    # UNIDAD I · Forma matricial Ax=b y producto Av (28 al 33)
    # =========================================================================
    axb_28_30 = {
        "28": ([[3, 2, -1], [-1, 0, 4], [0, 2, 3]], [5, 2, -1]),
        "29": ([[1, -1, 0], [2, 1, 1], [0, 1, -1]], [1, 2, 0]),
        "30": ([[1, 1, 0], [2, -1, 1], [0, 1, 2]], [3, 4, 3]),
    }
    for num, (A, b) in axb_28_30.items():
        reg(
            num,
            f"Ej. {num} · Forma matricial Ax = b",
            "matrices",
            "mat_axb_resolver",
            {"A": A, "b": b},
            "En el panel derecho ya tienes impresa explícitamente la matriz de coeficientes A, el vector incógnita x = [x₁, x₂, x₃]ᵀ, el vector b y la solución.",
        )

    av_31_33 = {
        "31": ([[1, 2, 0], [-1, 3, 2], [2, 0, -1]], [2, -1, 3]),
        "32": ([["1/2", "0", "1/3"], ["0", "1/2", "1/3"], ["1/3", "1/3", "0"]], [1, 1, 1]),
        "33": ([[2, 1, -1], [1, 1, 0], [0, 1, 1]], [1, 2, 1]),
    }
    for num, (A, v) in av_31_33.items():
        reg(
            num,
            f"Ej. {num} · Producto Av y combinación lineal",
            "matrices",
            "mat_ax_producto",
            {"A": A, "v": v},
            "Interpretación:\n• a) Resultado numérico al final del panel.\n• b) Sí: por definición, A·v siempre es combinación lineal de las columnas de A con los componentes de v como escalares.\n• c) Ver la línea 'Interpretación: Combinación Lineal de Columnas de A'.",
        )

    # =========================================================================
    # UNIDAD I · Operaciones vectoriales y Combinación Lineal (34 al 43)
    # =========================================================================
    reg(
        "34",
        "Ej. 34 · Calcula u + v y u − 2v (incisos a y b)",
        "vectores",
        "vec_ej34",
        {"u": [-1, 2], "v": [-3, -1], "extra": ([3, 2], [2, -1])},
        "Se muestran u + v y u − 2v para a) u=[-1,2], v=[-3,-1] y también el resumen para b) u=[3,2], v=[2,-1]. Puedes usar '34a' o '34b' por separado.",
        alias=("34a",),
    )
    reg(
        "34b",
        "Ej. 34b · Calcula u + v y u − 2v para u=[3,2], v=[2,-1]",
        "vectores",
        "vec_ej34",
        {"u": [3, 2], "v": [2, -1], "extra": None},
        "Se ejecutó primero u + v y luego la combinación lineal 1·u + (−2)·v = u − 2v.",
    )

    reg(
        "35",
        "Ej. 35 · Ecuación vectorial a sistema lineal",
        "vectores",
        "vec_comb",
        {"vectores": [[3, -2, 8], [5, 0, -9]], "b": [2, -3, 8]},
        "Sistema equivalente:\n  3x₁ + 5x₂ = 2\n  −2x₁ + 0x₂ = −3\n  8x₁ − 9x₂ = 8\nRevisa en el diagnóstico si es consistente.",
    )
    reg(
        "36",
        "Ej. 36 · Ecuación vectorial homogénea en ℝ²",
        "vectores",
        "vec_indep",
        {"vectores": [[3, -2], [7, 3], [-2, 1]]},
        "Sistema homogéneo equivalente:\n  3x₁ + 7x₂ − 2x₃ = 0\n  −2x₁ + 3x₂ + x₃ = 0\nComo hay 3 vectores en ℝ² (k > n), hay variable libre → SÍ existen infinitas soluciones distintas de la trivial.",
    )
    reg(
        "37",
        "Ej. 37 · Sistema homogéneo a ecuación vectorial",
        "vectores",
        "vec_indep",
        {"vectores": [[0, 4, -1], [1, 6, 3], [5, -1, -8]]},
        "Ecuación vectorial equivalente:\n  x₁·[0, 4, −1]ᵀ + x₂·[1, 6, 3]ᵀ + x₃·[5, −1, −8]ᵀ = [0, 0, 0]ᵀ.",
    )
    reg(
        "38",
        "Ej. 38 · Sistema no homogéneo a ecuación vectorial",
        "vectores",
        "vec_comb",
        {"vectores": [[3, -2, 5], [-2, -7, 4], [4, 5, -3]], "b": [3, 1, 2]},
        "Ecuación vectorial equivalente:\n  x₁·[3, −2, 5]ᵀ + x₂·[−2, −7, 4]ᵀ + x₃·[4, 5, −3]ᵀ = [3, 1, 2]ᵀ.",
    )

    comb_39_42 = {
        "39": ([[1, 0, -2], [-4, 3, 8], [2, 5, -4]], [3, -7, -3]),
        "40": ([[1, -2, 0], [0, 1, 2], [5, -6, 8]], [2, -1, 6]),
        "41": ([[1, -2, 0], [0, 1, 2], [5, -6, 8]], [2, -1, 6]),
        "42": ([[1, 0, 1], [-2, 3, -2], [-6, 7, 5]], [11, -5, 9]),
    }
    for num, (vecs, b) in comb_39_42.items():
        reg(
            num,
            f"Ej. {num} · ¿Es b combinación lineal?",
            "vectores",
            "vec_comb",
            {"vectores": vecs, "b": b},
            "Lee la sección 4 del reporte: si el sistema [v₁ v₂ v₃ | b] es consistente, b SÍ es combinación lineal; si aparece 0 = k (k≠0), NO lo es.",
        )

    reg(
        "43",
        "Ej. 43 · Valor de h para que y ∈ Gen{v₁, v₂, v₃}",
        "vectores",
        "vec_comb",
        {"vectores": [[1, -1, -2], [5, -4, -7], [-3, 1, 0]], "b": [-4, 3, 5]},
        "DESPEJE ALGEBRAICO DEL PARÁMETRO h:\n"
        "1. Matriz aumentada: [1  5 −3 | −4 ; −1 −4  1 | 3 ; −2 −7  0 | h]\n"
        "2. F₂ ← F₂ + F₁  ⇒  [0  1 −2 | −1]  ;  F₃ ← F₃ + 2F₁  ⇒  [0  3 −6 | h − 8]\n"
        "3. F₃ ← F₃ − 3F₂ ⇒  [0  0  0 | (h − 8) − 3(−1)] = [0  0  0 | h − 5]\n"
        "► Para que el sistema sea consistente no debe haber contradicción: h − 5 = 0  ⇒  h = 5.\n"
        "(En la cuadrícula se evaluó con h = 5 comprobando que efectivamente sí pertenece al generado).",
    )

    # =========================================================================
    # UNIDAD I · Independencia lineal y planos (44 al 49)
    # =========================================================================
    u44, v44, w44, z44 = [3, 2, -4], [-6, 1, 7], [0, -5, 2], [3, 7, -5]
    nota_44 = "Con dos vectores basta ver si uno es múltiplo escalar del otro (o si tienen 2 pivotes en RREF): a) {u,v} L.I., b) {u,w} L.I., c) {u,z} L.I."
    reg("44", "Ej. 44 · Independencia lineal a) {u,v}, b) {u,w}, c) {u,z}", "vectores", "vec_indep",
        {"vectores": [u44, v44]}, nota_44 + "\n(Usa '44a', '44b' o '44c' para cargar cada par).", alias=("44a",))
    reg("44b", "Ej. 44b · Independencia de {u, w}", "vectores", "vec_indep", {"vectores": [u44, w44]}, nota_44)
    reg("44c", "Ej. 44c · Independencia de {u, z}", "vectores", "vec_indep", {"vectores": [u44, z44]}, nota_44)

    nota_45 = "Resumen Ej. 45: d) {v,w} L.I., e) {v,z} L.I., f) {w,z} L.I. (ningún par es múltiplo escalar entre sí; cada par tiene 2 pivotes)."
    reg("45", "Ej. 45 · Independencia lineal d) {v,w}, e) {v,z}, f) {w,z}", "vectores", "vec_indep",
        {"vectores": [v44, w44]}, nota_45 + "\n(Usa '45d', '45e' o '45f' para cargar cada par).", alias=("45d", "45a"))
    reg("45e", "Ej. 45e · Independencia de {v, z}", "vectores", "vec_indep", {"vectores": [v44, z44]}, nota_45, alias=("45b",))
    reg("45f", "Ej. 45f · Independencia de {w, z}", "vectores", "vec_indep", {"vectores": [w44, z44]}, nota_45, alias=("45c",))

    reg(
        "46",
        "Ej. 46 · Independencia lineal de polinomios",
        "vectores",
        "vec_indep",
        {"vectores": [[0, 1, -2], [0, -4, 1], [0, -7, 8]]},
        "REPRESENTACIÓN EN COORDENADAS (base estándar {1, x, x²}):\n"
        "• p₁(x) = 0 + 1x − 2x²  → v₁ = [0, 1, −2]ᵀ\n"
        "• p₂(x) = 0 − 4x + 1x²  → v₂ = [0, −4, 1]ᵀ\n"
        "• p₃(x) = 0 − 7x + 8x²  → v₃ = [0, −7, 8]ᵀ\n"
        "Como solo hay 2 pivotes para 3 polinomios (subespacio Gen{x, x²} de dim 2), son LINEALMENTE DEPENDIENTES.",
    )
    reg("47", "Ej. 47 · Independencia de v₁ y v₂", "vectores", "vec_indep",
        {"vectores": [[1, 2, 0], [0, 3, 1]]}, "2 vectores con 2 pivotes (no son múltiplos) → Linealmente Independientes.")
    reg("48", "Ej. 48 · Independencia de familia de 3 vectores en ℝ³", "vectores", "vec_indep",
        {"vectores": [[1, -1, 0], [1, 1, 2], [1, 0, 1]]}, "Observa la RREF: v₃ = (1/2)v₁ + (1/2)v₂ → solo 2 pivotes, Linealmente Dependientes.")
    reg(
        "49",
        "Ej. 49 · Intersección de dos planos en ℝ³",
        "gauss",
        "gauss_sistema",
        {"matriz": [[1, 4, -5, 0], [2, -1, 8, 9]], "metodo": "Gauss-Jordan"},
        "Los vectores normales no son paralelos → los dos planos SÍ se intersecan en una recta en ℝ³ (solución paramétrica con x₃ libre).",
    )

    # =========================================================================
    # UNIDAD I · Problemas de aplicación (50 al 60)
    # =========================================================================
    problemas_50_60 = {
        "50": (
            [[30, 40, 240], [600, 380, 2824]],
            "PLANTEAMIENTO DEL MODELO:\n"
            "• Variables: x₁ = días de operación de la mina 1; x₂ = días de operación de la mina 2.\n"
            "• a) 5v₁ = 5·(30, 600) = (150, 3000): producción de la mina 1 en 5 días (150 t de cobre y 3 000 kg de plata).\n"
            "• b) Ecuación vectorial: x₁·[30, 600]ᵀ + x₂·[40, 380]ᵀ = [240, 2824]ᵀ.\n"
            "• Clasificación: Sistema NO homogéneo (b ≠ 0); vectores v₁ y v₂ LINEALMENTE INDEPENDIENTES (2 pivotes).\n"
            "• c) Solución exacta: x₁ = 544/315 ≈ 1.7270 días (mina 1) y x₂ = 494/105 ≈ 4.7048 días (mina 2).",
        ),
        "51": (
            [[2, 0, -1, 0, 0], [3, 0, 0, -2, 0], [0, 1, 0, -1, 0]],
            "PLANTEAMIENTO (Balanceo Al₂O₃ + C → Al + CO₂):\n"
            "• Variables: x₁(Al₂O₃), x₂(C), x₃(Al), x₄(CO₂). Orden de átomos: [Al, O, C]ᵀ.\n"
            "• Ecuación vectorial: x₁[2,3,0]ᵀ + x₂[0,0,1]ᵀ − x₃[1,0,0]ᵀ − x₄[0,2,1]ᵀ = [0,0,0]ᵀ.\n"
            "• Sistema HOMOGÉNEO; 4 vectores en ℝ³ → LINEALMENTE DEPENDIENTES (x₄ libre).\n"
            "• Solución entera mínima (tomando x₄ = 3): x₁ = 2, x₂ = 3, x₃ = 4, x₄ = 3  ⇒  2 Al₂O₃ + 3 C → 4 Al + 3 CO₂.",
        ),
        "52": (
            [[1, 0, -3, 0, 0, 0], [1, 8, -5, -2, 0, 0], [1, 6, -6, 0, -1, 0], [3, 7, -7, -1, -2, 0]],
            "PLANTEAMIENTO (Alka-Seltzer: x₁ NaHCO₃ + x₂ H₃C₆H₅O₇ → x₃ Na₃C₆H₅O₇ + x₄ H₂O + x₅ CO₂):\n"
            "• Átomos [Na, H, C, O]ᵀ (nota: H₃C₆H₅O₇ tiene 8 H):\n"
            "  Na: x₁ − 3x₃ = 0 | H: x₁ + 8x₂ − 5x₃ − 2x₄ = 0 | C: x₁ + 6x₂ − 6x₃ − x₅ = 0 | O: 3x₁ + 7x₂ − 7x₃ − x₄ − 2x₅ = 0.\n"
            "• Sistema HOMOGÉNEO; 5 vectores en ℝ⁴ → LINEALMENTE DEPENDIENTES (x₅ libre).\n"
            "• Solución entera mínima (x₅ = 3): x₁ = 3, x₂ = 1, x₃ = 1, x₄ = 3, x₅ = 3.",
        ),
        "53": (
            [[3, 0, -2, 0, 0, 0], [1, 3, -1, 0, -2, 0], [0, 1, 0, -1, 0, 0], [0, 1, 0, 0, -1, 0]],
            "PLANTEAMIENTO (Lluvia ácida: x₁ H₃O⁺ + x₂ CaCO₃ → x₃ H₂O + x₄ Ca²⁺ + x₅ CO₂):\n"
            "• Vectores [H, O, Ca, C]ᵀ: H₃O⁺=[3,1,0,0]ᵀ, CaCO₃=[0,3,1,1]ᵀ, H₂O=[2,1,0,0]ᵀ, Ca²⁺=[0,0,1,0]ᵀ, CO₂=[0,2,0,1]ᵀ.\n"
            "• Sistema HOMOGÉNEO; 5 vectores en ℝ⁴ → LINEALMENTE DEPENDIENTES (x₅ libre).\n"
            "• Mínimos enteros positivos (x₅ = 1): x₁ = 2, x₂ = 1, x₃ = 3, x₄ = 1, x₅ = 1.\n"
            "• Carga eléctrica: reactivos 2(+1) + 1(0) = +2; productos 3(0) + 1(+2) + 1(0) = +2 ✓.",
        ),
        "54": (
            [[2, 0, -1, 0, 0], [3, 0, 0, -1, 0], [0, 2, -3, -2, 0], [0, 1, -3, 0, 0]],
            "PLANTEAMIENTO (x₁ B₂S₃ + x₂ H₂O → x₃ H₃BO₃ + x₄ H₂S):\n"
            "• Átomos [B, S, H, O]ᵀ: 2x₁−x₃=0, 3x₁−x₄=0, 2x₂−3x₃−2x₄=0, x₂−3x₃=0.\n"
            "• Sistema HOMOGÉNEO; vectores LINEALMENTE DEPENDIENTES (3 pivotes para 4 variables, x₄ libre).\n"
            "• Mínimos enteros positivos (x₄ = 3): x₁ = 1, x₂ = 6, x₃ = 2, x₄ = 3  ⇒  B₂S₃ + 6 H₂O → 2 H₃BO₃ + 3 H₂S.",
        ),
        "55": (
            [[1, 0, -6, 0, 0], [0, 2, -12, 0, 0], [2, 1, -6, -2, 0]],
            "PLANTEAMIENTO (Fotosíntesis: x₁ CO₂ + x₂ H₂O → x₃ C₆H₁₂O₆ + x₄ O₂):\n"
            "• Átomos [C, H, O]ᵀ: x₁ − 6x₃ = 0, 2x₂ − 12x₃ = 0, 2x₁ + x₂ − 6x₃ − 2x₄ = 0.\n"
            "• Sistema HOMOGÉNEO; 4 vectores en ℝ³ → LINEALMENTE DEPENDIENTES (x₄ libre).\n"
            "• Mínimos enteros positivos (x₄ = 6): x₁ = 6, x₂ = 6, x₃ = 1, x₄ = 6  ⇒  6 CO₂ + 6 H₂O → C₆H₁₂O₆ + 6 O₂.",
        ),
        "56": (
            [[1, -1, 0, 0, 0, 0, -50], [1, 0, -1, 0, 0, 0, -40], [0, 1, -1, 1, -1, 0, 0],
             [0, 0, 0, 0, 1, -1, 60], [0, 0, 0, 1, 0, -1, 50]],
            "PLANTEAMIENTO (Red de flujo, entradas = salidas en cada nodo):\n"
            "• Nodo A: 30 + x₂ = 80 + x₁ ⇒ x₁ − x₂ = −50\n"
            "• Nodo E: 60 + x₁ = 20 + x₃ ⇒ x₁ − x₃ = −40\n"
            "• Nodo B: x₃ + x₅ = x₂ + x₄ ⇒ x₂ − x₃ + x₄ − x₅ = 0\n"
            "• Nodo C: 100 + x₆ = 40 + x₅ ⇒ x₅ − x₆ = 60\n"
            "• Nodo D: 40 + x₄ = 90 + x₆ ⇒ x₄ − x₆ = 50\n"
            "• Sistema NO homogéneo; columnas LINEALMENTE DEPENDIENTES (variables libres x₁ ≥ 0, x₆ ≥ 0).\n"
            "• a) Patrón general: x₂ = x₁ + 50, x₃ = x₁ + 40, x₄ = x₆ + 50, x₅ = x₆ + 60 (con x₁, x₆ ≥ 0).\n"
            "• b) Flujos mínimos (cuando x₁ = 0 y x₆ = 0): x₂ = 50, x₃ = 40, x₄ = 50, x₅ = 60.",
        ),
        "57": (
            [[110, 130, 295], [4, 3, 9], [20, 18, 48], [2, 5, 8]],
            "PLANTEAMIENTO (Mezcla de cereales):\n"
            "• Variables: x₁ = porciones de Cheerios; x₂ = porciones de Quaker 100% Natural.\n"
            "• a) Ecuación vectorial: x₁[110, 4, 20, 2]ᵀ + x₂[130, 3, 18, 5]ᵀ = [295, 9, 48, 8]ᵀ.\n"
            "• Sistema NO homogéneo; vectores LINEALMENTE INDEPENDIENTES (2 pivotes).\n"
            "• b) SÍ es posible preparar la mezcla exacta: x₁ = 3/2 = 1.5 porciones de Cheerios y x₂ = 1 porción de Quaker.",
        ),
        "58": (
            [["9/10", "-1/10", "-2/10", 0], ["-8/10", "9/10", "-4/10", 0], ["-1/10", "-8/10", "6/10", 0]],
            "PLANTEAMIENTO (Economía de Leontief: p₁ = Combustibles/Energía, p₂ = Manufactura, p₃ = Servicios):\n"
            "• a) Tabla de intercambio (columnas venden a filas C&E, M, S):\n"
            "     C&E: [0.10, 0.80, 0.10]ᵀ  |  M: [0.10, 0.10, 0.80]ᵀ  |  S: [0.20, 0.40, 0.40]ᵀ\n"
            "• b) Sistema (I − C)p = 0:  0.9p₁ − 0.1p₂ − 0.2p₃ = 0 ; −0.8p₁ + 0.9p₂ − 0.4p₃ = 0 ; −0.1p₁ − 0.8p₂ + 0.6p₃ = 0.\n"
            "• Sistema HOMOGÉNEO; columnas LINEALMENTE DEPENDIENTES (p₃ libre).\n"
            "• c) Con p₃ = 100: p₁ = (22/73)·100 = 2200/73 ≈ 30.14 y p₂ = (52/73)·100 = 5200/73 ≈ 71.23.",
        ),
        "59": (
            [[2, 3, 5, 180], [10, 8, 16, 600], [3, 4, 6, 240]],
            "PLANTEAMIENTO (Fábrica de muebles):\n"
            "• Variables: x₁ = sillas, x₂ = mesas, x₃ = escritorios.\n"
            "• Ecuaciones: Madera 2x₁+3x₂+5x₃=180 | Tornillos 10x₁+8x₂+16x₃=600 | Horas 3x₁+4x₂+6x₃=240.\n"
            "• Sistema NO homogéneo; columnas LINEALMENTE INDEPENDIENTES (solución única).",
        ),
        "60": (
            [[1, 1, 1, 12000], ["1/25", "3/50", "2/25", 780], [-2, 0, 1, 0]],
            "PLANTEAMIENTO (Inversión en 3 fondos):\n"
            "• Variables: x₁ = monto al 4 %, x₂ = monto al 6 %, x₃ = monto al 8 %.\n"
            "• Ecuaciones: x₁ + x₂ + x₃ = 12000 ; 0.04x₁ + 0.06x₂ + 0.08x₃ = 780 ; −2x₁ + x₃ = 0 (pues x₃ = 2x₁).\n"
            "• Sistema NO homogéneo; columnas LINEALMENTE INDEPENDIENTES → x₁ = $3 000, x₂ = $3 000, x₃ = $6 000.",
        ),
    }
    for num, (mat, nota) in problemas_50_60.items():
        reg(num, f"Problema {num} · Modelo aplicado (Gauss-Jordan)", "gauss", "gauss_sistema",
            {"matriz": mat, "metodo": "Gauss-Jordan"}, nota)

    # =========================================================================
    # UNIDAD II · Operaciones con matrices y propiedades (61 al 68)
    # =========================================================================
    prop_61_63 = {
        "61": ([[3, -2], [4, 1]], [2, -1], [1, 3]),
        "62": ([["1/2", "1/3"], ["-1/3", "1/2"]], [1, 0], [0, 1]),
        "63": ([[2, -1], [1, 3]], [1, 2], [3, -1]),
    }
    for num, (A, u, v) in prop_61_63.items():
        reg(num, f"Ej. {num} · Propiedad distributiva A(u+v) = Au + Av", "matrices", "mat_prop_aditiva",
            {"A": A, "u": u, "v": v},
            "El reporte muestra paso a paso: 1) u + v y A(u + v), 2) Au y Av por separado, 3) Au + Av y 4) verificación de igualdad.")

    reg(
        "64",
        "Ej. 64 · Operación matricial (A − (5/3)B)·C",
        "matrices",
        "mat_ops_64",
        {
            "A": [[3, -1], [0, -3], [5, 1]],
            "B": [[12, -6], [-9, 0], [0, 6]],
            "C": [[-3, -1, -5], [-2, 0, 1]],
            "escalar": "-5/3",
        },
        "Revisa 'Historial de Operaciones (Texto)' para ver cada operación intermedia: (5/3)B, M = A − (5/3)B y finalmente M·C.",
    )
    reg(
        "65",
        "Ej. 65 · Operación matricial A·(B − (1/2)C)",
        "matrices",
        "mat_ops_65",
        {
            "A": [[-1, 8, -3], [0, 10, -4]],
            "B": [[5, -6], [-1, 0], [0, 3]],
            "C": [[-2, 4], [0, 2], [-4, -6]],
            "escalar": "-1/2",
        },
        "Revisa 'Historial de Operaciones (Texto)' para ver cada paso intermedio: (1/2)C, M = B − (1/2)C y el producto final A·M.",
    )

    reg("66", "Ej. 66 · Verificar (r(A+B))ᵀ = r(Aᵀ+Bᵀ) con r = −2", "teoremas", "teorema",
        {"categoria": "Operaciones", "formula": "(k(A+B))ᵀ = k(Aᵀ+Bᵀ)",
         "A": [[2, -1], [0, 3], [-4, 5]], "B": [[-1, 4], [2, -2], [1, 0]], "k": "-2"},
        "Aquí k representa el escalar r = −2. El panel muestra A+B, r(A+B), (r(A+B))ᵀ, Aᵀ, Bᵀ, Aᵀ+Bᵀ y r(Aᵀ+Bᵀ).")
    reg("67", "Ej. 67 · Verificar (r(A+B))ᵀ = r(Aᵀ+Bᵀ) con r = 3", "teoremas", "teorema",
        {"categoria": "Operaciones", "formula": "(k(A+B))ᵀ = k(Aᵀ+Bᵀ)",
         "A": [[1, -2], [3, 4], [-1, 2]], "B": [[2, 1], [-3, 0], [5, -4]], "k": "3"},
        "Aquí k representa el escalar r = 3. Ambos miembros e intermedios se muestran exactos.")

    A68 = [[-1, 0, 2], [1, 3, -2], [0, 2, -3]]
    B68 = [[-2, 0, -3], [2, -2, -1], [3, 1, 0]]
    reg("68", "Ej. 68 · Calcula a) Aᵀ − AB y b) AB − Bᵀ", "matrices", "mat_ops_68",
        {"A": A68, "B": B68, "inciso": "ambos"},
        "En 'Historial de Operaciones (Texto)' tienes desglosados Aᵀ, Bᵀ, el producto AB y las dos restas: a) Aᵀ − AB y b) AB − Bᵀ.",
        alias=("68a", "68b"))

    # =========================================================================
    # UNIDAD II · Determinantes (69 al 76)
    # =========================================================================
    dets_69_74 = {
        "69": ([[3, 4, 1], [1, 1, 2], [2, 2, 1]], "sarrus", "Matriz 3×3: puedes mostrar Sarrus, Cofactores o Triangulación con los botones."),
        "70": ([[1, 0, 0, 3], [0, -1, 0, 4], [2, 3, 0, 0], [1, 5, -2, 6]], "cofactores", "Matriz 4×4: la columna 3 solo tiene un −2 en F₄, ideal por cofactores o triangulación."),
        "71": ([[1, 0, -1, 0], [2, 1, 0, -3], [0, -2, 1, 1], [1, 2, 0, -1]], "triangulacion", "Matriz 4×4 calculada paso a paso (también puedes pulsar Cofactores)."),
        "72": ([[1, 0, 1, 1], [0, 2, 0, 0], [0, 1, -2, 0], [-1, 0, -2, 1]], "cofactores", "Matriz 4×4: la fila 2 solo tiene un elemento no nulo (a₂₂ = 2)."),
        "73": ([[1, 3, 5, 2], [0, -1, 3, 4], [2, 1, 9, 6], [3, 2, 4, 8]], "triangulacion", "Matriz 4×4 por reducción por filas (triangulación)."),
        "74": ([[1, -3, 1, -2], [2, -5, -1, -2], [0, -4, 5, 1], [-3, 10, -6, 8]], "triangulacion", "Reducción por filas hasta matriz triangular superior en el menor número de pasos."),
    }
    for num, (mat, metodo_det, nota) in dets_69_74.items():
        reg(num, f"Ej. {num} · Determinante de matriz", "matrices", "mat_det",
            {"A": mat, "metodo": metodo_det}, nota)

    reg(
        "75",
        "Ej. 75 · Independencia lineal usando determinante",
        "matrices",
        "mat_det",
        {"A": [[5, -3, 2], [-7, 3, -7], [9, -5, 5]], "metodo": "sarrus"},
        "CRITERIO DEL DETERMINANTE:\nFormamos A = [v₁ v₂ v₃] por columnas. Si det(A) ≠ 0 los 3 vectores en ℝ³ son L.I.; si det(A) = 0 son L.D.",
    )
    reg(
        "76",
        "Ej. 76 · Verificar det(AB) = det(A)·det(B)",
        "teoremas",
        "teorema",
        {"categoria": "Determinante", "formula": "det(AB) = det(A)det(B)",
         "A": [[2, 1, 0], [1, 3, 1], [0, 1, 2]], "B": [[1, 0, 2], [0, 1, 1], [1, 1, 0]]},
        "El panel muestra AB, det(A), det(B), el miembro izquierdo det(AB) y el derecho det(A)·det(B).",
    )

    # =========================================================================
    # UNIDAD II · Matriz inversa (77 al 89)
    # =========================================================================
    reg("77", "Ej. 77 · Inversa de A justificando con det(A)", "matrices", "mat_inv",
        {"A": [[1, -2, -1], [-1, 5, 6], [5, -4, 5]], "metodo": "gj", "incluir_det": True},
        "En 'Historial (Texto)' tienes primero det(A) para justificar si existe inversa y luego Gauss-Jordan con A·A⁻¹ = I.")
    reg("78", "Ej. 78 · Determinar si A es invertible", "matrices", "mat_inv",
        {"A": [[2, 3, 4], [2, 3, 4], [2, 3, 4]], "metodo": "gj", "incluir_det": True},
        "Las 3 filas son iguales → det(A) = 0 y aparece fila de ceros al reducir: A NO es invertible (es singular).")
    reg("79", "Ej. 79 · A⁻¹ con Gauss-Jordan [A | I] y A·A⁻¹ = I", "matrices", "mat_inv",
        {"A": [[2, 1, 1], [1, 3, 2], [1, 0, 0]], "metodo": "gj", "incluir_det": False},
        "Revisa la pestaña 'Historial (Texto)' para mostrar los pasos sobre [A | I] y la comprobación A·A⁻¹ = I.")

    adj_80_85 = {
        "80": [["1/2", "1/2", "0"], ["0", "1/2", "1/2"], ["1/2", "0", "1"]],
        "81": [[2, 1, 0], [1, 1, 1], [0, 2, 1]],
        "82": [[1, 2, 0], [0, 1, 1], [1, 0, 1]],
        "83": [[1, 1, 1], [3, 0, -4], [1, 2, 5]],
        "84": [[2, 1, -1], [1, 2, 3], [-1, 1, 2]],
        "85": [[1, 2, 3], [2, 3, 4], [3, 1, 2]],
    }
    for num, mat in adj_80_85.items():
        reg(
            num,
            f"Ej. {num} · Inversa por Matriz Adjunta y Cofactores",
            "matrices",
            "mat_inv",
            {"A": mat, "metodo": "adjunta", "incluir_det": True},
            "En la pestaña 'Historial (Texto)' tienes los 6 pasos exigidos: 1) det(A), 2) invertibilidad, 3) menores Mᵢⱼ y cofactores Cᵢⱼ, 4) C y adj(A)=Cᵀ, 5) A⁻¹ en fracciones simplificadas y 6) verificación A·A⁻¹ = I.",
        )

    gj5_86_89 = {
        "86": [[1, 0, 1, 2, 1], [2, 1, 0, 1, 1], [1, 2, 1, 0, 1], [0, 1, 2, 1, 2], [1, 0, 1, 1, 1]],
        "87": [[1, 1, 2, 2, 1], [2, 0, 1, 0, 1], [1, 1, 0, 0, 1], [1, 1, 0, 1, 0], [2, 0, 1, 1, 1]],
        "88": [[0, 1, 1, 1, 0], [1, 1, 0, 1, 0], [1, 1, 1, 1, 1], [1, 0, 1, 2, 1], [1, 0, 1, 0, 0]],
        "89": [[1, 0, 0, 0, 0], [2, 1, 0, 0, 0], [1, 1, 1, 0, 0], [0, 1, 2, 1, 0], [1, 0, 1, 1, 3]],
    }
    for num, mat in gj5_86_89.items():
        reg(
            num,
            f"Ej. {num} · Inversa 5×5 por Gauss-Jordan (sin adjunta)",
            "matrices",
            "mat_inv",
            {"A": mat, "metodo": "gj", "incluir_det": True},
            "En 'Historial (Texto)' tienes: a) det(A) justificando invertibilidad, b) Gauss-Jordan completo sobre [A | I] y c) comprobación A·A⁻¹ = I.",
        )

    # =========================================================================
    # UNIDAD II · Regla de Cramer (90 al 95)
    # =========================================================================
    cramer_90_95 = {
        "90": ([[3, -4], [-2, 3]], [15, -12]),
        "91": ([[5, -3], [2, -7]], [-19, -25]),
        "92": ([[2, -4], [4, 12]], [5, 15]),
        "93": ([[2, 1, 1], [3, -2, -3], [8, 2, 5]], [6, 5, 11]),
        "94": ([[2, 2, 1], [1, 2, 1], [-1, 1, 3]], [7, 0, 1]),
        "95": ([[-5, 8, 10], [1, -7, 0], [10, 10, 6]], [-8, -2, 9]),
    }
    for num, (A, b) in cramer_90_95.items():
        reg(
            num,
            f"Ej. {num} · Sistema por Regla de Cramer",
            "matrices",
            "mat_cramer",
            {"A": A, "b": b},
            "Muestra det(A), cada matriz Aⱼ (sustituyendo columna j por b), det(Aⱼ), la fracción exacta xⱼ = det(Aⱼ)/det(A) y verificación.",
        )

    # =========================================================================
    # UNIDAD II · Factorización LU (96 al 100)
    # =========================================================================
    lu_96_100 = {
        "96": ([[2, -6, 4], [-4, 8, 0], [0, -4, 6]], [2, -4, 6]),
        "97": ([[3, -7, -2], [-3, 5, 1], [6, -4, 0]], [-7, 5, 2]),
        "98": ([[1, -1, 2], [1, -3, 1], [3, 7, 5]], [0, -5, 7]),
        "99": ([[2, -4, 2], [-4, 5, 2], [6, -9, 1]], [6, 0, 6]),
        "100": ([[2, 1, 1], [4, 3, 3], [8, 7, 9]], [4, 10, 24]),
    }
    for num, (A, b) in lu_96_100.items():
        reg(
            num,
            f"Ej. {num} · Resolver Ax = b con Factorización LU",
            "lu",
            "lu_resolver",
            {"A": A, "b": b},
            "El procedimiento comprueba primero L·U = A, luego resuelve L·y = b (sustitución progresiva), después U·x = y (regresiva) y verifica A·x = b.",
        )

    # =========================================================================
    # UNIDAD IV · Bases y Errores (101 al 108)
    # =========================================================================
    bases_101_105 = [
        ("101", ("Base 2", "1101011", "a)"), ("Base 2", "1011100", "b)"), ("101a",), ("101b",)),
        ("102", ("Base 2", "1110101", "c)"), ("Base 2", "1001110", "d)"), ("102c", "102a"), ("102d", "102b")),
        ("103", ("Base 2", "1111111", "e)"), ("Base 10", "57203", "f)"), ("103e", "103a"), ("103f", "103b")),
        ("104", ("Base 10", "34518", "g)"), ("Base 10", "92406", "h)"), ("104g", "104a"), ("104h", "104b")),
        ("105", ("Base 10", "61782", "i)"), ("Base 10", "20145", "j)"), ("105i", "105a"), ("105j", "105b")),
    ]
    for num, p1, p2, al1, al2 in bases_101_105:
        reg(num, f"Ej. {num} · Notación posicional ({p1[2]} y {p2[2]})", "numericos", "num_bases",
            {"base": p1[0], "numero": p1[1], "extra": p2},
            f"Se muestran desarrollados ambos incisos ({p1[2]} y {p2[2]}) con potencias posicionales.", formato="decimal", alias=al1)
        reg(al2[0], f"Ej. {num} {p2[2]} · Notación posicional", "numericos", "num_bases",
            {"base": p2[0], "numero": p2[1], "extra": None},
            f"Inciso {p2[2]} descompuesto en potencias de su base.", formato="decimal", alias=al2[1:])

    reg(
        "106",
        "Ej. 106 · Aproximación diferencial f(x) = x³ (x=2.5, Δx=0.01)",
        "numericos",
        "num_errores",
        {"xv": "0.188251", "xa": "0.1875", "f": "x**3", "x": "2.5", "dx": "0.01", "mac_x": "0.5", "mac_v": "1.648721", "mac_tol": "0.05"},
        "ANÁLISIS DIFERENCIAL (EJ. 106):\n• a) Aproximación diferencial: df = f′(2.5)·0.01 = 3(2.5)²·0.01 = 18.75 · 0.01 = 0.1875.\n• b) Cambio exacto real: Δf = f(2.51) − f(2.5) = 15.813251 − 15.625 = 0.188251.\n• c) Diferencia |Δf − df| = 0.000751 (error relativo ≈ 0.3989 %; la aproximación lineal es muy cercana porque Δx = 0.01 es pequeño).",
        formato="decimal",
    )
    reg(
        "107",
        "Ej. 107 · Error en medición de puente vs remache",
        "numericos",
        "num_errores",
        {"xv": "10000", "xa": "9999", "f": "x**2", "x": "1", "dx": "0.01", "mac_x": "0.5", "mac_v": "1.648721", "mac_tol": "0.05",
         "segunda_medicion": ("10", "9")},
        "COMPARACIÓN PUENTE VS REMACHE:\n• Puente (xᵥ = 10 000 cm, xₐ = 9 999 cm): Eₜ = 1 cm, εₜ = (1 / 10 000)·100 % = 0.01 %.\n• Remache (xᵥ = 10 cm, xₐ = 9 cm): Eₜ = 1 cm, εₜ = (1 / 10)·100 % = 10.00 %.\n► Conclusión: Aunque ambos tienen el mismo error absoluto (1 cm), el error es MUCHO MÁS GRAVE en el remache (10 % frente a 0.01 %).",
        formato="decimal",
    )
    reg(
        "108",
        "Ej. 108 · Serie de Maclaurin para e^0.5 (εₛ = 0.05 %)",
        "numericos",
        "num_errores",
        {"xv": "1.648721", "xa": "1.6484375", "f": "exp(x)", "x": "0.5", "dx": "0.01",
         "mac_x": "0.5", "mac_v": "1.648721", "mac_tol": "0.05"},
        "Revisa en el panel derecho la tabla 'SERIE DE MACLAURIN PARA e^x': muestra término a término la suma parcial, εₜ (%) contra 1.648721 y εₐ (%) hasta cumplir εₐ < 0.05 %.",
        formato="decimal",
    )

    # =========================================================================
    # UNIDAD IV · Método de Bisección (109 al 116)
    # =========================================================================
    biseccion_109_116 = {
        "109": ("x**3 - 2*x - 5", "2", "3", "0.01", "100"),
        "110": ("x**3 + x - 1", "0", "1", "0.01", "100"),
        "111": ("exp(x) - 3*x", "0", "1", "0.01", "100"),
        "112": ("x**4 - x - 10", "1", "2", "0.01", "100"),
        "113": ("x**3 - 4*x - 1", "2", "3", "0.01", "5"),
        "114": ("x**3 - x - 2", "1", "2", "1.5", "6"),
        "115": ("x**4 - 5*x**2 + 4", "0.6", "1.2", "1.5", "6"),
        "116": ("x**3 + 4*x**2 - 10", "1", "2", "1.5", "6"),
    }
    for num, (fx, a, b, tol, maxit) in biseccion_109_116.items():
        reg(
            num,
            f"Ej. {num} · Bisección f(x) = {fx} en [{a}, {b}]",
            "numericos",
            "num_biseccion",
            {"f": fx, "a": a, "b": b, "tol": tol, "max": maxit},
            f"Verifica continuidad (polinomio/exponencial continua en ℝ) y cambio de signo f({a})·f({b}) < 0. La tabla incluye a, b, xr, f(a), f(b), f(xr), signo de f(a)·f(xr) y εₐ (%).",
            formato="decimal",
        )

    # =========================================================================
    # UNIDAD IV · Método de Newton-Raphson (117 al 125)
    # =========================================================================
    newton_117_125 = {
        "117": ("x**3 - x - 2", "1.5", "0.01", "relativo", "50"),
        "118": ("x**3 - 2*x - 5", "2.0", "0.01", "relativo", "50"),
        "119": ("exp(-x) - x", "0", "0.01", "relativo", "50"),
        "120": ("x**10 - 1", "1.1", "0.01", "relativo", "50"),
        "121": ("x**5 - 4*x**4 + 5*x**3 - 6*x + 4", "-1.25", "0.01", "relativo", "50"),
        "122": ("x**3 - 2*x - 5", "2", "1e-12", "relativo", "3"),
        "123": ("cos(x) - x", "0.5", "0.001", "relativo", "50"),
        "124": ("cos(x) - x", "1", "0.0001", "relativo", "50"),
        "125": ("x**2 - 5", "2", "0.0001", "relativo", "50"),
    }
    for num, (fx, x0, tol, crit, maxit) in newton_117_125.items():
        reg(
            num,
            f"Ej. {num} · Newton-Raphson f(x) = {fx} (x₀ = {x0})",
            "numericos",
            "num_newton",
            {"f": fx, "x0": x0, "tol": tol, "criterio": crit, "max": maxit},
            "Revisa 'Tabla de Iteraciones' (con i, xᵢ, f(xᵢ), f′(xᵢ) ≠ 0, xᵢ₊₁, |xᵢ₊₁−xᵢ| y εₐ%) y 'Procedimiento Paso a Paso' para explicar cada sustitución.",
            formato="decimal",
        )

    # =========================================================================
    # UNIDAD IV · Métodos iterativos: Jacobi y Gauss-Seidel (126 al 131)
    # =========================================================================
    A_126 = [["10", "2", "-1"], ["-3", "-6", "2"], ["1", "1", "5"]]
    b_126 = ["27", "-61.5", "-21.5"]
    reg("126", "Ej. 126 · Gauss-Seidel (εₛ = 5 %)", "numericos", "num_iterativos",
        {"A": A_126, "b": b_126, "x0": ["0", "0", "0"], "tol": "5", "max": "100", "pestana": "Seidel"},
        "Dominancia diagonal estricta cumplida: |10|>3, |−6|>5, |5|>2. Mostrando pestaña Gauss-Seidel con x⁽⁰⁾=(0,0,0) y parada εₐ < 5 %.",
        formato="decimal")
    reg("127", "Ej. 127 · Jacobi (εₛ = 5 %)", "numericos", "num_iterativos",
        {"A": A_126, "b": b_126, "x0": ["0", "0", "0"], "tol": "5", "max": "100", "pestana": "Jacobi"},
        "Dominancia diagonal estricta cumplida: |10|>3, |−6|>5, |5|>2. Mostrando pestaña Jacobi con x⁽⁰⁾=(0,0,0) y parada εₐ < 5 %.",
        formato="decimal")

    A_128 = [["15", "-3", "-1"], ["-3", "18", "-6"], ["-4", "-1", "12"]]
    b_128 = ["3800", "1200", "2350"]
    reg("128", "Ej. 128 · Reactores por Gauss-Seidel (εₛ = 5 %)", "numericos", "num_iterativos",
        {"A": A_128, "b": b_128, "x0": ["0", "0", "0"], "tol": "5", "max": "100", "pestana": "Seidel"},
        "Balance de 3 reactores (c₁, c₂, c₃): |15|>4, |18|>9, |12|>5 → dominante diagonal. Mostrando Gauss-Seidel (εₛ = 5 %).",
        formato="decimal")
    reg("129", "Ej. 129 · Reactores por Jacobi (εₛ = 5 %)", "numericos", "num_iterativos",
        {"A": A_128, "b": b_128, "x0": ["0", "0", "0"], "tol": "5", "max": "100", "pestana": "Jacobi"},
        "Balance de 3 reactores (c₁, c₂, c₃): |15|>4, |18|>9, |12|>5 → dominante diagonal. Mostrando Jacobi (εₛ = 5 %).",
        formato="decimal")

    A_130 = [["4", "-1", "1"], ["4", "-8", "1"], ["-2", "1", "5"]]
    b_130 = ["7", "-21", "15"]
    reg("130", "Ej. 130 · Gauss-Seidel (εₛ = 1 %)", "numericos", "num_iterativos",
        {"A": A_130, "b": b_130, "x0": ["0", "0", "0"], "tol": "1", "max": "100", "pestana": "Seidel"},
        "Dominancia diagonal estricta: |4|>2, |−8|>5, |5|>3. Mostrando Gauss-Seidel con x⁽⁰⁾=(0,0,0) y εₛ = 1 %.",
        formato="decimal")
    reg("131", "Ej. 131 · Jacobi (εₛ = 1 %)", "numericos", "num_iterativos",
        {"A": A_130, "b": b_130, "x0": ["0", "0", "0"], "tol": "1", "max": "100", "pestana": "Jacobi"},
        "Dominancia diagonal estricta: |4|>2, |−8|>5, |5|>3. Mostrando Jacobi con x⁽⁰⁾=(0,0,0) y εₛ = 1 %.",
        formato="decimal")

    return cat


GUIA_EJERCICIOS: dict[str, EjercicioGuia] = _build_catalogo()


def normalizar_codigo_ejercicio(texto: str) -> str:
    """Limpia prefijos como 'ej', 'ejercicio', '#' y espacios (ej. 'Ej. 12A' -> '12a')."""
    limpio = texto.strip().lower()
    for prefijo in ("ejercicio", "problema", "ej.", "ej", "numeral", "num", "#"):
        if limpio.startswith(prefijo):
            limpio = limpio[len(prefijo):].strip()
    limpio = limpio.replace(" ", "").replace("-", "").replace(")", "").replace("(", "")
    return limpio


def obtener_ejercicio(codigo: str) -> EjercicioGuia | None:
    """Busca un ejercicio por su código o alias normalizado."""
    clave = normalizar_codigo_ejercicio(codigo)
    return GUIA_EJERCICIOS.get(clave)
