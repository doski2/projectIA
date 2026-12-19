# Pendiente de circuito_virtual

Estado al **2026-12-19** (V1-V142; última sesión, la del 2026-12-19). Aquí va **solo lo vigente**: qué toca, los comandos
y las reglas. Cuando algo se termina, sale de aquí: la decisión y sus cifras van a `DECISIONES.md` y la historia a
`DIARIO.md`.

- **Lo anterior** (recetas superadas, comandos viejos, tablas por sesión): [PENDIENTE_ARCHIVO.md](PENDIENTE_ARCHIVO.md),
  copia íntegra de este documento al 2026-11-21.
- **Lo que no es del circuito** (rampa del BC, PPO, daño de motor P26, controles de seco, reentreno v2):
  `experimental/docs/PENDIENTE.md`. El plan general, en [PLAN.md](PLAN.md).
- **Las «V»** son entradas de `DECISIONES.md`, no versiones del software; la versión es el commit de git, que cada log
  guarda en su cabecera.

## Dónde estamos

| | Seco | Nieve / mojado |
| --- | --- | --- |
| **Mejor vuelta** | **1:40.678** (V142, `20261219T204530Z`, tope 175, barra trasera en 6, pista 13 °C); **base medida: 1:42.215 de media** en 7 vueltas (V135) | **2:13.8** (V128, `20261120T235705Z`), aún bajando ≈ 0,3 s por vuelta |
| **Receta** | Banda 175 (V141; 155 hasta V139), 4.ª marcha, cambio a 7400 rpm, preview 0,5, `k_heading` 1,0, `--curve-adapt --curve-adapt-linked` | Banda 110, lateral base 5, frenada 5, círculos 6 / 7, neumáticos de lluvia, `--curve-adapt` |
| **Mapa de partida** (`pistas/sugo_gp/mapas_curva/`) | Barra en 6: `seco_b175_pv05_t13_medir6.json` con la pista a 13 °C (sin medir, V142) y `seco_b155_pv05_t18_medir5.json` con 18 °C. Barra en 2: `seco_b155_pv05_t18_medir4.json` (medido en V135) | `nieve_b110_t13.json` |
| **Condiciones** | Pista 18 °C, ambiente 10 °C, nublado, viento 0 | Pista 13 °C, ambiente 10 °C, `rain` 91-102 |
| **Siguiente** | «medir 6» con el tope en 175 (pista 13 °C); repetir «medir 5» cuando haya 18 / 10 °C | Banda 110 otra vez |

- **Línea de referencia:** `sugo_optima_a1mu9c12d11.json` (V105), con el pasillo medido por vídeo.
- **Ajuste por curva** (`curve_adapt.py`, V124): tres canales por curva en valores absolutos, `lat` (límite lateral), `exit`
  (gas de salida) y `brake` (frenada). Las opciones `--lat/exit/brake-adapt*` son alias. Además del mapa limpio escribe
  `<mapa>_ultimo.json` en cada vuelta. Con `--curve-adapt-linked` (V130), lo que pasa en una curva sin frenada previa también
  frena a la anterior (C5 → C6). Con `--curve-adapt-exit-to-lat` (V136-V137), la salida mala que no arregla el gas la paga `lat`.
- **Qué limita el tiempo, lo primero (V139-V141):** las rectas. Con 175 el coche levanta ≈ 5 km/h antes del tope en la de meta
  y sale de C14 con el gas recortado; el simulador da otros −0,3 s con 185.
- **Y en las curvas (V134, V137):** con este reglaje, subir `lat` ya casi no da tiempo. C1-C2 se sale a 15,5
  de `lat` (V134) y C2 se abre 2,7 m a 15,96 (V137) y 2,9 m a 15,45 (V142); C4 no gana por encima de 15,2 y C10 se abre desde 15,8. C7, C8, C9 y C14 llegan limpias a la cota de 16,5. La mayor pérdida que queda (≈ 1,1 s en V125,
  cota superior) es la salida con el gas recortado, que se gana con reglaje y trazada.
- **Código:** `log_schema` 5. Cada opción del teacher es opt-in y su valor por defecto es el de producción.

## AL RETOMAR

**Garaje antes de cada sesión:** diferencial 60°, frenos 55/45, control de tracción 10 %, ABS 75 %, presiones 1,25 / 1,15 bar,
**barra trasera 6 N/mm** (en prueba, V138)
y **12 L de gasolina** (≈ 0,7-1 L por vuelta). Tiene que coincidir con `pistas/sugo_gp/reglaje_vigente.json`; si se cambia
algo, se actualiza ese archivo. Anotar pista y ambiente, `git status` limpio y Ctrl+C a mano.

