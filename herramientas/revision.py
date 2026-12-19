"""Informe para la revisión general de MANTENIMIENTO.md. Solo lee: no cambia ni borra nada, ni toca el juego.

    .venv\\Scripts\\python.exe herramientas\\revision.py            todo
    .venv\\Scripts\\python.exe herramientas\\revision.py --pruebas  solo las pruebas (lo que lanza pruebas.bat)

Las suites se parten en trozos independientes que corren a la vez. Termina con código 1 si falla alguna prueba,
ruff o basedpyright, o si hay un enlace roto.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LINEAS_MAX = 600
# Carpeta de cada suite y en cuántos trozos se parte (las lentas, en más)
SUITES = {"PCARS2-AI": 3, "video_vuelta": 2, "circuito_virtual": 1, "experimental": 1}
PROCESOS_MAX = 6
CARPETAS_DATOS = (
    "PCARS2-AI/logs/learning",
    "PCARS2-AI/logs/teaching",
    "PCARS2-AI/logs/imitation",
    "PCARS2-AI/data",
    "PCARS2-AI/models",
    "experimental/data",
    "experimental/logs",
    "video_vuelta/data",
)
ENLACE = re.compile(r"\]\(<?([^)>\s]+)>?\)")
CODIGO = re.compile(r"```.*?```|`[^`\n]*`", re.DOTALL)
CUENTA = re.compile(r"(\d+) (passed|failed|errors?|skipped|xfailed|xpassed)")


def titulo(texto: str) -> None:
    print(f"\n== {texto}", flush=True)


def ejecutar(orden: list[str], carpeta: Path = RAIZ) -> subprocess.CompletedProcess[str]:
    entorno = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    return subprocess.run(
        orden, capture_output=True, text=True, encoding="utf-8", errors="replace", env=entorno, cwd=carpeta
    )


def pruebas() -> int:
    """Pasa las cuatro suites, cada una desde su carpeta. Devuelve cuántas fallan."""
    titulo("Pruebas")
    trabajos: list[tuple[str, list[str]]] = []
    for suite, trozos in SUITES.items():
        archivos = sorted(str(a.relative_to(RAIZ / suite)) for a in (RAIZ / suite / "tests").rglob("test_*.py"))
        trabajos += [(suite, archivos[i::trozos]) for i in range(trozos)]

    def pasar(trabajo: tuple[str, list[str]]) -> subprocess.CompletedProcess[str]:
        suite, archivos = trabajo
        return ejecutar([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *archivos], RAIZ / suite)

    with ThreadPoolExecutor(PROCESOS_MAX) as grupo:
        resultados = list(grupo.map(pasar, trabajos))

    fallan = 0
    for suite in SUITES:
        suyos = [r for (nombre, _), r in zip(trabajos, resultados) if nombre == suite]
        cuentas: dict[str, int] = {}
        for r in suyos:
            for n, tipo in CUENTA.findall((r.stdout.strip().splitlines() or [""])[-1]):
                cuentas[tipo] = cuentas.get(tipo, 0) + int(n)
        mal = any(r.returncode for r in suyos)
        fallan += mal
        detalle = ", ".join(f"{n} {tipo}" for tipo, n in cuentas.items()) or "sin resultado"
        print(f"  {'FALLA' if mal else 'bien '} {suite}: {detalle}")
        for r in suyos:
            if r.returncode:
                lineas = [x for x in r.stdout.splitlines() if x.startswith(("FAILED", "ERROR"))]
                for linea in lineas or (r.stdout + r.stderr).strip().splitlines()[-5:]:
                    print(f"        {linea}")
    return fallan


def analizadores() -> int:
    titulo("ruff y basedpyright")
    ordenes = {
        "ruff": [sys.executable, "-m", "ruff", "check", "--no-cache", "--output-format", "concise", "."],
        "basedpyright": [sys.executable, "-m", "basedpyright"],
    }
    with ThreadPoolExecutor(len(ordenes)) as grupo:
        resultados = dict(zip(ordenes, grupo.map(ejecutar, ordenes.values())))
    for nombre, r in resultados.items():
        lineas = (r.stdout.strip() or r.stderr.strip()).splitlines() or ["sin salida"]
        print(f"  {'FALLA' if r.returncode else 'bien '} {nombre}: {lineas[-1]}")
        if r.returncode:
            errores = [x.strip() for x in lineas if " - error" in x] or lineas
            print("\n".join(f"        {x}" for x in errores[:30]))
    return sum(1 for r in resultados.values() if r.returncode)


def versionados() -> list[Path]:
    r = ejecutar(["git", "ls-files", "-co", "--exclude-standard", "-z"])
    return [RAIZ / n for n in r.stdout.split("\0") if n and (RAIZ / n).is_file()]


def enlaces_rotos(archivos: list[Path]) -> int:
    titulo("Enlaces de los documentos")
    rotos = 0
    for archivo in archivos:
        if archivo.suffix != ".md":
            continue
        for destino in ENLACE.findall(CODIGO.sub("", archivo.read_text(encoding="utf-8"))):
            ruta = destino.split("#")[0]
            if not ruta or "://" in ruta or ruta.startswith("mailto:"):
                continue
            if not (archivo.parent / ruta.replace("%20", " ")).exists():
                rotos += 1
                print(f"  {archivo.relative_to(RAIZ)}: {destino}")
    print(f"  {rotos} rotos" if rotos else "  todos bien")
    return rotos


def archivos_largos(archivos: list[Path]) -> None:
    titulo(f"Código de más de {LINEAS_MAX} líneas y documentos de más de 100 kB")
    for archivo in archivos:
        nombre = archivo.relative_to(RAIZ)
        if archivo.suffix == ".py":
            lineas = len(archivo.read_text(encoding="utf-8-sig").splitlines())
            if lineas > LINEAS_MAX:
                print(f"  {lineas:5d} líneas  {nombre}")
        elif archivo.suffix == ".md" and archivo.stat().st_size > 100_000:
            print(f"  {archivo.stat().st_size / 1000:5.0f} kB      {nombre}")


def datos() -> None:
    titulo("Datos que no están en git")
    for nombre in CARPETAS_DATOS:
        archivos = [a for a in (RAIZ / nombre).rglob("*") if a.is_file()]
        print(f"  {sum(a.stat().st_size for a in archivos) / 1e9:6.2f} GB  {len(archivos):5d} archivos  {nombre}")
    logs = sorted((RAIZ / "PCARS2-AI/logs/learning").glob("2*.jsonl"))
    if logs:
        ultimo = logs[-1]
        fecha = datetime.fromtimestamp(ultimo.stat().st_mtime)
        print(f"  última sesión: {ultimo.name} ({fecha:%Y-%m-%d %H:%M}, hace {(datetime.now() - fecha).days} días)")
        if not ultimo.with_suffix(".html").exists():
            print("  la última sesión no tiene informe HTML (informe_c0.py)")


def estado_git() -> None:
    titulo("Git")
    print(f"  último commit: {ejecutar(['git', 'log', '-1', '--format=%h %ad %s', '--date=short']).stdout.strip()[:110]}")
    lineas = ejecutar(["git", "status", "-sb"]).stdout.rstrip().splitlines()
    print("  " + "\n  ".join(lineas[:15]))
    if len(lineas) > 1:
        print("  Hay cambios sin commit: cada log guarda el hash de HEAD, así que commit antes de lanzar una sesión.")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    fallos = pruebas()
    if "--pruebas" in sys.argv:
        return 1 if fallos else 0
    fallos += analizadores()
    archivos = versionados()
    fallos += enlaces_rotos(archivos)
    archivos_largos(archivos)
    datos()
    estado_git()
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
