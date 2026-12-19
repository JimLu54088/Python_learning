@echo off

cd /d "%~dp0"

del /s /q "%~dp0input\*.*"
del /s /q "%~dp0output\*.*"
del /q "%~dp0mosaic.log"

pause