### En seco, por orden

1. **«Medir 6»**, 8 vueltas con `seco_b175_pv05_t13_medir6.json` congelado, el tope en 175 y la barra en 6. Base: media de
   1:40.885 en V142, con la pista a 13 °C y el ambiente a 8 °C (se compara solo si está parecida). Vale si la media baja de
   1:40.89 sin salidas y C1 y C2 derivan menos de 5,5° a la salida. **Usuario delante y Ctrl+C.**

   Después, **«tope 185»** con el mismo mapa: antes hay que subir el techo de la 4.ª en `ident_maneuver.py` (hoy 175).
2. **Repetir «medir 5»**, 8 vueltas, cuando la pista esté a 18 °C y el ambiente a 10 °C (la temperatura va en tiempo real).
   Frente a V135: media de 1:42.198 con el cálculo de pausas de V137-V139. La barra se queda en 6 si la media baja de 1:42.10
   sin salidas; si no, vuelve a 2 (garaje y `reglaje_vigente.json`). Si lo ganado está solo en C5-C6, medir `medir5` también con
   la barra en 2 antes de decidir (V138).
3. **Volante**, con las velocidades definitivas: oscila una vez por segundo en C2 y C9 (V139). Una ganancia por sesión
   (contravolante, `k_heading`, anticipación), y el canal `steer` por curva si no basta: [DISENO_STEER_ADAPT.md](DISENO_STEER_ADAPT.md),
   sin código.
4. **Umbrales provisionales** del ajuste: fijarlos con lo visto (la deriva ya roza 5,5°) y, si hace falta, pasos más finos
   de `exit` y `brake` cerca del límite.
5. **Resto del reglaje**, un cambio cada vez con «aprender» + «medir» (ver «Bloque de reglaje»).
6. **Datos «oro»** del teacher estable para el BC v2, y otra pista.

Los comandos están en «Comandos vigentes».

### Si nieva o llueve

Banda 110 otra vez, 12 vueltas, aprendiendo desde `nieve_b110_t13.json`. La banda se sube cuando los tiempos se estabilicen.
La nieve que cae cuenta como lluvia (V126). Vigilar el daño de motor si la sesión pasa de media hora (V127) y la deriva, que ya
llega a 4,1° (V128).

### Por decidir con el usuario

- Las tres preguntas del § 4 de `DISENO_STEER_ADAPT.md`.
- Si `observaciones_pasillo_d11.json` sustituye a `observaciones_logs.json`: recomendado que sí, sin prisa.

## Comandos vigentes

Los lanza el usuario, con el juego delante y Ctrl+C si el coche oscila o se sale. Una sesión nueva cambia **una** opción y el
nombre del experimento. Antes de dar por bueno un comando: `experimental/common/validar_comando.py <archivo con el comando>`.

**«medir 5», repetición** (seco; solo con la pista a 18 °C y el ambiente a 10 °C):

```text
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\experimental\common\aislado.py --teacher-only --speed-band 155 --max-gear 4 --upshift-rpm 7400 --lat-accel-limit 9.5 --steer-ff-gain 0.003 --steer-ff-v0-kmh 0 --steer-ff-cap-kmh 100 --steer-preview-s 0.5 --steer-slip-gain 8 --lat-gain-v0-kmh 70 --steer-heading-gain 1.0 --throttle-max 1.0 --brake-decel-straight 11 --brake-overspeed-straight-ms 2.5 --brake-slip-limit 0.25 --brake-slip-hold 0.85 --pedal-technique --brake-profile --brake-circle 10 --exit-circle 18 --profile-peak-min-m 60 --profile-peak-min-kmh 8 --curve-adapt --curve-adapt-fixed --curve-adapt-load C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\mapas_curva\seco_b155_pv05_t18_medir5.json --curve-adapt-max lat=16.5 --reference C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\sugo_optima_a1mu9c12d11.json --experiment a2_optA1mu9c12_155_g4_up7400_lat95_slip8_v70_ff0_cap100_pv05_kh10_gas1_fr11_perfil_c10_slip_exit18_curva_mide5b_barra6_cota165_dif60_frenos55_comb12_refd11_l8 --laps 8
```

**«aprender» con el tope en 175** (seco; hecha en V142, es la plantilla para aprender):

