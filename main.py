"""Punto de entrada principal para la Calculadora de Álgebra Lineal (PyMatrix).
Inicializa y lanza la interfaz gráfica de usuario del sistema.
Admite cargar directamente cualquier ejercicio (1–131) de la guía de examen final:
    python main.py 80
    python main.py 12a
"""

import argparse
import os
import sys
import time

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT_DIR = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, ROOT_DIR)


def _enviar_a_instancia_abierta(codigo: str) -> bool:
    """Si PyMatrix ya está abierta, le envía el ejercicio en vivo sin abrir otra ventana."""
    hb_path = os.path.join(ROOT_DIR, ".pymatrix_running")
    cmd_path = os.path.join(ROOT_DIR, ".pymatrix_cmd")
    try:
        if not os.path.exists(hb_path):
            return False
        with open(hb_path, "r", encoding="utf-8") as f:
            latido = float(f.read().strip())
        if time.time() - latido > 2.8:
            return False
        with open(cmd_path, "w", encoding="utf-8") as f:
            f.write(codigo.strip())
        return True
    except (OSError, ValueError):
        return False


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="PyMatrix — Calculadora de Álgebra Lineal y Métodos Numéricos"
    )
    parser.add_argument(
        "ejercicio_pos",
        nargs="?",
        default=None,
        help="Número de ejercicio de la guía PDF (1 al 131, o subinciso como 12a, 34b, 44a, 101a).",
    )
    parser.add_argument(
        "-e",
        "--ejercicio",
        dest="ejercicio_opt",
        default=None,
        help="Número de ejercicio de la guía PDF (alternativa con bandera).",
    )
    parser.add_argument(
        "-m",
        "--modulo",
        default="inicio",
        help="Módulo inicial (inicio, gauss, vectores, matrices, lu, teoremas, numericos).",
    )
    parser.add_argument(
        "--listar",
        action="store_true",
        help="Lista los ejercicios disponibles en la guía y sale.",
    )
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args(sys.argv[1:])

    if args.listar:
        from src.core.guia_examen import GUIA_EJERCICIOS

        vistos: set[str] = set()
        try:
            for ej in GUIA_EJERCICIOS.values():
                if ej.codigo not in vistos:
                    vistos.add(ej.codigo)
                    print(f"  {ej.codigo:>5}  ->  [{ej.modulo:<9}]  {ej.titulo}")
        except BrokenPipeError:
            pass
        sys.exit(0)

    codigo = args.ejercicio_opt or args.ejercicio_pos
    if codigo:
        from src.core.guia_examen import obtener_ejercicio

        ej = obtener_ejercicio(codigo)
        if ej is None:
            print(
                f"❌ No se encontró el ejercicio '{codigo}'. "
                "Usa un número del 1 al 131 (ej: 1, 12a, 50, 80, 126) o --listar."
            )
            sys.exit(1)
        if _enviar_a_instancia_abierta(ej.codigo):
            print(f"✓ Cargado en la ventana abierta de PyMatrix: {ej.titulo}")
            sys.exit(0)

    from src.ui.app import main

    main(modulo_inicial=args.modulo, ejercicio_inicial=codigo)
