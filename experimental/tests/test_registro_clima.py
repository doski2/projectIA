import io
import json
import struct

from experimental.common import registro_clima as rc


def _clima(pista=13, ambiente=8, lluvia=0):
    d = bytearray(24)
    d[10] = 4
    struct.pack_into("2b", d, 15, ambiente, pista)
    d[17] = lluvia
    return bytes(d)


def _tiempos(coches, local=0):
    d = bytearray(1059)
    d[10] = 3
    struct.pack_into("<H", d, 1057, local)
    for i, (dist, puesto, vuelta, t, pos) in coches.items():
        o = 33 + i * 32
        struct.pack_into("<3h", d, o, *pos)
        struct.pack_into("<H", d, o + 12, dist)
        d[o + 14] = 0x80 | puesto
        d[o + 21] = vuelta
        struct.pack_into("<f", d, o + 22, t)
    return bytes(d)


def _estadisticas(vueltas):
    d = bytearray(1040)
    d[10] = 7
    for i, (mejor, ultima) in vueltas.items():
        struct.pack_into("<2f", d, 16 + i * 32, mejor, ultima)
    return bytes(d)


def _registro():
    fh = io.StringIO()
    return rc.Registro(fh, aviso=lambda _: None), lambda: [json.loads(x) for x in fh.getvalue().splitlines()]


def test_el_clima_solo_se_apunta_cuando_cambia():
    reg, filas = _registro()
    for t, p in ((0, _clima()), (10, _clima()), (20, _clima(pista=15)), (30, _clima(pista=15, lluvia=90))):
        reg.paquete(p, t)
    assert [(f["track_c"], f["rain"]) for f in filas() if f["type"] == "clima"] == [(13, 0), (15, 0), (15, 90)]
    assert "13 al empezar, 15 al acabar" in reg.resumen()


def test_los_rivales_son_los_coches_activos_con_su_distancia_y_posicion():
    reg, filas = _registro()
    p = _tiempos({0: (406, 3, 2, 16.8, (335, 10, 62)), 5: (900, 1, 2, 30.0, (-120, 4, -7))}, local=0)
    reg.paquete(p, 0.0)
    reg.paquete(p, 0.4)  # antes de `cada_s`: no se repite
    riv = [f for f in filas() if f["type"] == "rivales"]
    assert len(riv) == 1
    yo, otro = riv[0]["coches"]
    assert yo["yo"] and yo["dist"] == 406 and yo["puesto"] == 3
    assert not otro["yo"] and otro["i"] == 5 and otro["pos"] == [-120, 4, -7] and otro["vuelta"] == 2


def test_mejores_vueltas_ordenadas_y_sin_las_vacias():
    reg, _ = _registro()
    reg.paquete(_tiempos({0: (1, 2, 1, 1.0, (0, 0, 0)), 3: (1, 1, 1, 1.0, (0, 0, 0))}), 0.0)
    reg.paquete(_estadisticas({0: (100.44, 100.6), 3: (97.746, 98.1), 4: (-1.0, -1.0)}), 1.0)
    res = reg.resumen()
    assert "1. coche 3: 1:37.746" in res and "2. coche 0 (tú): 1:40.440" in res and "coche 4" not in res


def test_paquetes_cortos_o_de_otro_tipo_no_rompen():
    reg, filas = _registro()
    reg.paquete(b"", 0.0)
    reg.paquete(bytes(20), 0.0)
    assert rc.leer_rivales(b"\x00" * 50) == [] and rc.leer_tiempos(b"\x00" * 50) == {}
    assert filas() == [] and "no ha llegado" in reg.resumen()


def test_fmt_no_redondea_a_sesenta():
    assert rc.fmt(119.9996) == "2:00.000"


def test_el_nombre_de_la_pista_se_corta_en_el_primer_cero():
    reg, filas = _registro()
    d = bytearray(308)
    d[10] = 1
    struct.pack_into("<f", d, 44, 3567.0)
    d[48:59] = b"SUGO\x00\xcb\x8ebasu"
    d[112:116] = b"GP\x00\xff"
    reg.paquete(bytes(d), 0.0)
    pista = next(f for f in filas() if f["type"] == "pista")
    assert (pista["nombre"], pista["variante"], pista["longitud_m"]) == ("SUGO", "GP", 3567.0)