```text
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\experimental\common\aislado.py --teacher-only --speed-band 175 --max-gear 4 --upshift-rpm 7400 --lat-accel-limit 9.5 --steer-ff-gain 0.003 --steer-ff-v0-kmh 0 --steer-ff-cap-kmh 100 --steer-preview-s 0.5 --steer-slip-gain 8 --lat-gain-v0-kmh 70 --steer-heading-gain 1.0 --throttle-max 1.0 --brake-decel-straight 11 --brake-overspeed-straight-ms 2.5 --brake-slip-limit 0.25 --brake-slip-hold 0.85 --pedal-technique --brake-profile --brake-circle 10 --exit-circle 18 --profile-peak-min-m 60 --profile-peak-min-kmh 8 --curve-adapt --curve-adapt-linked --curve-adapt-pause-severe --curve-adapt-exit-to-lat --curve-adapt-lat-high-up 0.02 --curve-adapt-load C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\mapas_curva\seco_b155_pv05_t18_medir5.json --curve-adapt-max lat=16.5 --curve-adapt-lat-real-max 15.5 --curve-adapt-save C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\mapas_curva\seco_b175_pv05_t13_aprende5.json --reference C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\sugo_optima_a1mu9c12d11.json --experiment a2_optA1mu9c12_175_g4_up7400_lat95_slip8_v70_ff0_cap100_pv05_kh10_gas1_fr11_perfil_c10_slip_exit18_curva_tope175_aprende5_barra6_165_real155_paso2_salidalat_dif60_frenos55_comb12_refd11_l14 --laps 14
```

**«medir 6»** (seco, la próxima sesión; es también la plantilla para medir otro tope: se cambian `--speed-band` y el nombre):

```text
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\experimental\common\aislado.py --teacher-only --speed-band 175 --max-gear 4 --upshift-rpm 7400 --lat-accel-limit 9.5 --steer-ff-gain 0.003 --steer-ff-v0-kmh 0 --steer-ff-cap-kmh 100 --steer-preview-s 0.5 --steer-slip-gain 8 --lat-gain-v0-kmh 70 --steer-heading-gain 1.0 --throttle-max 1.0 --brake-decel-straight 11 --brake-overspeed-straight-ms 2.5 --brake-slip-limit 0.25 --brake-slip-hold 0.85 --pedal-technique --brake-profile --brake-circle 10 --exit-circle 18 --profile-peak-min-m 60 --profile-peak-min-kmh 8 --curve-adapt --curve-adapt-fixed --curve-adapt-load C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\mapas_curva\seco_b175_pv05_t13_medir6.json --curve-adapt-max lat=16.5 --reference C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\sugo_optima_a1mu9c12d11.json --experiment a2_optA1mu9c12_175_g4_up7400_lat95_slip8_v70_ff0_cap100_pv05_kh10_gas1_fr11_perfil_c10_slip_exit18_curva_tope175_mide6_barra6_cota165_dif60_frenos55_comb12_refd11_l8 --laps 8
```

**«aprender»** (seco; hecha en V138 con la barra en 6, es la plantilla para aprender tras un cambio de reglaje):

```text
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\experimental\common\aislado.py --teacher-only --speed-band 155 --max-gear 4 --upshift-rpm 7400 --lat-accel-limit 9.5 --steer-ff-gain 0.003 --steer-ff-v0-kmh 0 --steer-ff-cap-kmh 100 --steer-preview-s 0.5 --steer-slip-gain 8 --lat-gain-v0-kmh 70 --steer-heading-gain 1.0 --throttle-max 1.0 --brake-decel-straight 11 --brake-overspeed-straight-ms 2.5 --brake-slip-limit 0.25 --brake-slip-hold 0.85 --pedal-technique --brake-profile --brake-circle 10 --exit-circle 18 --profile-peak-min-m 60 --profile-peak-min-kmh 8 --curve-adapt --curve-adapt-linked --curve-adapt-pause-severe --curve-adapt-exit-to-lat --curve-adapt-lat-high-up 0.02 --curve-adapt-load C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\mapas_curva\seco_b155_pv05_t18_medir4.json --curve-adapt-max lat=16.5 --curve-adapt-lat-real-max 15.5 --curve-adapt-save C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\mapas_curva\seco_b155_pv05_t18_barra6.json --reference C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\sugo_optima_a1mu9c12d11.json --experiment a2_optA1mu9c12_155_g4_up7400_lat95_slip8_v70_ff0_cap100_pv05_kh10_gas1_fr11_perfil_c10_slip_exit18_curva_aprende_barra6_165_real155_paso2_salidalat_dif60_frenos55_comb12_refd11_l14 --laps 14
```

**«cota»** (seco; hecha en V134, es la plantilla para volver a aprender por encima de 14,6):

