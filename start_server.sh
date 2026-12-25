#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVER_DIR="${ROOT_DIR}/server"
WORLD_NAME="HardcoreWorld"
SCREEN_NAME="hardcore_bedrock"

if [[ ! -x "${SERVER_DIR}/bedrock_server" ]]; then
    echo "[ERROR] No se encontró ${SERVER_DIR}/bedrock_server. Ejecuta primero: ./setup_ubuntu.sh"
    exit 1
fi

USE_SCREEN=0
WATCHDOG_ARGS=(
    "--server-dir" "${SERVER_DIR}"
    "--world-name" "${WORLD_NAME}"
    "--world-config-dir" "${ROOT_DIR}/world_config"
    "--backups-dir" "${ROOT_DIR}/backups/fallen_runs"
)

for arg in "$@"; do
    case "${arg}" in
        --screen)
            USE_SCREEN=1
            ;;
        --no-reset)
            WATCHDOG_ARGS+=("--no-reset")
            ;;
        *)
            echo "[ERROR] Argumento desconocido: ${arg}"
            echo "Uso: ./start_server.sh [--screen] [--no-reset]"
            exit 1
            ;;
    esac
done

if [[ ${USE_SCREEN} -eq 1 ]]; then
    if screen -list | grep -q "\.${SCREEN_NAME}"; then
        echo "[INFO] La sesión screen '${SCREEN_NAME}' ya está activa."
        echo "Conéctate con: screen -r ${SCREEN_NAME}"
        exit 0
    fi
    ARGS_STR="$(printf "%q " "${WATCHDOG_ARGS[@]}")"
    screen -dmS "${SCREEN_NAME}" bash -c "python3 '${ROOT_DIR}/scripts/hardcore_watchdog.py' ${ARGS_STR}"
    echo "[OK] Servidor Hardcore con watchdog iniciado en segundo plano (screen: ${SCREEN_NAME})."
    echo "Ver consola: screen -r ${SCREEN_NAME} (salir sin apagar: Ctrl+A, D)"
else
    exec python3 "${ROOT_DIR}/scripts/hardcore_watchdog.py" "${WATCHDOG_ARGS[@]}"
fi
