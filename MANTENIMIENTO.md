# Mantenimiento de projectIA: revisión general

**Norma:** el mantenimiento se hace de una vez, en una **revisión general** que repasa todos los temas de la lista. No
hay días fijos. El proyecto depende de piezas que cambian sin avisar (el juego, el reglaje, el clima, las librerías) y
muchas cosas solo se comprueban conduciendo.

- **Cuándo:** cuando haga falta; por ejemplo, después de varias sesiones o al volver tras unas semanas. No hay plazo ni
  se acumulan revisiones atrasadas.
- **Un tema sin nada nuevo** desde la última revisión (sin sesiones, sin cambios) se da por visto y se pasa al
  siguiente.
- **Lo que va por eventos**, como una pista nueva, se mira cuando aparece, sin esperar a la revisión general.
- **Los fallos se apuntan cuando aparecen:** se arreglan sin sesión en marcha y van al registro.

Se empieza siempre por el informe automático, que solo lee y tarda menos de un minuto:

```powershell
.venv\Scripts\python.exe herramientas\revision.py
```

## La revisión general

| Tema | Qué se mira |
| --- | --- |
| **Fallos y salud** | Fallos vistos conduciendo desde la última revisión; `pruebas.bat` en verde; ruff y basedpyright limpios. |
| **Sesiones sin hacer** | «AL RETOMAR» de [PENDIENTE](circuito_virtual/docs/PENDIENTE.md): lo hecho se marca. El comando preparado se valida otra vez si el código ha cambiado, **sin ejecutar `aislado.py`**. |
| **Telemetría y log** | En el último log: campos siempre vacíos o a 0, pausas del juego, temperaturas. Si cambió `LOG_SCHEMA` (`session_log.py`), que los análisis sigan leyendo los logs antiguos. |
| **Ajuste por curva** | Eventos `curve_adapt` del último log: curvas que suben y bajan sin parar o que están en su tope propio sin llegar al límite físico. Cada mapa, con sus condiciones en el nombre; seco y mojado no se mezclan. |
| **Lo aprendido** | Previsto frente a real: tiempo de vuelta, frenada, límite lateral y `parametros_a1.json`. Solo se ajustan números con datos suficientes. |
| **Datos** | Tamaño de `PCARS2-AI/logs/`, `PCARS2-AI/data/` y `experimental/data/`, y copia de seguridad (ver abajo). |
| **Orden** | Código de más de 600 líneas y documentos de más de 100 kB (los lista el informe); enlaces rotos; README, `PENDIENTE.md` y este registro al día; git subido. |

## Lo que va por eventos (se mira cuando aparece)

- **Cambio de reglaje o de opciones del juego:** actualizar `pistas/sugo_gp/reglaje_vigente.json` y
  [CONFIGURACION_JUEGO.md](PCARS2-AI/docs/CONFIGURACION_JUEGO.md). Los mapas por curva se reaprenden antes de juzgar el
  cambio. Una sola variable por sesión.
- **Otro clima** (lluvia, nieve, pista más fría): mapa propio, con las condiciones en el nombre. Nunca se aplica un mapa
  de seco en mojado.
- **Pista nueva:** mapa y línea según el [README de circuito_virtual](circuito_virtual/README.md), bordes según el
  [procedimiento de vídeo](video_vuelta/docs/PROCEDIMIENTO.md) y plan general en
  [PLAN_NUEVAS_PISTAS_Y_COCHES.md](PCARS2-AI/docs/PLAN_NUEVAS_PISTAS_Y_COCHES.md).
- **Coche nuevo:** sesiones de identificación A1 y carpeta propia en `circuito_virtual/coches/`.
- **Librería actualizada** (torch, stable-baselines3, numpy): `pruebas.bat` y comprobar que los modelos guardados
  cargan. Versiones en [DEPENDENCIAS.md](PCARS2-AI/DEPENDENCIAS.md).
- **PC nuevo o entorno roto:** crear `.venv` como dice el [README](README.md), instalar ViGEmBus, recuperar la copia de
  seguridad y regenerar las líneas (`sugo_smooth.json`, `sugo_optima_*.json`), que no están en git.

## Copia de seguridad

No están en git y solo se recuperan conduciendo o entrenando otra vez. Se copian a otro disco en cada revisión, por este
orden de importancia:

1. `PCARS2-AI/logs/learning/` y `PCARS2-AI/logs/teaching/`: las sesiones. De ellas salen mapas, parámetros y BC.
2. `PCARS2-AI/models/` y `PCARS2-AI/data/`: modelos y datos de entrenamiento.
3. Los vídeos de `video_vuelta/capturas/`.

**Dónde:** `Z:\projectIA_copia` (disco de red), con las mismas carpetas. Con `robocopy` hacen falta `/COPY:DT /DCOPY:D`, porque el
disco no deja cambiar atributos. Si una copia se corta, el último archivo puede quedar con su tamaño completo y el final a ceros:
se compara su contenido antes de seguir.

