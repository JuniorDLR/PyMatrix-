"""Cargador automático de ejercicios de la Guía de Examen Final (1 al 131) en la UI."""

from __future__ import annotations

from fractions import Fraction
from typing import TYPE_CHECKING, Any

from src.core.domain import formatear_numero
from src.core.exact_math import (
    determinante_cofactores,
    determinante_triangulacion,
    matriz_a_cadena,
    multiplicar_escalar,
    multiplicar_matrices,
    obtener_submatriz_menor,
    parsear_fraccion,
    sumar_matrices,
    trasponer_matriz,
)
from src.core.guia_examen import EjercicioGuia, obtener_ejercicio
from src.core.numericos.bases import convertir_posicional

if TYPE_CHECKING:
    from src.ui.app import App


def _set_entry(entry: Any, valor: Any) -> None:
    entry.delete(0, "end")
    entry.insert(0, str(valor))


def _append_textbox(textbox: Any, bloque: str) -> None:
    textbox.configure(state="normal")
    textbox.insert("end", "\n" + bloque + "\n")
    textbox.configure(state="disabled")


def _prepend_terminal(terminal: Any, encabezado: str) -> None:
    actual = terminal.texto.get("1.0", "end-1c")
    terminal.escribir(f"{encabezado}\n\n{actual}")


def _bloque_guia(ej: EjercicioGuia) -> str:
    if not ej.guia:
        return ""
    sep = "═" * 62
    return f"{sep}\n📝 NOTAS E INTERPRETACIÓN — {ej.titulo.upper()}\n{sep}\n{ej.guia}\n{sep}"


