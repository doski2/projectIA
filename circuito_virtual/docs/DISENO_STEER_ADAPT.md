# Canal `steer` del ajuste por curva (diseño para revisar, 2026-11-20)

Estado: **propuesta, sin código**. Es el punto 6 de la hoja de ruta tras V124 (PENDIENTE, «AL RETOMAR») y el § 3 de `DISENO_AJUSTE_UNIFICADO.md`: un cuarto canal de `curve_adapt.py` que ajusta el volante por curva. Va **después** de «aprender 2», «medir» y la subida de la cota lateral, porque cambia la trazada y con ella lo que miden los otros tres canales.

## 1. Por qué por curva

V120-V121: subir `--steer-preview-s` de 0,3 a 0,5 baja el \|desvío\| en curvas de 0,455 a 0,405 m sin perder tiempo, pero **el vértice se recorta cada vez más** (+0,3 a +0,45 m por dentro acumulados en C3, C4, C7 y C9-C12) y **C2 empeora** (pico hacia dentro +0,19 m, entrada 1,09 m por dentro). Una sola anticipación para toda la vuelta ya no mejora: unas curvas quieren más y otras menos. Es el mismo caso que el límite lateral antes de `--lat-adapt`.

## 2. Diferencia con los otros tres canales

`lat`, `exit` y `brake` **suben hasta el límite** (más es más rápido mientras la curva salga limpia). El volante no: **lo que se busca es un equilibrio**. Con demasiada anticipación el coche recorta el vértice (error hacia dentro antes del vértice); con poca, llega tarde y se abre (error hacia fuera después del vértice). Por eso este canal **no** usa «sube si limpia, baja si mala», sino una regla de dos lados con banda muerta.

## 3. Propuesta

### 3.1 Magnitud

`steer` = **tiempo de anticipación por curva** (s), el mismo `steer_preview_s` del teacher. Base 0,5 (receta vigente), rango 0,3-0,7, paso 0,05 s.

- El teacher recibiría un multiplicador por metro (`set_steer_preview_scales`, valor / base) como en los otros canales: la distancia de anticipación pasa de `v · 0,5` a `v · 0,5 · escala(s)`. Fuera de las zonas de curva, 1,0.
- Alternativa: ajustar `k_heading` por curva. **No la recomiendo** para empezar: V120-V121 mostraron que la anticipación es la que mueve el vértice, y `k_heading` ya se cerró en 1,0 con su A/B.

### 3.2 Qué ticks le tocan y qué mide

Toda la zona de la curva (inicio → salida + 15 m), sin mirar la fase del teacher. El desvío con signo se lee **respecto al sentido de la curva** (`sentido` en `curvas.json`): positivo = hacia dentro.

| Métrica | Dónde | Lo que dice |
|---|---|---|
| `dentro_max` | del inicio al vértice | pico del desvío hacia dentro: ¿recorta el vértice? |
| `fuera_max` | del vértice a la salida + 15 m | pico del desvío hacia fuera: ¿llega tarde y se abre? |
| `desvio_medio` | toda la zona | \|desvío\| medio (el criterio de `metricas_volante.py`) |

### 3.3 Regla (por curva, al cerrar cada vuelta)

- **Recorta** si `dentro_max` > 0,8 m y `fuera_max` < 0,5 m → baja la anticipación (−0,05 s).
- **Llega tarde** si `fuera_max` > 0,8 m y `dentro_max` < 0,5 m → sube la anticipación (+0,05 s).
- Si las dos pasan de 0,8 m, el problema no es la anticipación (velocidad o agarre): **no toca** y lo registra como «otro».
- Si las dos están por debajo, «bien»: no toca.
- **Persistencia:** 2 de las 3 últimas vueltas con el mismo síntoma, como en los otros canales.
- **Oscilación:** si una curva cambia de sentido (bajó y luego pide subir), el paso se parte por la mitad; con un paso < 0,02 s, la decisión es «límite» (ahí está su equilibrio).
- Los umbrales (0,8 / 0,5 m) son provisionales y se fijan repitiendo los logs de V120-V122 y V124 con `repetir_ajuste.py`. C2 tiene que salir «recorta» (V121). Las demás curvas, a mirar en la repetición: V121 bajó el pico hacia fuera de C4 en 0,45 m, señal de que ahí la anticipación todavía ayudaba.

### 3.4 Acoplamiento con los otros canales

Cambiar el volante cambia la trazada, y con ella el \|CTE\| y la deriva que juzgan `lat`, `exit` y `brake`. Dos opciones:

1. **Sesión propia (recomendada):** `--curve-adapt-only steer` con los otros tres canales cargados y **fijos**. Una variable por sesión (memoria «Teacher A2.0: una variable por sesión»).
2. Los cuatro a la vez, con `steer` dentro del turno de subidas de la curva (una magnitud por vuelta). Más rápido, pero un cambio de tiempo no se puede atribuir.

### 3.5 Registro y validación

- Evento `curve_adapt` como hoy, con `steer` y sus métricas (`dentro_max`, `fuera_max`, `desvio_medio`) y el porqué.
- Tests: los dos lados de la regla, la banda muerta, «otro», la persistencia, el paso que se parte en la oscilación y el multiplicador por metro.
- Repetición de logs (§ 3.3) y comando validado sin ejecutar `aislado.py`.
- Sesión: 10 vueltas «aprender» con `-only steer` y los demás fijos, y después 8 de «medir» con `metricas_volante.py --contra` la base que haya entonces.

## 4. Preguntas para el usuario

1. ¿Magnitud = tiempo de anticipación por curva (recomendado) o `k_heading`?
2. ¿Objetivo = equilibrio dentro/fuera con banda muerta (recomendado), o directamente el \|desvío\| medio más bajo (necesitaría probar en los dos sentidos, más vueltas)?
3. ¿Sesión propia con los demás canales fijos (recomendado) o los cuatro juntos?

## 5. Orden de trabajo (sin juego salvo el último paso)

1. Teacher: `set_steer_preview_scales` (con escala 1,0 conduce igual) y test.
2. `curve_adapt.py`: canal `steer` con la regla de dos lados; tests.
3. `log_schema`: nada nuevo (el desvío con signo y el sentido de la curva ya están).
4. `repetir_ajuste.py` con el canal `steer`; casos de § 3.3.
5. CLI (`--curve-adapt-only steer`, base desde `--steer-preview-s`), `aislado.py` y comando validado.
6. Con juego: «aprender» y «medir».
