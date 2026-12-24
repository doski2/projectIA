"""Lector de clima y rivales: solo escucha el UDP del juego y no envía nada (ni pedales, ni volante, ni teclas).

Sirve en cualquier pista y con cualquier coche, sin referencia. Se deja abierto durante un entrenamiento, una clasificación o una carrera, y apunta en
`experimental/logs/clima_<fecha>.jsonl`:

- `pista`: nombre, variante y longitud.
- `clima`: temperatura de ambiente y pista, lluvia, nieve y viento, cada vez que cambian (el juego lo manda cada ~10 s).
- `rivales`: cada `--cada` segundos, distancia en la vuelta, puesto, vuelta y posición de cada coche activo.
- `tiempos`: mejor y última vuelta de cada coche, cuando cambian.
- `crudo`: un paquete entero de cada tipo cada 60 s, para comprobar los campos.

SIN COMPROBAR con el juego: las posiciones y los tiempos de los rivales salen de la estructura publicada del UDP. El clima y la distancia en la vuelta sí se usan ya.
Ctrl+C para terminar; al cerrar imprime el resumen. El juego
manda los paquetes a todos los programas que escuchan, así que puede ir junto a Second Monitor.

Uso:
    python experimental/common/registro_clima.py --nombre entreno1
"""

from __future__ import annotations

import argparse
import json
import socket
import struct
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, TextIO

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "PCARS2-AI" / "src"))

from session_log import conditions_diag  # noqa: E402
from telemetry_udp import (  # noqa: E402
    PACKET_GAME_STATE, PACKET_RACE_DEF, PACKET_TIME_STATS, PACKET_TIMINGS, SMS_UDP_BUFFER_SIZE, SMS_UDP_PORT, parse_game_state, parse_race_data,
)

N_COCHES = 32
CRUDO_S = 60.0
CLIMA = ("ambient_c", "track_c", "rain", "snow", "wind_speed")


def leer_rivales(data: bytes) -> List[Dict[str, Any]]:
    """Coches activos del paquete de tiempos (tipo 3): 32 bloques de 32 bytes desde el byte 33. `yo` = coche del jugador."""
    if len(data) < 1059:
        return []
    local = struct.unpack_from("<H", data, 1057)[0]
    out = []
    for i in range(N_COCHES):
        o = 33 + i * 32
        if not data[o + 14] & 0x80:  # bit 7 del puesto = coche activo
            continue
        x, y, z = struct.unpack_from("<3h", data, o)
        out.append({"i": i, "yo": i == local, "puesto": data[o + 14] & 0x7F, "vuelta": data[o + 21], "dist": struct.unpack_from("<H", data, o + 12)[0],
                    "t": round(struct.unpack_from("<f", data, o + 22)[0], 3), "pos": [x, y, z], "box": data[o + 17], "estado": data[o + 20]})
    return out


def leer_tiempos(data: bytes) -> Dict[int, List[float]]:
    """{coche: [mejor vuelta, última vuelta]} del paquete de estadísticas (tipo 7): 32 bloques de 32 bytes desde el byte 16; solo los que tienen algún tiempo."""
    if len(data) < 1040:
        return {}
    pares = {i: struct.unpack_from("<2f", data, 16 + i * 32) for i in range(N_COCHES)}
    return {i: [round(a, 3), round(b, 3)] for i, (a, b) in pares.items() if 0.0 < a < 3600.0 or 0.0 < b < 3600.0}


def _texto(s: str) -> str:
    """El juego deja basura detrás del primer byte 0."""
    return s.split("\x00", 1)[0].strip()


def fmt(s: float) -> str:
    m = int(round(s * 1000))
    return f"{m // 60000}:{m % 60000 / 1000:06.3f}"