def cargar_ejercicio_en_app(app: App, codigo: str) -> EjercicioGuia:
    """Carga y resuelve automáticamente en `app` el ejercicio indicado por `codigo`."""
    ej = obtener_ejercicio(codigo)
    if ej is None:
        raise ValueError(
            f"No existe el ejercicio '{codigo}'. Usa un número del 1 al 131 (o subinciso como 12a, 34b, 44a, 101a)."
        )

    # 1. Ajustar formato numérico recomendado (Fracción para Unidades I–II, Decimal para Unidad IV)
    etiqueta_fmt = "Decimal" if ej.formato == "decimal" else "Fracción"
    app.fmt_seg.set(etiqueta_fmt)
    app._change_number_format(etiqueta_fmt)

    # 2. Navegar al módulo principal
    app._show_module(ej.modulo)
    d = ej.datos
    guia_txt = _bloque_guia(ej)

    # 3. Despachar según el tipo específico de ejercicio
    if ej.tipo in ("gauss_sistema", "gauss_rref_analisis"):
        mat = d["matriz"]
        m = len(mat)
        n = len(mat[0]) - 1
        _set_entry(app.entry_m, m)
        _set_entry(app.entry_n, n)
        app.generar_matriz()
        for i, fila in enumerate(mat):
            for j, val in enumerate(fila):
                _set_entry(app.entries_matriz[i][j], val)
        metodo = d.get("metodo", "Gauss-Jordan")
        app.metodo_var.set(metodo)
        app.seg_method.set(metodo)
        app._on_method_changed(metodo)
        app.resolver()
        if guia_txt:
            app._log_text(guia_txt, limpiar=False)
        if ej.tipo == "gauss_rref_analisis" or int(
            "".join(ch for ch in ej.codigo if ch.isdigit()) or "0"
        ) >= 50:
            app.tabview.set("📝 Detalle de Operaciones (Texto)")

    elif ej.tipo in ("mat_axb_resolver", "mat_ax_producto", "mat_cramer"):
        mv = app.matrices_view
        mv.tabview.set("  📐 Ax = b (Ecuación Matricial)  ")
        mv._limpiar_historial_axb()
        A = d["A"]
        vec = d["b"] if "b" in d else d["v"]
        m, n = len(A), len(A[0])
        _set_entry(mv.entry_axb_m, m)
        _set_entry(mv.entry_axb_n, n)
        mv._generar_axb()
        for i in range(m):
            for j in range(n):
                _set_entry(mv.entries_axb[i][j], A[i][j])
            _set_entry(mv.entries_axb[i][n], vec[i])
        if ej.tipo == "mat_axb_resolver":
            mv._resolver_axb()
        elif ej.tipo == "mat_ax_producto":
            mv._calcular_ax()
        else:
            mv._resolver_cramer()
        if guia_txt:
            mv._log_axb(guia_txt, limpiar=False)

    elif ej.tipo == "vec_ej34":
        vv = app.vectores_view
        vv.tabview.set("  ➕ Operaciones Básicas  ")
        u, v = d["u"], d["v"]
        _set_entry(vv.entry_basicas_n, len(u))
        _set_entry(vv.entry_basicas_k, 2)
        vv._generar_entradas_basicas()
        for i in range(len(u)):
            _set_entry(vv.entries_grid_basicas[i][0], u[i])
            _set_entry(vv.entries_grid_basicas[i][1], v[i])
        # Primero suma u + v y guarda el texto; luego calcula u - 2v con escalares 1 y -2
        _set_entry(vv.entries_escalares_basicas[0], 1)
        _set_entry(vv.entries_escalares_basicas[1], 1)
        vv._calc_basica("suma")
        texto_suma = vv.txt_res_basicas.get("1.0", "end-1c")

        _set_entry(vv.entries_escalares_basicas[0], 1)
        _set_entry(vv.entries_escalares_basicas[1], -2)
        vv._calc_basica("comb_escalares")
        texto_comb = vv.txt_res_basicas.get("1.0", "end-1c")

        bloques = ["═══ PARTE 1: u + v ═══\n" + texto_suma, "\n═══ PARTE 2: u − 2v ═══\n" + texto_comb]
        if d.get("extra"):
            u2, v2 = d["extra"]
            suma2 = [u2[i] + v2[i] for i in range(len(u2))]
            comb2 = [u2[i] - 2 * v2[i] for i in range(len(u2))]
            bloques.append(
                f"\n═══ INCISO b) u = {u2}, v = {v2} ═══\n"
                f"  • u + v  = [{suma2[0]}, {suma2[1]}]ᵀ\n"
                f"  • u − 2v = [{u2[0]} − 2({v2[0]}), {u2[1]} − 2({v2[1]})]ᵀ = [{comb2[0]}, {comb2[1]}]ᵀ"
            )
        if guia_txt:
            bloques.append("\n" + guia_txt)
        vv._log_basicas("\n".join(bloques), limpiar=True)
        vv._ultimo_calc_basica = None

    elif ej.tipo == "vec_comb":
        vv = app.vectores_view
        vv.tabview.set("  🔗 Combinación Lineal  ")
        vecs = d["vectores"]
        b = d["b"]
        k = len(vecs)
        n = len(vecs[0])
        _set_entry(vv.entry_comb_n, n)
        _set_entry(vv.entry_comb_k, k)
        vv._generar_grid_comb()
        for i in range(n):
            for j in range(k):
                _set_entry(vv.grid_entries_comb[i][j], vecs[j][i])
            _set_entry(vv.grid_entries_comb[i][k], b[i])
        vv._evaluar_comb()
        if guia_txt:
            vv._log_comb(guia_txt, limpiar=False)

    elif ej.tipo == "vec_indep":
        vv = app.vectores_view
        vv.tabview.set("  ⚖️ Independencia Lineal  ")
        vecs = d["vectores"]
        k = len(vecs)
        n = len(vecs[0])
        _set_entry(vv.entry_indep_n, n)
        _set_entry(vv.entry_indep_k, k)
        vv._generar_grid_indep()
        for i in range(n):
            for j in range(k):
                _set_entry(vv.grid_entries_indep[i][j], vecs[j][i])
        vv._evaluar_indep()
        if guia_txt:
            vv._log_indep(guia_txt, limpiar=False)

    elif ej.tipo == "mat_prop_aditiva":
        mv = app.matrices_view
        mv.tabview.set("  🔬 Propiedades de Ax  ")
        mv._limpiar_historial_prop()
        A, u, v = d["A"], d["u"], d["v"]
        m, n = len(A), len(A[0])
        _set_entry(mv.entry_prop_m, m)
        _set_entry(mv.entry_prop_n, n)
        _set_entry(mv.entry_prop_k, 2)
        mv._generar_prop()
        for i in range(m):
            for j in range(n):
                _set_entry(mv.entries_prop_A[i][j], A[i][j])
        for i in range(n):
            _set_entry(mv.entries_prop_vecs[i][0], u[i])
            _set_entry(mv.entries_prop_vecs[i][1], v[i])
        _set_entry(mv.entries_prop_c[0], 1)
        _set_entry(mv.entries_prop_c[1], 1)
        mv._calc_propiedad_aditiva()
        if guia_txt:
            mv._log_prop(guia_txt, limpiar=False)

    elif ej.tipo in ("mat_ops_64", "mat_ops_65", "mat_ops_68"):
        mv = app.matrices_view
        mv.tabview.set("  ➕➖✖️ Operaciones con Matrices  ")
        mv._limpiar_historial_ops()
        _cargar_operacion_compuesta(mv, ej)
        if guia_txt:
            mv._log_ops(guia_txt, limpiar=False)
        mv.ops_right_tabs.set("  📋 Historial de Operaciones (Texto)  ")

    elif ej.tipo == "teorema":
        tv = app.teoremas_view
        cat = d["categoria"]
        formula = d["formula"]
        tv.menu_categoria.set(cat)
        tv._cambiar_categoria(cat)
        tv.menu_teorema.set(formula)
        tv._cambiar_teorema(formula)
        tv._poner_matriz("A", [[parsear_fraccion(str(x)) for x in fila] for fila in d["A"]])
        if "B" in d:
            tv._poner_matriz("B", [[parsear_fraccion(str(x)) for x in fila] for fila in d["B"]])
        if "C" in d:
            tv._poner_matriz("C", [[parsear_fraccion(str(x)) for x in fila] for fila in d["C"]])
        if "k" in d:
            _set_entry(tv.entrada_k, d["k"])
        tv._verificar()
        if guia_txt:
            _append_textbox(tv.salida, guia_txt)

    elif ej.tipo == "mat_det":
        mv = app.matrices_view
        mv.tabview.set("  📊 Determinantes  ")
        mv._limpiar_historial_det()
        A = d["A"]
        n = len(A)
        _set_entry(mv.entry_det_n, n)
        mv._generar_grid_det()
        for i in range(n):
            for j in range(n):
                _set_entry(mv.entries_det[i][j], A[i][j])
        metodo = d.get("metodo", "triangulacion")
        if metodo == "sarrus" and n == 3:
            mv._calc_det_sarrus()
        elif metodo == "cofactores":
            mv._calc_det_cofactores()
        else:
            mv._calc_determinante()
        if guia_txt:
            mv._log_det(guia_txt, limpiar=False)

    elif ej.tipo == "mat_inv":
        mv = app.matrices_view
        mv.tabview.set("  🔄 Traspuesta e Inversa  ")
        mv._limpiar_historial_inv()
        A = d["A"]
        n = len(A)
        _set_entry(mv.entry_inv_n, n)
        _set_entry(mv.entry_inv_m, n)
        mv._generar_grid_inv()
        for i in range(n):
            for j in range(n):
                _set_entry(mv.entries_inv[i][j], A[i][j])

        A_f = [[parsear_fraccion(str(x)) for x in fila] for fila in A]
        if d.get("metodo") == "adjunta":
            mv._log_inv(_desglose_menores_y_cofactores(A_f), limpiar=False)
            mv._calc_inversa_adjunta()
        else:
            if d.get("incluir_det"):
                det_val, pasos_det = determinante_triangulacion(A_f)
                justif = (
                    f"✅ Como det(A) = {det_val} ≠ 0, la matriz A SÍ es invertible."
                    if det_val != 0
                    else "❌ Como det(A) = 0, la matriz A es singular y NO tiene inversa."
                )
                mv._log_inv(
                    "═" * 60 + "\n  PASO PREVIO: JUSTIFICACIÓN CON DETERMINANTE\n" + "═" * 60 + "\n"
                    + "\n".join(pasos_det) + f"\n\n  det(A) = {det_val}\n  {justif}\n",
                    limpiar=False,
                )
            mv._calc_inversa()
        if guia_txt:
            mv._log_inv(guia_txt, limpiar=False)
        mv.tabview_inv.set("  📋 Historial (Texto)  ")

    elif ej.tipo == "lu_resolver":
        lv = app.lu_view
        A = [[parsear_fraccion(str(x)) for x in fila] for fila in d["A"]]
        b = [parsear_fraccion(str(x)) for x in d["b"]]
        lv._poner_matriz_a(A)
        for entrada, val in zip(lv.entries_b, b):
            _set_entry(entrada, val)
        lv._resolver()
        if guia_txt:
            _append_textbox(lv.salida, guia_txt)

    elif ej.tipo == "num_bases":
        nv = app.numericos_view
        nv.tabs.set("Bases 10/2")
        nv.bases._ejemplo(d["base"], d["numero"])
        bloques_extra = []
        if d.get("extra"):
            base2_lbl, num2, inc2 = d["extra"]
            b_int = 10 if base2_lbl == "Base 10" else 2
            r2 = convertir_posicional(num2, b_int)
            pot_10 = " + ".join(f"{t.digito}·10^{t.exponente}" for t in r2.terminos_decimales)
            pot_2 = " + ".join(f"{t.digito}·2^{t.exponente}" for t in r2.terminos_binarios)
            bloques_extra.append(
                f"\n{'─' * 56}\nSEGUNDO INCISO {inc2}: ({r2.entrada})_{r2.origen}\n"
                f"• En base 10: ({r2.decimal})₁₀ = {pot_10}\n"
                f"• En base 2 : ({r2.binario})₂ = {pot_2}"
            )
        if guia_txt:
            bloques_extra.append("\n" + guia_txt)
        if bloques_extra:
            actual = nv.bases.terminal.texto.get("1.0", "end-1c")
            nv.bases.terminal.escribir(actual + "\n" + "\n".join(bloques_extra))

    elif ej.tipo == "num_errores":
        nv = app.numericos_view
        nv.tabs.set("Errores")
        ev = nv.errores
        _set_entry(ev.verdadero, d["xv"])
        _set_entry(ev.aproximado, d["xa"])
        _set_entry(ev.func_prop, d["f"])
        _set_entry(ev.x, d["x"])
        _set_entry(ev.delta, d["dx"])
        _set_entry(ev.mac_x, d["mac_x"])
        _set_entry(ev.mac_verdadero, d["mac_v"])
        _set_entry(ev.mac_tol, d["mac_tol"])
        ev._calcular()
        if guia_txt:
            _prepend_terminal(ev.terminal, guia_txt)

    elif ej.tipo == "num_biseccion":
        nv = app.numericos_view
        nv.tabs.set("Bisección")
        nv.selector_biseccion.set("Programa 7")
        nv._cambiar_modalidad("Programa 7")
        bv = nv.programa7
        _set_entry(bv.funcion, d["f"])
        _set_entry(bv.a, d["a"])
        _set_entry(bv.b, d["b"])
        _set_entry(bv.tolerancia, d["tol"])
        bv.criterio_seg.set("Error % εₐ < εₛ")
        _set_entry(bv.maximo, d["max"])
        bv._calcular()
        if guia_txt:
            actual = bv.terminal.texto.get("1.0", "end-1c")
            bv.terminal.escribir(actual + "\n\n" + guia_txt)

    elif ej.tipo == "num_newton":
        nv = app.numericos_view
        nv.tabs.set("Newton-Raphson")
        nr = nv.newton
        _set_entry(nr.campo_f, d["f"])
        _set_entry(nr.campo_x0, d["x0"])
        _set_entry(nr.campo_tol, d["tol"])
        crit_lbl = "Relativo % (ε_a%)" if d["criterio"] == "relativo" else "Absoluto (ε_a)"
        nr.criterio_seg.set(crit_lbl)
        _set_entry(nr.campo_maxit, d["max"])
        nr._calcular()
        nr.tabs_salida.set("📊 Tabla de Iteraciones")
        if guia_txt:
            actual = nr.term_tabla.texto.get("1.0", "end-1c")
            nr.term_tabla.escribir(actual + "\n\n" + guia_txt)

    elif ej.tipo == "num_iterativos":
        nv = app.numericos_view
        nv.tabs.set("Jacobi / Seidel")
        iv = nv.iterativos
        A = d["A"]
        n = len(A)
        _set_entry(iv.orden, n)
        iv._generar()
        for i in range(n):
            for j in range(n):
                _set_entry(iv.a[i][j], A[i][j])
            _set_entry(iv.b[i], d["b"][i])
            _set_entry(iv.x0[i], d["x0"][i])
        _set_entry(iv.tolerancia, d["tol"])
        _set_entry(iv.maximo, d["max"])
        iv.norma.set("Error % (εₐ)")
        iv.reordenar.select()
        iv._calcular()
        pestana = d.get("pestana", "Seidel")
        iv.salida.set(pestana)
        if guia_txt:
            actual = iv.terminales[pestana].texto.get("1.0", "end-1c")
            iv.terminales[pestana].escribir(actual + "\n\n" + guia_txt)

    return ej