```text
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\experimental\common\aislado.py --teacher-only --speed-band 155 --max-gear 4 --upshift-rpm 7400 --lat-accel-limit 9.5 --steer-ff-gain 0.003 --steer-ff-v0-kmh 0 --steer-ff-cap-kmh 100 --steer-preview-s 0.5 --steer-slip-gain 8 --lat-gain-v0-kmh 70 --steer-heading-gain 1.0 --throttle-max 1.0 --brake-decel-straight 11 --brake-overspeed-straight-ms 2.5 --brake-slip-limit 0.25 --brake-slip-hold 0.85 --pedal-technique --brake-profile --brake-circle 10 --exit-circle 18 --profile-peak-min-m 60 --profile-peak-min-kmh 8 --curve-adapt --curve-adapt-linked --curve-adapt-pause-severe --curve-adapt-lat-high-up 0.02 --curve-adapt-load C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\mapas_curva\seco_b155_pv05_t18.json --curve-adapt-max lat=16.5 --curve-adapt-lat-real-max 15.5 --curve-adapt-save C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\mapas_curva\seco_b155_pv05_t18_cota2.json --reference C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\sugo_optima_a1mu9c12d11.json --experiment a2_optA1mu9c12_155_g4_up7400_lat95_slip8_v70_ff0_cap100_pv05_kh10_gas1_fr11_perfil_c10_slip_exit18_curva_cota2_165_real155_paso2_dif60_frenos55_comb12_refd11_l14 --laps 14
```

**«medir»** (seco; hecha en V135, es la plantilla para medir otro mapa; sin `--curve-adapt-max lat=16.5` el mapa se recorta a 14,6 sin avisar):

```text
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\experimental\common\aislado.py --teacher-only --speed-band 155 --max-gear 4 --upshift-rpm 7400 --lat-accel-limit 9.5 --steer-ff-gain 0.003 --steer-ff-v0-kmh 0 --steer-ff-cap-kmh 100 --steer-preview-s 0.5 --steer-slip-gain 8 --lat-gain-v0-kmh 70 --steer-heading-gain 1.0 --throttle-max 1.0 --brake-decel-straight 11 --brake-overspeed-straight-ms 2.5 --brake-slip-limit 0.25 --brake-slip-hold 0.85 --pedal-technique --brake-profile --brake-circle 10 --exit-circle 18 --profile-peak-min-m 60 --profile-peak-min-kmh 8 --curve-adapt --curve-adapt-fixed --curve-adapt-load C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\mapas_curva\seco_b155_pv05_t18_medir4.json --curve-adapt-max lat=16.5 --reference C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\sugo_optima_a1mu9c12d11.json --experiment a2_optA1mu9c12_155_g4_up7400_lat95_slip8_v70_ff0_cap100_pv05_kh10_gas1_fr11_perfil_c10_slip_exit18_curva_mide4_cota165_dif60_frenos55_comb12_refd11_l8 --laps 8
```

**Nieve o lluvia, banda 110:**

```text
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\experimental\common\aislado.py --teacher-only --speed-band 110 --max-gear 4 --upshift-rpm 7400 --lat-accel-limit 5 --steer-ff-gain 0.003 --steer-ff-v0-kmh 0 --steer-ff-cap-kmh 100 --steer-preview-s 0.5 --steer-slip-gain 8 --lat-gain-v0-kmh 70 --steer-heading-gain 1.0 --throttle-max 1.0 --brake-decel-straight 5 --brake-overspeed-straight-ms 2.5 --brake-slip-limit 0.25 --brake-slip-hold 0.85 --pedal-technique --brake-profile --brake-circle 6 --exit-circle 7 --profile-peak-min-m 60 --profile-peak-min-kmh 8 --curve-adapt --curve-adapt-load C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\mapas_curva\nieve_b110_t13.json --curve-adapt-save C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\mapas_curva\nieve_b110_t13_b.json --reference C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\sugo_optima_a1mu9c12d11.json --experiment a2_nieve_b110_g4_lat5_fr5_c6_exit7_curva_aprende4_t13_l12 --laps 12
```

**A1, aceleración hasta el techo** (por encima de 135 km/h hace falta `--lat-gain-v0-kmh 70`, V42):

```text
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\experimental\common\aislado.py --ident acel --speed-band 60 --ident-cap-kmh 140 --max-gear 3 --lat-gain-v0-kmh 70 --ident-straights 1 --reference C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\sugo_smooth.json --experiment a1_acel_g3_lg70_140_60 --laps 3
```

**A1, aceleración y rodar en 4.ª hasta 160 km/h** (V113; sin mapas por curva, que `--ident` no admite):

