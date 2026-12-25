#!/usr/bin/env bash
set -euo pipefail

# =============================================================================
# Instalador automático de Minecraft Bedrock Dedicated Server (Ubuntu Linux)
# Modo HARDCORE nativo + 100% Logros + HUD secuencial de 4 Bosses
# =============================================================================

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVER_DIR="${ROOT_DIR}/server"
WORLD_NAME="HardcoreWorld"
WORLD_DIR="${SERVER_DIR}/worlds/${WORLD_NAME}"
API_URL="https://net-secondary.web.minecraft-services.net/api/v1.0/download/links"
USER_AGENT="Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"

echo "================================================================="
echo " Instalador Servidor Minecraft Bedrock HARDCORE (4 Bosses)"
echo "================================================================="

if [[ "$(uname -s)" != "Linux" ]]; then
    echo "[ERROR] Este script está diseñado para ejecutarse en Ubuntu Linux."
    exit 1
fi

echo "[1/6] Comprobando dependencias del sistema..."
MISSING_PKGS=()
for cmd in curl jq unzip python3 screen; do
    if ! command -v "${cmd}" >/dev/null 2>&1; then
        MISSING_PKGS+=("${cmd}")
    fi
done

if [[ ${#MISSING_PKGS[@]} -gt 0 ]]; then
    echo "Instalando paquetes necesarios: ${MISSING_PKGS[*]} libcurl4 openssl"
    sudo apt-get update -y
    sudo apt-get install -y "${MISSING_PKGS[@]}" libcurl4 openssl
fi

echo "[2/6] Consultando la última versión oficial de Bedrock Dedicated Server (Linux)..."
DOWNLOAD_URL="$(curl -fsSL -H "User-Agent: ${USER_AGENT}" "${API_URL}" \
    | jq -r '.result.links[] | select(.downloadType == "serverBedrockLinux") | .downloadUrl' \
    | head -n 1)"

if [[ -z "${DOWNLOAD_URL}" || "${DOWNLOAD_URL}" == "null" ]]; then
    echo "[ERROR] No se pudo obtener el enlace oficial de descarga de Mojang."
    echo "Descárgalo manualmente de https://www.minecraft.net/en-us/download/server/bedrock"
    exit 1
fi

echo "URL detectada: ${DOWNLOAD_URL}"
ZIP_FILE="${ROOT_DIR}/bedrock-server-latest.zip"

echo "[3/6] Descargando servidor oficial..."
curl -fL -H "User-Agent: ${USER_AGENT}" -o "${ZIP_FILE}" "${DOWNLOAD_URL}"

echo "[4/6] Descomprimiendo en ${SERVER_DIR}..."
mkdir -p "${SERVER_DIR}"
unzip -o -q "${ZIP_FILE}" -d "${SERVER_DIR}"
rm -f "${ZIP_FILE}"
chmod +x "${SERVER_DIR}/bedrock_server"

echo "[5/6] Copiando configuración Hardcore, Behavior Pack y Resource Pack..."
cp -f "${ROOT_DIR}/server.properties" "${SERVER_DIR}/server.properties"
if [[ ! -f "${SERVER_DIR}/allowlist.json" ]]; then
    cp -f "${ROOT_DIR}/allowlist.json" "${SERVER_DIR}/allowlist.json"
fi
if [[ ! -f "${SERVER_DIR}/permissions.json" ]]; then
    cp -f "${ROOT_DIR}/permissions.json" "${SERVER_DIR}/permissions.json"
fi

rm -rf "${SERVER_DIR}/behavior_packs/hardcore_objectives_bp"
rm -rf "${SERVER_DIR}/resource_packs/hardcore_objectives_rp"
mkdir -p "${SERVER_DIR}/behavior_packs" "${SERVER_DIR}/resource_packs" "${WORLD_DIR}"

cp -r "${ROOT_DIR}/packs/hardcore_objectives_bp" "${SERVER_DIR}/behavior_packs/hardcore_objectives_bp"
cp -r "${ROOT_DIR}/packs/hardcore_objectives_rp" "${SERVER_DIR}/resource_packs/hardcore_objectives_rp"
cp -f "${ROOT_DIR}/world_config/world_behavior_packs.json" "${WORLD_DIR}/world_behavior_packs.json"
cp -f "${ROOT_DIR}/world_config/world_resource_packs.json" "${WORLD_DIR}/world_resource_packs.json"

echo "[6/6] Inicializando mundo y activando modo HARDCORE nativo..."
if [[ ! -f "${WORLD_DIR}/level.dat" ]]; then
    echo "Generando mundo inicial '${WORLD_NAME}' (se detendrá automáticamente al estar listo)..."
    FIFO_PATH="$(mktemp -u)"
    mkfifo "${FIFO_PATH}"
    LOG_FILE="${SERVER_DIR}/init_boot.log"

    (
        cd "${SERVER_DIR}"
        LD_LIBRARY_PATH=. ./bedrock_server < "${FIFO_PATH}" > "${LOG_FILE}" 2>&1
    ) &
    SERVER_PID=$!

    exec 3>"${FIFO_PATH}"
    WAIT_SECS=0
    MAX_WAIT=90
    STARTED=0
    while [[ ${WAIT_SECS} -lt ${MAX_WAIT} ]]; do
        if grep -q "Server started\." "${LOG_FILE}" 2>/dev/null; then
            STARTED=1
            break
        fi
        if ! kill -0 "${SERVER_PID}" 2>/dev/null; then
            echo "[ERROR] bedrock_server terminó inesperadamente durante el arranque inicial."
            cat "${LOG_FILE}" || true
            exec 3>&- || true
            rm -f "${FIFO_PATH}"
            exit 1
        fi
        sleep 2
        WAIT_SECS=$((WAIT_SECS + 2))
    done

    if [[ ${STARTED} -eq 1 ]]; then
        echo "stop" >&3
    else
        echo "[ADVERTENCIA] Timeout esperando 'Server started.'; enviando stop igualmente."
        echo "stop" >&3 || true
    fi
    exec 3>&-
    wait "${SERVER_PID}" || true
    rm -f "${FIFO_PATH}"
fi

if [[ -f "${WORLD_DIR}/level.dat" ]]; then
    python3 "${ROOT_DIR}/scripts/enable_hardcore.py" "${WORLD_DIR}/level.dat"
else
    echo "[ERROR] No se encontró ${WORLD_DIR}/level.dat tras la inicialización."
    exit 1
fi

echo ""
echo "================================================================="
echo " ¡Instalación completada con éxito!"
echo " - Para iniciar en primer plano: ./start_server.sh"
echo " - Para iniciar en segundo plano: ./start_server.sh --screen"
echo " - Recuerda abrir el puerto UDP 19132 (y 19133 IPv6): sudo ufw allow 19132/udp"
echo "================================================================="
