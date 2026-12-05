"""Genera docs/img/atributos-calidad.svg con la tabla resumen de docs/mediciones.md.

Uso: python scripts/capturas/tabla_atributos.py

Lee la tabla "Resumen: una fila por atributo de calidad" tal como está en docs/mediciones.md
(sin copiar ni reescribir valores a mano) y la dibuja con rich (Console(record=True) y
export_svg). Necesita rich instalado en el entorno local (no es dependencia del proyecto).
"""

import io
import re
from pathlib import Path

from rich import box
from rich.console import Console
from rich.table import Table
from rich.text import Text

RAIZ = Path(__file__).resolve().parents[2]
MEDICIONES = RAIZ / "docs" / "mediciones.md"
SALIDA = RAIZ / "docs" / "img" / "atributos-calidad.svg"
TITULO_SECCION = "## Resumen: una fila por atributo de calidad"
COLUMNAS = ("QA", "Medida pedida", "Resultado medido", "¿Cumple?")
ANCHO = 150


def limpiar(celda: str) -> str:
    """Quita el formato Markdown de una celda (enlaces, código y negritas)."""
    celda = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", celda)
    return celda.replace("`", "").replace("**", "").strip()


def leer_resumen() -> tuple[str, list[dict[str, str]]]:
    lineas = MEDICIONES.read_text(encoding="utf-8").splitlines()
    inicio = lineas.index(TITULO_SECCION)
    nota = ""
    filas: list[list[str]] = []
    for linea in lineas[inicio + 1 :]:
        if linea.startswith("## "):
            break
        if linea.startswith("Resultado real"):
            nota = linea.split(".")[0]
        if linea.startswith("|") and not linea.startswith("|---"):
            filas.append([limpiar(celda) for celda in linea.strip().strip("|").split(" | ")])
    encabezado, *datos = filas
    registros = [dict(zip(encabezado, fila)) for fila in datos]
    if len(registros) != 12:
        raise SystemExit(f"Se esperaban 12 atributos y hay {len(registros)}")
    return nota, registros


def estilo_cumple(valor: str) -> str:
    if valor.startswith("No"):
        return "bold red"
    if valor.startswith("En parte") or "no en" in valor:
        return "bold yellow"
    return "bold green"


def principal() -> None:
    nota, registros = leer_resumen()
    tabla = Table(
        title="Trotamundos: 12 atributos de calidad medidos",
        caption=f"{nota}. Fuente: docs/mediciones.md",
        box=box.ROUNDED,
        header_style="bold cyan",
        show_lines=True,
    )
    tabla.add_column(COLUMNAS[0], style="bold", no_wrap=True)
    tabla.add_column(COLUMNAS[1], ratio=3)
    tabla.add_column(COLUMNAS[2], ratio=5)
    tabla.add_column(COLUMNAS[3], ratio=2)
    for registro in registros:
        cumple = registro[COLUMNAS[3]]
        tabla.add_row(
            registro[COLUMNAS[0]],
            registro[COLUMNAS[1]],
            registro[COLUMNAS[2]],
            Text(cumple, style=estilo_cumple(cumple)),
        )

    consola = Console(
        record=True,
        width=ANCHO,
        file=io.StringIO(),
        force_terminal=True,
        color_system="truecolor",
    )
    consola.print(tabla)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    consola.save_svg(str(SALIDA), title="docs/mediciones.md")
    print(f"Generado {SALIDA.relative_to(RAIZ).as_posix()}")


if __name__ == "__main__":
    principal()
