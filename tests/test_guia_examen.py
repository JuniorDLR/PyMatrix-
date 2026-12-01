"""Pruebas del catálogo de los 131 ejercicios de la Guía de Examen Final y su cargador."""

from src.core.guia_examen import GUIA_EJERCICIOS, normalizar_codigo_ejercicio, obtener_ejercicio


def test_existen_los_131_numerales_oficiales() -> None:
    faltantes = [str(n) for n in range(1, 132) if obtener_ejercicio(str(n)) is None]
    assert not faltantes, f"Faltan ejercicios en el catálogo: {faltantes}"


def test_subincisos_y_normalizacion_funcionan() -> None:
    for codigo in (
        "12a", "12b", "12c", "12d", "12e",
        "13a", "13b", "13c",
        "34a", "34b",
        "44a", "44b", "44c",
        "45d", "45e", "45f",
        "68a", "68b",
        "101a", "101b", "102c", "102d", "103e", "103f", "104g", "104h", "105i", "105j",
    ):
        assert obtener_ejercicio(codigo) is not None, f"Falta subinciso {codigo}"

    assert normalizar_codigo_ejercicio("Ej. 12A") == "12a"
    assert normalizar_codigo_ejercicio("#126") == "126"
    assert obtener_ejercicio("Ejercicio 80").codigo == "80"
    assert len({ej.codigo for ej in GUIA_EJERCICIOS.values()}) >= 131
