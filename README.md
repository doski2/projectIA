# projectIA

IA que conduce en Project CARS 2: lee la telemetría UDP del juego y maneja un mando virtual. Hoy conduce un programa con
reglas (el «teacher») que ajusta cada curva vuelta a vuelta; con sus vueltas se entrenan después las redes (BC y PPO).
Pista y coche actuales: Sugo GP con el Formula Rookie.

**Objetivo:** competir en el modo carrera y hacer la pole, con cualquier pista y coche, sin meses de trabajo por cada
pista nueva.

## Por dónde empezar

| Quiero… | Documento |
| --- | --- |
| Saber qué toca ahora y los comandos vigentes | [circuito_virtual/docs/PENDIENTE.md](circuito_virtual/docs/PENDIENTE.md) |
| Saber qué queda del BC, del PPO y del resto | [experimental/docs/PENDIENTE.md](experimental/docs/PENDIENTE.md) |
| Revisar que todo está sano | [MANTENIMIENTO.md](MANTENIMIENTO.md) |
| Entrenar con la GUI o los `.bat` | [PCARS2-AI/ENTRENAMIENTO.md](PCARS2-AI/ENTRENAMIENTO.md) |
| Preparar el juego y el mando | [PCARS2-AI/docs/CONFIGURACION_JUEGO.md](PCARS2-AI/docs/CONFIGURACION_JUEGO.md) |
| Medir los bordes de una pista nueva con vídeo | [video_vuelta/docs/PROCEDIMIENTO.md](video_vuelta/docs/PROCEDIMIENTO.md) |

## Carpetas

| Carpeta | Qué contiene |
| --- | --- |
| `PCARS2-AI/` | El programa que conduce: telemetría, mando, teacher, entrenamiento, GUI y logs |
| [circuito_virtual/](circuito_virtual/README.md) | Mapa de cada pista, línea óptima, mapas por curva y parámetros del coche |
| [experimental/](experimental/README.md) | Lanzador aislado de sesiones, análisis de logs e ideas en prueba |
| [video_vuelta/](video_vuelta/README.md) | Bordes reales de la pista a partir del vídeo de una vuelta |
| `docs/` | Referencia común: [protocolo UDP de PCARS2](docs/pcars2_udp_data_reference.md) |
| `herramientas/` | Lo que se lanza a mano: `revision.py` (informe de mantenimiento) y `resumen_tensorboard.py` |
| `.cursor/`, `.codex/` | Reglas y agentes de los asistentes de código |

Las dependencias van en un solo sentido: `PCARS2-AI` ← `circuito_virtual` ← `experimental` y `video_vuelta`.

## Instalación y pruebas

Windows, Python 3.10 o posterior (probado con 3.13) y el controlador ViGEmBus para el mando virtual. Desde la raíz:

```powershell
python -m venv .venv
.venv\Scripts\pip install -r PCARS2-AI\requirements.txt
.\pruebas.bat
```

`pruebas.bat` pasa las cuatro suites a la vez y no necesita el juego.