`experimental/data/` guarda los buffers de cada experimento: **`aislado.py` borra el del experimento al lanzarlo de
nuevo** con el mismo nombre. No se borra ningún log sin mirar antes si lo cita algún `DECISIONES.md`.

## Norma para cada fallo

1. Arreglarlo sin sesión en marcha. El juego y las sesiones los lanza siempre el usuario: no se ejecutan `aislado.py`,
   `learn_driver.py` ni `sesion_manual.py` para probar.
2. Si se puede reproducir, primero una prueba que falle, con el log de la sesión si lo hay. Después `pruebas.bat` tiene
   que seguir en verde. Ninguna prueba se borra ni se relaja para que pase.
3. Lo que solo se puede comprobar conduciendo se apunta en
   [PENDIENTE.md](circuito_virtual/docs/PENDIENTE.md).
4. Apuntarlo en el registro de abajo, y un commit por arreglo. Siempre hay que hacer commit **antes** de lanzar una
   sesión: cada log guarda el hash de `HEAD`.

## Dónde va cada cosa

| Qué | Dónde |
| --- | --- |
| Código que conduce | `PCARS2-AI/src/`; toda opción nueva, desactivada por defecto |
| Código de pistas, líneas y mapas | `circuito_virtual/src/`; resultados en `pistas/<pista>/` y `coches/<coche>/` |
| Análisis de logs e ideas en prueba | `experimental/`; al terminar se promueve, se archiva o se descarta |
| Pruebas | `tests/` de cada carpeta, un `test_<módulo>.py` por módulo |
| Lo que se lanza a mano para todo el repositorio | `herramientas/` |
| Referencia común a todas las carpetas | `docs/` |
| Decisiones, diario y pendientes | `docs/DECISIONES.md`, `DIARIO.md` y `PENDIENTE.md` de cada carpeta |
| Fallos y revisiones | El registro de este archivo |

En la raíz no se dejan scripts ni archivos sueltos.

## Por hacer

- Partir `learn_driver.py` y `environment.py`, los dos archivos de código más largos (más de 1000 líneas).
- Que las pruebas se pasen solas en GitHub con cada subida (hay que separar las que necesitan Windows).
- Que `revision.py` señale los campos vacíos y los eventos `curve_adapt` del último log.

## Registro de revisiones y fallos

| Fecha | Tema / qué | Arreglo |
| --- | --- | --- |
| 19/12/2026 | **Orden.** `circuito_virtual/docs/PENDIENTE.md` (139 kB) mezclaba lo vigente con recetas superadas | Reescrito solo con lo vigente; el texto completo, en `PENDIENTE_ARCHIVO.md` |
| 19/12/2026 | **Orden.** Sin README en la raíz y con scripts sueltos | README, este archivo, `pruebas.bat` y `herramientas/revision.py`; `__summarize_tb.py` pasa a `herramientas/resumen_tensorboard.py` (sin ruta fija) y la referencia UDP a `docs/`. El usuario retira `fix_markdownlint.py` |
| 19/12/2026 | **Salud.** 929 pruebas en verde (615 + 86 + 152 + 76) y ruff limpio; basedpyright daba 21 errores de tipos en 8 archivos, ninguno un fallo real | Corregidos con anotaciones y comprobaciones, sin `ignore`; basedpyright a 0 |
| 19/12/2026 | **Sesiones.** La última es del 21/11 (V128, nieve). «Aprender 2» en seco, hecha el mismo día (V129). Sin hacer: banda 110 en nieve | Conducir antes de añadir más |
| 19/12/2026 | **Datos.** Unos 25 GB fuera de git, 15,5 de ellos en `logs/learning/` | Copia de seguridad sin comprobar |
| 19/12/2026 (noche) | **Salud.** 954 pruebas en verde (640 + 86 + 152 + 76) y ruff limpio; basedpyright daba 1 aviso en `test_curve_adapt.py` (variable quizá sin asignar) | Corregido sin cambiar lo que comprueba; basedpyright a 0 |
| 19/12/2026 (noche) | **Sesiones.** Quince en seco el mismo día (V129-V145, sin contar dos anuladas), de 1:43.591 a 1:40.447. Sin hacer: banda 110 en nieve | «Aprender 6» preparada y validada en `PENDIENTE.md` |
| 19/12/2026 (noche) | **Telemetría.** Último log sin pausas; siempre a 0, las temperaturas izquierda / centro / derecha de las gomas (ya conocido). El resumen marca «revisar» vueltas buenas con la banda en 185 | Apuntado en `PENDIENTE.md`; no afecta a la conducción |
| 19/12/2026 (noche) | **Orden.** `PENDIENTE.md` con cinco comandos de seco, tres de ellos viejos (banda 155-175); README y PLAN de `circuito_virtual` con el estado del 1/11 | Quedan un comando de aprender y uno de medir; estados al día. Sigue pendiente partir `learn_driver.py` y `environment.py` |
| 19/12/2026 (noche) | **Datos.** Unos 28 GB fuera de git, 17,6 de ellos en `logs/learning/`; quedan 501 GB libres | Copia de seguridad, sin comprobar |
