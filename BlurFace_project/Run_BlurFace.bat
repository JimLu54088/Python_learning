@echo off

cd /d "%~dp0"

.venv\Scripts\python.exe mosaic_faces.py >> mosaic.log 2>&1

pause