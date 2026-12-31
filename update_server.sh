#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVER_DIR="${ROOT_DIR}/server"
BACKUP_DIR="${ROOT_DIR}/backups/$(date +%Y%m%d_%H%M%S)"
WORLD_NAME="HardcoreWorld"
WORLD_DIR="${SERVER_DIR}/worlds/${WORLD_NAME}"
API_URL="https://net-secondary.web.minecraft-services.net/api/v1.0/download/links"
USER_AGENT="Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"

if [[ ! -d "${SERVER_DIR}" ]]; then
    echo "[ERROR] No existe ${SERVER_DIR}. Ejecuta primero: ./setup_ubuntu.sh"
    exit 1
fi

echo "[1/4] Creando respaldo de seguridad en ${BACKUP_DIR}..."
mkdir -p "${BACKUP_DIR}"
for item in worlds server.properties allowlist.json permissions.json; do
    if [[ -e "${SERVER_DIR}/${item}" ]]; then
        cp -a "${SERVER_DIR}/${item}" "${BACKUP_DIR}/"
    fi
done

echo "[2/4] Descargando última versión oficial de Bedrock Dedicated Server (Linux)..."
DOWNLOAD_URL="$(curl -fsSL -H "User-Agent: ${USER_AGENT}" "${API_URL}" \
    | jq -r '.result.links[] | select(.downloadType == "serverBedrockLinux") | .downloadUrl' \
    | head -n 1)"

if [[ -z "${DOWNLOAD_URL}" || "${DOWNLOAD_URL}" == "null" ]]; then
    echo "[ERROR] No se pudo obtener el enlace oficial de descarga."
    exit 1
fi

ZIP_FILE="${ROOT_DIR}/bedrock-server-update.zip"
curl -fL -H "User-Agent: ${USER_AGENT}" -o "${ZIP_FILE}" "${DOWNLOAD_URL}"

echo "[3/4] Actualizando binarios y restaurando configuración/mundo..."
unzip -o -q "${ZIP_FILE}" -d "${SERVER_DIR}"
rm -f "${ZIP_FILE}"
chmod +x "${SERVER_DIR}/bedrock_server"

for item in server.properties allowlist.json permissions.json; do
    if [[ -f "${BACKUP_DIR}/${item}" ]]; then
        cp -f "${BACKUP_DIR}/${item}" "${SERVER_DIR}/${item}"
    fi
done

echo "[4/4] Re-sincronizando packs de objetivos Hardcore..."
rm -rf "${SERVER_DIR}/behavior_packs/hardcore_objectives_bp"
rm -rf "${SERVER_DIR}/resource_packs/hardcore_objectives_rp"
cp -r "${ROOT_DIR}/packs/hardcore_objectives_bp" "${SERVER_DIR}/behavior_packs/hardcore_objectives_bp"
cp -r "${ROOT_DIR}/packs/hardcore_objectives_rp" "${SERVER_DIR}/resource_packs/hardcore_objectives_rp"
mkdir -p "${WORLD_DIR}"
cp -f "${ROOT_DIR}/world_config/world_behavior_packs.json" "${WORLD_DIR}/world_behavior_packs.json"
cp -f "${ROOT_DIR}/world_config/world_resource_packs.json" "${WORLD_DIR}/world_resource_packs.json"

python3 "${ROOT_DIR}/scripts/hardcore_watchdog.py" \
    --sync-stats-only \
    --server-dir "${SERVER_DIR}" \
    --world-name "${WORLD_NAME}" \
    --backups-dir "${ROOT_DIR}/backups/fallen_runs"

if [[ -f "${WORLD_DIR}/level.dat" ]]; then
    python3 "${ROOT_DIR}/scripts/enable_hardcore.py" --verify "${WORLD_DIR}/level.dat"
fi

echo "[OK] Servidor actualizado correctamente sin tocar tu mundo."
