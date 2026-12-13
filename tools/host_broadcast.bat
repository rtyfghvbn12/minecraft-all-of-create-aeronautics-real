@echo off
chcp 65001 >nul
title Aironaftik 3218 - публикация адреса
cd /d "%~dp0"

rem Первый аргумент — адрес туннеля, например:  host_broadcast.bat 127.0.0.1:3218
set ADDR=%~1
if "%ADDR%"=="" set ADDR=127.0.0.1:3218

where py >nul 2>&1
if %errorlevel%==0 (
    py -3 host_broadcast.py --address %ADDR%
    goto :end
)
python host_broadcast.py --address %ADDR%

:end
pause
