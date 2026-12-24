"""Valida un comando de `aislado.py` SIN lanzar la sesión (memoria «No ejecutar aislado.py para probar»).

Nunca ejecuta el bloque `if __name__ == "__main__"` de `aislado.py`: solo el texto que **construye** su parser (de `ap = argparse.ArgumentParser` a
`a = ap.parse_args()`, sin llamadas a `run_isolated` ni a `subprocess`), y después funciones puras: las comprobaciones de `--curve-adapt*` y de A2 copiadas
del bloque, `build_argv`, `learn_driver.parse_args` y `curve_adapt_cli.build` (que imprime canales, cotas y mapas).

Uso: `python validar_comando.py <archivo con el comando>` (una línea: `…python.exe …aislado.py --opciones…`).
"""

from __future__ import annotations

import argparse
import inspect
import io
import shlex
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "experimental" / "common"), str(REPO / "PCARS2-AI" / "src"), str(REPO / "experimental")]

import aislado  # noqa: E402
import curve_adapt_cli as cli  # noqa: E402
import learn_driver  # noqa: E402

CONDICIONES = {"rain": 0, "track_c": 16, "ambient_c": 12, "tyre_start_c": 85.0, "compound": "Lisos/Lisos/Lisos/Lisos"}


def aislado_parser() -> argparse.ArgumentParser:
    src = Path(aislado.__file__).read_text(encoding="utf-8")
    body = src[src.index("    ap = argparse.ArgumentParser(description=__doc__)"):src.index("    a = ap.parse_args()")]
    if "run_isolated" in body or "subprocess" in body:
        raise SystemExit("el texto del parser de aislado.py llama a algo más que add_argument: no se ejecuta")
    ns = {k: getattr(aislado, k) for k in dir(aislado) if not k.startswith("__") and k not in ("run_isolated", "subprocess")}
    ns["__doc__"] = aislado.__doc__
    exec("\n".join(line[4:] for line in body.splitlines()), ns)  # noqa: S102 - solo add_argument del propio repo
    return ns["ap"]


def main() -> int:
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    cmd = Path(sys.argv[1]).read_text(encoding="utf-8").strip().strip("`")
    toks = shlex.split(cmd, posix=False)
    toks = toks[next(i for i, t in enumerate(toks) if t.endswith("aislado.py")) + 1:]
    a = aislado_parser().parse_args(toks)
    print("1) aislado.py acepta las opciones")
    problems = []
    if a.curve_adapt and (a.lat_adapt or a.exit_adapt or a.brake_adapt):
        problems.append("--curve-adapt con sus alias")
    if a.curve_adapt_fixed and a.curve_adapt_save:
        problems.append("--curve-adapt-fixed con --curve-adapt-save")
    if a.curve_adapt_no_cond_trim and not a.curve_adapt_load:
        problems.append("--curve-adapt-no-cond-trim sin --curve-adapt-load")
    if a.curve_adapt_lat_real_max and not 8.0 <= a.curve_adapt_lat_real_max <= 20.0:
        problems.append("--curve-adapt-lat-real-max fuera de 8-20")
    err = aislado.a2_error(a.ident, a.max_gear, a.lat_accel_limit, a.teacher_only, a.experiment, a.speed_band, aislado.ident_max_cap_kmh(a.max_gear))
    if err:
        problems.append(err)
    for m in a.curve_adapt_load:
        if not Path(m.split("=", 1)[-1]).is_file():
            problems.append(f"no existe el mapa {m}")
    if problems:
        print("   PROBLEMAS: " + "; ".join(problems))
        return 1
    print("2) comprobaciones de --curve-adapt y de A2 bien; los mapas existen")
    params = inspect.signature(aislado.build_argv).parameters
    kw = {k: getattr(a, k) for k in params if hasattr(a, k) and k not in ("python", "experiment", "speed_band", "laps")}
    argv = aislado.build_argv(Path("python"), a.experiment, a.speed_band, a.laps, **kw)
    sys.argv = argv[1:]
    la = learn_driver.parse_args()
    print("3) learn_driver acepta el argv de build_argv")
    rt = cli.build(la, la.reference, 3567.01)
    if rt is not None:
        rt.adapter.start(CONDICIONES, setup=None)
        print("4) ajuste por curva: aprende" if rt.adapter.cfg.learn else "4) ajuste por curva: fijo", "| guarda en", rt.save_path or "-")
        for ch in rt.adapter.channels:
            print(f"   {ch} de partida: " + " ".join(f"C{k}={v:g}" for k, v in rt.adapter.values(ch).items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
