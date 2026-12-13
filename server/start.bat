@echo off
chcp 65001 >nul
title Запорізьке сафарі — сервер
cd /d "%~dp0"
:loop
echo [Сафарі] Оновлюю збірку з GitHub...
java -jar packwiz-installer-bootstrap.jar -g -s server https://raw.githubusercontent.com/AndriiKhavkin/Zaporizke-Safari/main/pack.toml
echo [Сафарі] Запускаю сервер...
call run.bat nogui
echo [Сафарі] Сервер зупинився. Перезапуск через 10 с (Ctrl+C — вийти).
timeout /t 10
goto loop
