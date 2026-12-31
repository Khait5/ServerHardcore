#!/usr/bin/env bash
set -euo pipefail

# =============================================================================
# Actualiza ÚNICAMENTE Behavior Pack, Resource Pack y estadísticas históricas
# SIN TOCAR NI BORRAR tu mundo actual (server/worlds/HardcoreWorld).
# =============================================================================

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVER_DIR="${ROOT_DIR}/server"
WORLD_NAME="HardcoreWorld"
WORLD_DIR="${SERVER_DIR}/worlds/${WORLD_NAME}"
BACKUPS_DIR="${ROOT_DIR}/backups/fallen_runs"

if [[ ! -d "${SERVER_DIR}" ]]; then
    echo "[ERROR] No existe ${SERVER_DIR}. Ejecuta primero: ./setup_ubuntu.sh"
    exit 1
fi

echo "[1/3] Actualizando Behavior Pack y Resource Pack (el mundo NO se toca)..."
mkdir -p "${SERVER_DIR}/behavior_packs" "${SERVER_DIR}/resource_packs" "${WORLD_DIR}"

rm -rf "${SERVER_DIR}/behavior_packs/hardcore_objectives_bp"
rm -rf "${SERVER_DIR}/resource_packs/hardcore_objectives_rp"
cp -r "${ROOT_DIR}/packs/hardcore_objectives_bp" "${SERVER_DIR}/behavior_packs/hardcore_objectives_bp"
cp -r "${ROOT_DIR}/packs/hardcore_objectives_rp" "${SERVER_DIR}/resource_packs/hardcore_objectives_rp"

cp -f "${ROOT_DIR}/world_config/world_behavior_packs.json" "${WORLD_DIR}/world_behavior_packs.json"
cp -f "${ROOT_DIR}/world_config/world_resource_packs.json" "${WORLD_DIR}/world_resource_packs.json"

echo "[2/3] Sincronizando contador histórico de muertes/reinicios..."
python3 "${ROOT_DIR}/scripts/hardcore_watchdog.py" \
    --sync-stats-only \
    --server-dir "${SERVER_DIR}" \
    --world-name "${WORLD_NAME}" \
    --backups-dir "${BACKUPS_DIR}"

echo "[3/3] Verificando integridad Hardcore y Logros del mundo actual (solo lectura)..."
if [[ -f "${WORLD_DIR}/level.dat" ]]; then
    python3 "${ROOT_DIR}/scripts/enable_hardcore.py" --verify "${WORLD_DIR}/level.dat"
else
    echo "[INFO] Aún no existe ${WORLD_DIR}/level.dat; se creará en el próximo arranque."
fi

echo "[OK] Packs actualizados sin borrar ni alterar tu mundo."
echo "Recuerda reiniciar el servidor para aplicar la nueva interfaz (ej. sudo systemctl restart bedrock-hardcore)."
