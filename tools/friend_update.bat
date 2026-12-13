@echo off
chcp 65001 >nul
title Aironaftik 3218 - автообновление адреса
cd /d "%~dp0"

where py >nul 2>&1
if %errorlevel%==0 (
    py -3 friend_update.py %*
    goto :end
)
where python >nul 2>&1
if %errorlevel%==0 (
    python friend_update.py %*
    goto :end
)

echo.
echo Python не найден.
echo Скачай Python 3 с https://www.python.org/downloads/windows/
echo При установке ОБЯЗАТЕЛЬНО поставь галочку "Add python.exe to PATH".
echo Потом запусти этот файл снова.
echo.
pause

:end
if errorlevel 1 pause