```text
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\experimental\common\aislado.py --teacher-only --speed-band 150 --max-gear 4 --ident acelrodar --ident-cap-kmh 160 --lat-accel-limit 9.5 --steer-ff-gain 0.003 --steer-ff-v0-kmh 0 --steer-ff-cap-kmh 100 --steer-preview-s 0.3 --steer-slip-gain 8 --lat-gain-v0-kmh 70 --steer-heading-gain 1.0 --throttle-max 1.0 --brake-decel-straight 11 --brake-overspeed-straight-ms 2.5 --brake-slip-limit 0.25 --brake-slip-hold 0.85 --pedal-technique --brake-profile --brake-circle 10 --exit-circle 18 --profile-peak-min-m 60 --profile-peak-min-kmh 8 --reference C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\sugo_optima_a1mu9c12d11.json --experiment a1_acelrodar_g4_160_receta_kh10_refd11_dif60_frenos55 --laps 4
```

**A1, frenada desde 150 km/h con el limitador** (serie cerrada, V43-V55; con 130 km/h la banda tiene que ser 60):

```text
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\experimental\common\aislado.py --ident frenar --ident-caps 150 --speed-band 100 --max-gear 3 --lat-accel-limit 9 --steer-ff-gain 0.003 --steer-ff-v0-kmh 0 --steer-preview-s 0.3 --steer-slip-gain 5 --lat-gain-v0-kmh 70 --throttle-max 1.0 --brake-decel-straight 8 --brake-overspeed-straight-ms 2.5 --brake-slip-limit 0.25 --brake-slip-hold 0.85 --ident-straights 1 --reference C:\Users\doski\projectIA\circuito_virtual\pistas\sugo_gp\sugo_smooth.json --experiment a1_frenar_g3_slip025_hold085_150_100_a2 --laps 3
```

**Vuelta manual para medir bordes** (D1b, en pausa; el programa lleva gas y freno y el usuario solo gira):

```text
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\circuito_virtual\src\sesion_manual.py --lado izq --laps 1 --velocidad-auto 30
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\circuito_virtual\src\sesion_manual.py --lado dcha --laps 1 --velocidad-auto 30
```

**Regenerar las líneas locales**, que no están en git (por orden; la segunda tarda ≈ 70 s y la tercera ≈ 50 s):

```text
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\circuito_virtual\src\linea_suave.py
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\circuito_virtual\src\linea_optima.py --coche-a1-mu 9 --max-barridos 80
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\circuito_virtual\src\linea_optima.py --coche-a1-mu 9 --max-barridos 80 --pasillo-estricto --salto-max-rel 1.0 --margen 0.6 --nombre sugo_optima_a1mu9b
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\circuito_virtual\src\linea_optima.py --coche-a1-mu 9 --tope-kmh 125 --max-barridos 80 --pasillo-estricto --salto-max-rel 1.0 --margen 0.6 --curvatura-local-rel 1.2 --nombre sugo_optima_a1mu9c12
C:\Users\doski\projectIA\.venv\Scripts\python.exe C:\Users\doski\projectIA\circuito_virtual\src\linea_optima.py --coche-a1-mu 9 --tope-kmh 125 --max-barridos 80 --pasillo-estricto --salto-max-rel 1.0 --margen 0.6 --curvatura-local-rel 1.2 --observaciones observaciones_pasillo_d11.json --nombre sugo_optima_a1mu9c12d11
```

`a1mu9` y `a1mu9b` se hicieron con la tabla de aceleración anterior a V56: regenerarlas hoy da líneas algo distintas.

### Opciones del teacher en la receta de seco

