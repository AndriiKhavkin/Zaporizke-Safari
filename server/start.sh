#!/usr/bin/env bash
# Запорізьке сафарі — сервер. Оновлює збірку з GitHub і запускає NeoForge; при падінні перезапускає.
cd "$(dirname "$0")"
while true; do
  echo "[Сафарі] Оновлюю збірку з GitHub..."
  java -jar packwiz-installer-bootstrap.jar -g -s server https://raw.githubusercontent.com/AndriiKhavkin/Zaporizke-Safari/main/pack.toml
  echo "[Сафарі] Запускаю сервер..."
  ./run.sh nogui
  echo "[Сафарі] Сервер зупинився. Перезапуск через 10 с (Ctrl+C — вийти)."
  sleep 10
done
