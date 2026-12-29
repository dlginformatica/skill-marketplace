@echo off
rem Doppio clic per avviare. Si puo trascinare qui sopra la cartella su cui lavorare.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0avvia.ps1" %*
if errorlevel 1 pause
