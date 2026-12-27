@echo off
rem Bam dup: mo ban do 3D he nghien cuu. Tu do lai, giao viec duoc; khong ky cong. Dong cua so nay la tat.
chcp 65001 >nul
cd /d "%~dp0"
set "PY=%USERPROFILE%\.ebm-venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" -B tools\ban_do_3d_nghien_cuu.py --mo
if errorlevel 1 pause