| Opción | Valor | Qué hace | Decisión |
| --- | --- | --- | --- |
| `--speed-band` | 175 | Velocidad máxima que pide el teacher; es también el máximo que admite el programa con la 4.ª | V114, V140, V141 |
| `--max-gear` | 4 | Marcha más alta a la que sube el cambio. El juego baja de 4.ª a 3.ª a ≈ 140 km/h | V113, V114 |
| `--upshift-rpm` | 7400 | Rpm a las que sube de marcha (0 = producción, ≈ 6600) | V115, V116 |
| `--lat-accel-limit` | 9,5 | Límite lateral base; el canal `lat` lo sube por curva | V76, V124 |
| `--steer-ff-gain`, `--steer-ff-v0-kmh`, `--steer-ff-cap-kmh` | 0.003, 0 y 100 | Anticipación de volante 1 + 0,003 · v², que deja de crecer a 100 km/h | V21, V41, V72 |
| `--steer-preview-s` | 0.5 | La curvatura se lee a v · 0,5 s. No subir más: recorta el vértice | V120, V121 |
| `--steer-slip-gain` | 8 | Contravolante por deriva (zona muerta 3°) | V92 |
| `--steer-heading-gain` | 1.0 | `k_heading`, corrección por rumbo. Cerrado, no subir más | V109-V111 |
| `--lat-gain-v0-kmh` | 70 | Ganancia de CTE × (v0/v)² por encima de v0. No subir a 80 | V42, V85 |
| `--throttle-max` | 1.0 | Gas a fondo (producción, 0,85) | V24, V25 |
| `--brake-decel-straight`, `--brake-overspeed-straight-ms` | 11 y 2.5 | Deceleración base de la frenada; el canal `brake` la ajusta por curva | V90, V124 |
| `--brake-slip-limit`, `--brake-slip-hold` | 0.25 y 0.85 | Limitador de frenada por deslizamiento | V44, V49-V50 |
| `--pedal-technique`, `--brake-profile` | activadas | Frenada con perfil continuo, freno que se suelta hasta el vértice y gas que solo sube desde él | V65, V68-V71 |
| `--brake-circle` | 10 | Círculo de adherencia al frenar: casi termina de frenar antes de girar | V69-V70 |
| `--exit-circle` | 18 | Tope del gas de salida según el lateral medido; el canal `exit` lo ajusta por curva | V89, V90 |
| `--profile-peak-min-m`, `--profile-peak-min-kmh` | 60 y 8 | Aplana los picos cortos de la consigna entre dos curvas (C5-C6, C9) | V79-V85 |
| `--curve-adapt` con `-load`, `-save`, `-fixed`, `-only` | mapa de partida y de guardado | Ajuste por curva; `-fixed` lo congela para medir y `-only` activa solo algunos canales | V124 |
| `--curve-adapt-linked` | activada al aprender | Los síntomas de una curva enlazada cuentan también para el lateral de la anterior | V130, V131 |
| `--curve-adapt-exit-to-lat` | activada al aprender | La salida mala que no arregla el gas la paga el lateral; la heredada de la curva anterior no cuenta, salvo si la curva acaba de subir su `lat` | V136, V137 |
| `--curve-adapt-max`, `--curve-adapt-lat-real-max` | solo en «cota» | Cota del perfil y freno por el lateral real p90 | V125 |

Reglas de `aislado.py`: sin `--ident`, estas opciones exigen `--teacher-only` y un `--experiment` con prefijo `a2_` (el nombre
por defecto borraría el buffer `teacher_<banda>`). `--profile-peak-min-m` exige `--brake-profile`. Con `--ident` no se
admiten mapas por curva.

## Cómo analizar una sesión