class Registro:
    """Recibe paquetes sueltos (`paquete`) y escribe solo lo que cambia. Sin red, para poder probarlo."""

    def __init__(self, fh: TextIO, cada_s: float = 1.0, aviso: Callable[[str], None] = print):
        self.fh, self.cada_s, self.aviso = fh, cada_s, aviso
        self.pista: Optional[dict] = None
        self.climas: List[dict] = []
        self.tiempos: Dict[int, List[float]] = {}
        self.yo: Optional[int] = None
        self.max_coches = 0
        self._crudo: Dict[int, float] = {}
        self._rivales_t: Optional[float] = None

    def escribir(self, t: float, tipo: str, **datos: Any) -> None:
        self.fh.write(json.dumps({"t_s": round(t, 2), "type": tipo, **datos}, ensure_ascii=False) + "\n")
        self.fh.flush()

    def paquete(self, data: bytes, t: float) -> None:
        if len(data) < 12:
            return
        tipo = data[10]
        if tipo not in (PACKET_RACE_DEF, PACKET_TIMINGS, PACKET_GAME_STATE, PACKET_TIME_STATS):
            return
        if tipo not in self._crudo or t - self._crudo[tipo] >= CRUDO_S:
            self._crudo[tipo] = t
            self.escribir(t, "crudo", paquete=tipo, hex=data.hex())
        if tipo == PACKET_GAME_STATE:
            self._clima(data, t)
        elif tipo == PACKET_RACE_DEF:
            r = parse_race_data(data)
            pista = None if r is None else {"nombre": _texto(r.track_location), "variante": _texto(r.track_variation), "longitud_m": round(r.track_length, 1)}
            if pista and pista != self.pista:
                self.pista = pista
                self.escribir(t, "pista", **pista)
                self.aviso(f"[Clima] Pista: {pista['nombre']} {pista['variante']} ({pista['longitud_m']:g} m)")
        elif tipo == PACKET_TIMINGS:
            if self._rivales_t is None or t - self._rivales_t >= self.cada_s:
                self._rivales_t = t
                coches = leer_rivales(data)
                self.yo = next((c["i"] for c in coches if c["yo"]), self.yo)
                self.max_coches = max(self.max_coches, len(coches))
                if coches:
                    self.escribir(t, "rivales", coches=coches)
        else:
            nuevos = leer_tiempos(data)
            if nuevos and nuevos != self.tiempos:
                self.tiempos = nuevos
                self.escribir(t, "tiempos", coches={str(i): v for i, v in nuevos.items()})

    def _clima(self, data: bytes, t: float) -> None:
        c = conditions_diag(parse_game_state(data))
        if c is None:
            return
        c = {k: c[k] for k in CLIMA}
        if self.climas and {k: self.climas[-1][k] for k in CLIMA} == c:
            return
        self.climas.append({"t_s": round(t, 1), **c})
        self.escribir(t, "clima", **c)
        self.aviso(f"[Clima] {t / 60:5.1f} min: pista {c['track_c']} °C, ambiente {c['ambient_c']} °C, lluvia {c['rain']}, nieve {c['snow']}, viento {c['wind_speed']}")

    def resumen(self) -> str:
        lin = ["", "Resumen"]
        if self.pista:
            lin.append(f"  Pista: {self.pista['nombre']} {self.pista['variante']}")
        if self.climas:
            def rango(k: str) -> str:
                v = [c[k] for c in self.climas]
                return f"{v[0]}" if min(v) == max(v) else f"{v[0]} al empezar, {v[-1]} al acabar (de {min(v)} a {max(v)})"
            lin += [f"  Temperatura de pista (°C): {rango('track_c')}", f"  Temperatura ambiente (°C): {rango('ambient_c')}",
                    f"  Lluvia (0-255): {rango('rain')}", f"  Nieve (0-255): {rango('snow')}"]
        else:
            lin.append("  Clima: no ha llegado ningún dato")
        lin.append(f"  Coches vistos a la vez: {self.max_coches}")
        mejores = sorted((v[0], i) for i, v in self.tiempos.items() if v[0] > 0)
        if mejores:
            lin.append("  Mejores vueltas (sin comprobar todavía contra la tabla del juego):")
            lin += [f"    {n}. coche {i}{' (tú)' if i == self.yo else ''}: {fmt(s)}" for n, (s, i) in enumerate(mejores, 1)]
        return "\n".join(lin)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nombre", default="", help="Se añade al nombre del archivo (p. ej. entreno1)")
    ap.add_argument("--minutos", type=float, default=0.0, help="Para solo al cabo de estos minutos (0 = hasta Ctrl+C)")
    ap.add_argument("--cada", type=float, default=1.0, help="Segundos entre apuntes de los rivales")
    a = ap.parse_args()
    limpio = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in a.nombre)
    ruta = REPO / "experimental" / "logs" / f"clima_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}{'_' + limpio if limpio else ''}.jsonl"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("0.0.0.0", SMS_UDP_PORT))
    sock.settimeout(1.0)
    print(f"[Clima] Solo leo, no conduzco. Archivo: {ruta}\n[Clima] Ctrl+C para terminar.")
    t0 = time.monotonic()
    ultimo = t0
    with open(ruta, "w", encoding="utf-8", newline="\n") as fh:
        reg = Registro(fh, cada_s=a.cada)
        try:
            while not a.minutos or time.monotonic() - t0 < a.minutos * 60:
                try:
                    data, _ = sock.recvfrom(SMS_UDP_BUFFER_SIZE)
                except socket.timeout:
                    if time.monotonic() - ultimo > 15:
                        print("[Clima] No llega nada del juego (¿en pausa o en un menú?)")
                        ultimo = time.monotonic()
                    continue
                ultimo = time.monotonic()
                reg.paquete(data, ultimo - t0)
        except KeyboardInterrupt:
            pass
        finally:
            sock.close()
            print(reg.resumen())
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    raise SystemExit(main())