def _desglose_menores_y_cofactores(A_f: list[list[Fraction]]) -> str:
    """Genera el cálculo explícito de cada menor M_ij y cofactor C_ij para ejercicios 80–85."""
    n = len(A_f)
    lineas = [
        "═" * 60,
        "  DESGLOSE DE MENORES (Mᵢⱼ) Y COFACTORES (Cᵢⱼ = (−1)^(i+j)·Mᵢⱼ)",
        "═" * 60,
    ]
    for i in range(n):
        for j in range(n):
            sub = obtener_submatriz_menor(A_f, i, j)
            menor, _ = determinante_cofactores(sub)
            signo = 1 if (i + j) % 2 == 0 else -1
            cof = Fraction(signo) * menor
            sgn_txt = "+" if signo > 0 else "−"
            lineas.append(f"  • Posición ({i+1},{j+1}): M_{i+1}{j+1} = {menor}  ⇒  C_{i+1}{j+1} = ({sgn_txt}1)·({menor}) = {cof}")
    lineas.append("")
    return "\n".join(lineas)


def _cargar_operacion_compuesta(mv: Any, ej: EjercicioGuia) -> None:
    """Resuelve paso a paso las operaciones compuestas de los ejercicios 64, 65 y 68."""
    d = ej.datos
    if ej.tipo == "mat_ops_64":
        A = [[parsear_fraccion(str(x)) for x in f] for f in d["A"]]
        B = [[parsear_fraccion(str(x)) for x in f] for f in d["B"]]
        C = [[parsear_fraccion(str(x)) for x in f] for f in d["C"]]
        k = parsear_fraccion(d["escalar"])  # -5/3
        kB = multiplicar_escalar(k, B)
        M = sumar_matrices(A, kB)
        R = multiplicar_matrices(M, C)
        pasos = [
            "═══ EJERCICIO 64: (A − (5/3)B) · C ═══",
            f"1) Matriz A (3×2):\n{matriz_a_cadena(A)}",
            f"2) Producto escalar (−5/3)·B (3×2):\n{matriz_a_cadena(kB)}",
            f"3) Resta intermedia M = A − (5/3)B (3×2):\n{matriz_a_cadena(M)}",
            f"4) Matriz C (2×3):\n{matriz_a_cadena(C)}",
            f"5) Producto final M · C (3×3):\n{matriz_a_cadena(R)}",
        ]
        _poblar_ops_ab(mv, M, C)
        mv._calc_op("multiplicacion")
        mv._log_ops("\n\n".join(pasos), limpiar=False)

    elif ej.tipo == "mat_ops_65":
        A = [[parsear_fraccion(str(x)) for x in f] for f in d["A"]]
        B = [[parsear_fraccion(str(x)) for x in f] for f in d["B"]]
        C = [[parsear_fraccion(str(x)) for x in f] for f in d["C"]]
        k = parsear_fraccion(d["escalar"])  # -1/2
        kC = multiplicar_escalar(k, C)
        M = sumar_matrices(B, kC)
        R = multiplicar_matrices(A, M)
        pasos = [
            "═══ EJERCICIO 65: A · (B − (1/2)C) ═══",
            f"1) Producto escalar (−1/2)·C (3×2):\n{matriz_a_cadena(kC)}",
            f"2) Resta intermedia M = B − (1/2)C (3×2):\n{matriz_a_cadena(M)}",
            f"3) Matriz A (2×3):\n{matriz_a_cadena(A)}",
            f"4) Producto final A · M (2×2):\n{matriz_a_cadena(R)}",
        ]
        _poblar_ops_ab(mv, A, M)
        mv._calc_op("multiplicacion")
        mv._log_ops("\n\n".join(pasos), limpiar=False)

    elif ej.tipo == "mat_ops_68":
        A = [[parsear_fraccion(str(x)) for x in f] for f in d["A"]]
        B = [[parsear_fraccion(str(x)) for x in f] for f in d["B"]]
        AT = trasponer_matriz(A)
        BT = trasponer_matriz(B)
        AB = multiplicar_matrices(A, B)
        neg_AB = multiplicar_escalar(Fraction(-1), AB)
        neg_BT = multiplicar_escalar(Fraction(-1), BT)
        inc_a = sumar_matrices(AT, neg_AB)
        inc_b = sumar_matrices(AB, neg_BT)
        _poblar_ops_ab(mv, A, B)
        mv._calc_op("multiplicacion")
        pasos = [
            "═══ EJERCICIO 68: a) Aᵀ − AB   y   b) AB − Bᵀ ═══",
            f"• Traspuesta Aᵀ:\n{matriz_a_cadena(AT)}",
            f"• Traspuesta Bᵀ:\n{matriz_a_cadena(BT)}",
            f"• Producto A·B:\n{matriz_a_cadena(AB)}",
            f"► RESULTADO INCISO a)  Aᵀ − AB:\n{matriz_a_cadena(inc_a)}",
            f"► RESULTADO INCISO b)  AB − Bᵀ:\n{matriz_a_cadena(inc_b)}",
        ]
        mv._log_ops("\n\n".join(pasos), limpiar=False)


def _poblar_ops_ab(mv: Any, A: list[list[Any]], B: list[list[Any]]) -> None:
    modo = mv.get_modo_numero()
    _set_entry(mv.entry_ops_mA, len(A))
    _set_entry(mv.entry_ops_nA, len(A[0]))
    _set_entry(mv.entry_ops_mB, len(B))
    _set_entry(mv.entry_ops_nB, len(B[0]))
    mv._generar_matrices_ops()
    for i, fila in enumerate(A):
        for j, val in enumerate(fila):
            _set_entry(mv.entries_A[i][j], formatear_numero(val, modo))
    for i, fila in enumerate(B):
        for j, val in enumerate(fila):
            _set_entry(mv.entries_B[i][j], formatear_numero(val, modo))
