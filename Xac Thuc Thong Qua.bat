@echo off
rem Bam dup khi he bao da lam xong: xem tron goi, go DONG-Y mot lan de thong qua. Khong go thi khong ghi gi.
chcp 65001 >nul
cd /d "%~dp0"
set "PY=%USERPROFILE%\.ebm-venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" -B tools\ky_mot_lan.py --ky %*
pause