El usuario dice «analiza la última sesión»; no pasa nada más. Con `PYTHONIOENCODING=utf-8` y el Python del proyecto; el log más
reciente está en `PCARS2-AI\logs\learning\`. Las herramientas están en `experimental\common\`.

1. `estadisticas_vueltas.py <log>`: por vuelta, tiempo, ruedas fuera, velocidad, |CTE|, deriva, laterales, pedales,
   temperaturas de gomas y frenos, y la pista.
2. `resumen_sesion.py <log>`: tramos con |CTE| > 1,8 m o deriva > 4° (dato, no veredicto), frenos, cambios de marcha y ruedas
   fuera.
3. `metricas_volante.py <log> --vueltas 2-14 --por-vuelta`: volante y desvío por curva. Para comparar, `--contra` con
   `pistas\sugo_gp\metricas_volante_b155_up7400_pv05_comb12.json` (base de V121, vueltas 4-6, 1:46.992).
4. Eventos `curve_adapt` del log: qué subió, bajó o quedó en «limite» o «tope» en cada curva, y por qué (con
   `lat_real_p90`). `curve_adapt_start` dice qué mapa se cargó y el desajuste de condiciones.
5. `second_monitor.py --log <log> [--desde m --hasta m]`: temperaturas izquierda / centro / derecha de cada goma y frenos por
   rueda.
6. `pedales_sesion.py <log> --vueltas 3,5,7`: frenadas, deceleración, inversiones del gas y rebotes.
7. `informe_c0.py <log>` si el usuario cerró antes de que se generara el informe HTML.

Otras: `repetir_ajuste.py` (repite el ajuste sobre un log, admite `--max`, `--lat-real-max` y `--enlazadas`), `analisis_a1.py` (sesiones
A1), `modelo_volante.py --ajuste "LOG|REF" --prueba "LOG|REF"`, y en `experimental\identificacion\`, `patinazo_traccion.py` y
`amortiguadores.py`.

**Criterio (V89):** se juzga por el **tiempo de vuelta** y las **temperaturas de la pista y de las gomas**. Deriva, |CTE| y
ruedas fuera son dato y seguridad; V19 ya no es el veredicto con el ajuste por curva. Tiempos en minutos y segundos (1:44.831).

## Reglas de la sesión (no olvidar)

- **El usuario lanza el juego, yo nunca.** No ejecutar `aislado.py`, `learn_driver.py` ni `sesion_manual.py` con argumentos
  válidos, ni para «probar» la CLI: lanzan una sesión real y `aislado.py` borra el buffer del experimento. Para comprobar un
  comando, `validar_comando.py`.
- **Una sola variable por sesión.** Cada sesión se juzga contra el criterio y su propio log; las anteriores son referencia, no
  vara de medir.
- **Seco y mojado no se mezclan** (sección siguiente).
- **Sesión arriesgada** (techo alto, frenadas desde más de 115 km/h, arcos, bordes, primera sesión tras un cambio de pedales):
  confirmar que el usuario está delante y que corta con Ctrl+C. La primera vuelta es la que revela si el coche llega a una
  curva sin levantar.
- **Bloqueo de ruedas:** medirlo en las delanteras y en las traseras (rps de cada eje frente al otro). Las frenadas a fondo de
  A1 sin limitador bloquean las delanteras a los ≈ 0,3 s (V42-V43).
- **Ruedas fuera:** separar el terreno 48 (piano pintado de C4, legal) y el 10 (franjas) de la hierba (7) antes de dar una
  cifra. Subir a pianos es normal mientras no desequilibre el coche.
- **Ejes del log (V67):** `lat_accel` es la lateral solo desde `log_schema` 3. Usar `session_log.tick_accels(tick["vehicle"])`.
- **Cambios del teacher que tocan los pedales:** los tests miden también la velocidad con la que se llega a cada curva (V65), y
  el coche de juguete acelera tanto o más que el real (probar ×1,0, ×1,3 y ×1,6).
- **Mapas:** un archivo por condiciones, con las condiciones en el nombre. El limpio se guarda solo si las dos últimas vueltas
  no tuvieron bajadas; si no, usar el `_ultimo.json` y etiquetarlo.
- **«La curva N»** es el catálogo C1-C14 de `pistas/sugo_gp/curvas.json` (tabla en `TECNICA_CONDUCCION.md` §9). C12-C14 son un
  solo viraje largo.
- **Dependencias** en un solo sentido: `PCARS2-AI` ← `circuito_virtual` ← `experimental`.
- **Fin de línea:** los documentos de `circuito_virtual/` y `experimental/` van en LF; los `.py` de `PCARS2-AI/`, en CRLF salvo
  los tests nuevos.
- **Datos de fuera del proyecto** (ancho de pista, mapas de la web): comprobación de cordura, no entrada.
- **Documentar solo cuando el usuario lo diga** («apunta»): V nueva en `DECISIONES.md`, entrada en `DIARIO.md`, este archivo al
  día (lo terminado sale) y commit.
- Camino sólido a largo plazo, sin prisa. Si hay que elegir, recomendar y no listar todo.

## Seco y mojado: no se mezclan

- **Cómo se distinguen:** por `rain` en el registro `conditions` del log (0 en seco), no por el nombre. Aun así, el experimento
  lleva `a2_nieve_` o `a2_mojado_`.
- Un mapa de seco **no se aplica en mojado**: el programa lo descarta. Con otra temperatura de pista, recorta el margen y nunca
  acelera más que el ajuste normal (V88).
- Las sesiones en mojado no se comparan con las de seco.
- **Orden de magnitud** (`tabla_gomas.py`): el lateral limpio p95 es de 11,0-11,2 m/s² en seco y de 7,7-8,7 en mojado (≈ 70 %).
- **El primer límite, en seco y en mojado, es la tracción en la salida** (V127), con un círculo de gas de ≈ 7-8 en nieve frente a
  14-23 en seco.

## Bloque de reglaje (después de «cota»)

Una variable por sesión, reaprendiendo los mapas antes de juzgar. Valores actuales en
`PCARS2-AI/docs/CONFIGURACION_JUEGO.md`. Traseras 12-15 °C más frías que las delanteras; el lado interior de las delanteras, 2-4 °C
más caliente.

1. **Barra trasera** más dura (2 → 6 N/mm): en prueba, falta «medir» (V138). No calienta más las traseras, que era el argumento.
2. **Amortiguadores:** transición de compresión trasera 100 → ≈ 200 N, solo después de la barra y de repetir `amortiguadores.py
   <log> --vueltas 4-6` (V119).
3. **Presiones** (0,2-0,3 bar por clic). Hoy no hay señal de desajuste: el centro va en la media de los bordes.
4. **Caída.** Hoy −1,5° delante no sobra.

Cerrado: la caja del garaje se queda (V117), el control de tracción al 20 % no cambia nada (V122) y el diferencial está a 60° (V98).

## Siguiente sin juego

- **Gas parcial en el vértice** (≈ 0,4 s, cota superior): técnica de pedales del teacher, candidata a una A/B propia después de
  «cota» (V125).
- **Tabla de frenada del solver** (V55, V86): la de `parametros_a1.json` (11,87-13,05 m/s²) y las medias de V55 (10,3-12,0) no
  coinciden. Vale +0,2 a +0,3 s en la previsión. No urge; al cambiarla hay que regenerar la línea y probarla en su sesión.
- **Pequeños:** por qué el interior de las delanteras va más caliente; zona muerta del contravolante a 2°; pico de deriva de C3
  (razón RL/RR); añadir la línea óptima a `informe_mapa.py`; regenerar `informe_lineas_teacher.py` tras cada sesión.
- **Más técnica** (`TECNICA_CONDUCCION.md` §5): F10 gas con espera en curvas cerradas, F11 clasificar curvas, F12 eses, F13
  horizonte de mirada, F5 puntos de frenada adaptativos, F6 cambios respecto a la frenada, F7 neumáticos.
- **Búsqueda automática de las ganancias del volante** en el juego (bayesiana, 20-30 pruebas de 4-6 vueltas): más barata que el
  PPO.

## Después (en este orden)

**BC v2 y PPO:** orden acordado, reglaje cerrado → trazada → datos «oro» (≥ 30 vueltas limpias, con reglaje y mapas fijos) → BC v2
sin juego → prueba con el usuario delante → PPO. El BC copia la política ya convergida, no el aprendizaje vuelta a vuelta; su
valor es **generalizar** a otras pistas y coches, no batir al teacher en Sugo. El PPO va como corrección acotada sobre el
teacher. El razonamiento completo está en el archivo, «Después».

1. **Límite lateral del coche (A1.3b):** subir de 14,6 con seguridad exige arcos en 3.ª y 4.ª (D23). Riesgo de daño de motor (P26):
   las tres sesiones de arcos lo dieron hacia los 607 s. Sesiones cortas.
2. **A/B de la ayuda de bloqueo opuesto** (D12, P20): el log no muestra intervención, pero no se sabe si actúa sin reflejarse.
3. **Completar el reglaje del diferencial:** faltan precarga, embragues, potencia de rampa y todo el delantero (pedir captura).
4. **Temperaturas izquierda / centro / derecha en nuestro log:** `sTyreTempLeft` 256, `Center` 264 y `Right` 272 salen siempre a 0.
   Second Monitor las lee bien: comparar los paquetes o leerlas de la memoria compartida `$pcars2$`.
5. **Peralte de la pista:** se puede sacar de los logs (alabeo menos la parte de la aceleración lateral).
6. **Bordes por vídeo:** hecho para Sugo (`video_vuelta/`, D12). Queda, si algo no cuadra, una vuelta de zigzag por lado, y
   probar la red en otro circuito. El ancho de pista no viene ni en el UDP ni en la memoria compartida.
7. **A3, segunda pista:** repetir A2 con otra pista para saber si el factor de ritmo y las envolventes se generalizan.
8. **Rivales:** ver si el paquete de tiempos trae su posición, antes de D5.
9. **PPO residual sobre el teacher:** antes, revisar `ppo_guard`, `ppo_anchor` y `ppo_bootstrap`.
10. **Cómo afecta el clima al coche y a sus componentes** (pedido por el usuario el 2026-11-20). Objetivo: que un tiempo nuevo dé
    **valores de partida medidos** (lateral, frenada, gas de salida, banda) y no pida semanas de sesiones.
    - **Gomas:** agarre frente a temperatura y compuesto, cuánto tardan en calentar y dónde se quedan (ampliar `tabla_gomas.py`).
    - **Frenos:** temperatura de los discos frente al ambiente y eficacia en frío.
    - **Motor y gasolina:** temperatura de agua o aceite, si el juego la da, radiador (75 %) y consumo por vuelta.
    - **Viento:** efecto en la velocidad punta de cada recta según la dirección.
    - **Pista:** agarre por temperatura y por lluvia o nieve; hoy el ajuste solo compara lluvia sí / no, y `rain` varía (91-153).
    - **Resultado:** una tabla «condiciones → valores de partida» que use el ajuste al cargar un mapa de otras condiciones.

**Más adelante:** D3-D5 de `PLAN.md` (planificador, política por selección, adelantar y defender).

## Sustituido, no hacer

Estaban apuntadas como pendientes y el ajuste unificado las ha dejado sin sentido (V124-V125): las sesiones A, B y C de frenada
(mapa ×1,15), el mapa a mano de C10 y C11, y reaprender por separado el gas y la frenada. El ensanchado progresivo con el
teacher (V100) lo sustituye el pasillo medido por vídeo (V105).
