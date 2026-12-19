@echo off
rem Pasa las cuatro suites de pruebas a la vez (no necesitan el juego)
cd /d "%~dp0"
".venv\Scripts\python.exe" herramientas\revision.py --pruebas
pause
