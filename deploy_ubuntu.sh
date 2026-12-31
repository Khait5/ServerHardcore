#!/usr/bin/env bash
set -euo pipefail

# =============================================================================
# Despliegue / actualización todo-en-uno para Ubuntu (SIN borrar tu mundo):
#   1) Detiene limpiamente la sesión screen 'hardcore_bedrock' si está activa
#   2) Configura git core.fileMode false, limpia filemodes y hace git pull
#   3) Otorga permisos +x a los scripts
#   4) Ejecuta ./update_server.sh (o ./update_packs.sh con --packs-only)
#   5) Arranca el servidor con ./start_server.sh --screen
# =============================================================================

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${ROOT_DIR}"

SCREEN_NAME="hardcore_bedrock"
PACKS_ONLY=0
START_ARGS=("--screen")

for arg in "$@"; do
    case "${arg}" in
        --packs-only)
            PACKS_ONLY=1
            ;;
        --no-reset)
            START_ARGS+=("--no-reset")
            ;;
        *)
            echo "[ERROR] Argumento desconocido: ${arg}"
            echo "Uso: ./deploy_ubuntu.sh [--packs-only] [--no-reset]"
            exit 1
            ;;
    esac
done

echo "[1/5] Comprobando sesión screen '${SCREEN_NAME}'..."
if command -v screen >/dev/null 2>&1 && screen -list | grep -q "\.${SCREEN_NAME}"; then
    echo "Deteniendo servidor limpiamente antes de actualizar..."
    screen -S "${SCREEN_NAME}" -p 0 -X stuff "stop\n" || true
    WAIT=0
    while screen -list | grep -q "\.${SCREEN_NAME}" && [[ ${WAIT} -lt 25 ]]; do
        sleep 1
        WAIT=$((WAIT + 1))
    done
    if screen -list | grep -q "\.${SCREEN_NAME}"; then
        echo "[ADVERTENCIA] La sesión screen no cerró en 25s; revisa con 'screen -r ${SCREEN_NAME}'."
        exit 1
    fi
fi

echo "[2/5] Configurando Git y descargando últimos cambios..."
git config core.fileMode false
git checkout -- deploy_ubuntu.sh setup_ubuntu.sh update_packs.sh update_server.sh start_server.sh scripts/hardcore_watchdog.py scripts/enable_hardcore.py 2>/dev/null || true
git pull

echo "[3/5] Aplicando permisos de ejecución..."
chmod +x deploy_ubuntu.sh setup_ubuntu.sh update_packs.sh update_server.sh start_server.sh scripts/hardcore_watchdog.py scripts/enable_hardcore.py

if [[ ${PACKS_ONLY} -eq 1 ]]; then
    echo "[4/5] Actualizando SOLO packs y estadísticas (./update_packs.sh)..."
    ./update_packs.sh
else
    echo "[4/5] Actualizando servidor y packs sin borrar el mundo (./update_server.sh)..."
    ./update_server.sh
fi

echo "[5/5] Arrancando servidor en segundo plano..."
./start_server.sh "${START_ARGS[@]}"
echo "[OK] Despliegue completado. Ver consola: screen -r ${SCREEN_NAME}"
