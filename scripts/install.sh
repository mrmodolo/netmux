#!/usr/bin/env bash

# Impede que o script continue em caso de erros
set -euo pipefail

# Garante que está sendo executado como root (sudo)
if [[ $EUID -ne 0 ]]; then
   echo "Erro: Este script de instalação deve ser executado como root (com sudo)." >&2
   exit 1
fi

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INSTALL_DIR="/opt/netmux"

echo "=== Iniciando a instalação do NetMux em ${INSTALL_DIR} ==="

# 1. Cria o diretório de destino e define o diretório temporário para a compilação
mkdir -p "${INSTALL_DIR}"
TEMP_BUILD_DIR=$(mktemp -d -t netmux-build-XXXXXX)

# Garante a limpeza do diretório temporário de build ao sair
trap 'rm -rf "${TEMP_BUILD_DIR}"' EXIT

# 2. Copia os arquivos necessários do projeto para a pasta temporária de build
echo "Copiando arquivos necessários para diretório temporário..."
cp -r "${SRC_DIR}/netmux" "${TEMP_BUILD_DIR}/"
cp -r "${SRC_DIR}/scripts" "${TEMP_BUILD_DIR}/"
cp -r "${SRC_DIR}/contrib" "${TEMP_BUILD_DIR}/"
cp "${SRC_DIR}/pyproject.toml" "${TEMP_BUILD_DIR}/"

# Remove arquivos de cache temporários do diretório temporário
find "${TEMP_BUILD_DIR}" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

# 3. Cria e configura o Virtualenv de produção isolado em /opt/netmux/venv
echo "Criando ambiente virtual Python (virtualenv)..."
python3 -m venv "${INSTALL_DIR}/venv"
"${INSTALL_DIR}/venv/bin/pip" install --upgrade pip --no-cache-dir

echo "Instalando o NetMux no ambiente virtual..."
"${INSTALL_DIR}/venv/bin/pip" install --no-cache-dir "${TEMP_BUILD_DIR}"

# 4. Cria o link simbólico para acesso global ao CLI
echo "Criando link simbólico global em /usr/local/bin/netmux..."
ln -sf "${INSTALL_DIR}/venv/bin/netmux" /usr/local/bin/netmux

# 5. Instala o serviço Systemd a partir do diretório temporário
echo "Configurando o serviço Systemd..."
cp "${TEMP_BUILD_DIR}/contrib/netmux.service" /etc/systemd/system/netmux.service

# 6. Instala o script dispatcher do NetworkManager a partir do diretório temporário
echo "Instalando o script do NetworkManager dispatcher..."
cp "${TEMP_BUILD_DIR}/scripts/90-netmux" /etc/NetworkManager/dispatcher.d/90-netmux
chmod +x /etc/NetworkManager/dispatcher.d/90-netmux

# 7. Recarrega as configurações de serviço do Systemd
echo "Recarregando daemons do Systemd..."
systemctl daemon-reload

echo "=== Instalação Concluída com Sucesso ==="
echo "Para habilitar e iniciar o serviço na inicialização do sistema:"
echo "  sudo systemctl enable netmux.service"
echo "  sudo systemctl start netmux.service"
echo ""
echo "Para verificar o status das interfaces de rede:"
echo "  netmux watch"
