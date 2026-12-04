#!/usr/bin/env bash
# Desinstala el plugin «Fiscalidad española para Odoo» de Claude Code.
#
# Uso: ./uninstall.sh [--borrar-perfil]
#   --borrar-perfil  Borra también ~/.config/fiscal-odoo (perfiles
#                    de empresa). Sin esta opción, los perfiles se conservan.
set -euo pipefail

MARKETPLACE="bitclick"
PLUGIN="fiscal-odoo"
CONFIG="$HOME/.config/fiscal-odoo"

claude plugin uninstall "$PLUGIN@$MARKETPLACE" || echo "El plugin no estaba instalado."
claude plugin marketplace remove "$MARKETPLACE" || echo "El marketplace no estaba añadido."

if [ "${1:-}" = "--borrar-perfil" ]; then
  rm -rf "$CONFIG"
  echo "Perfiles borrados de $CONFIG."
else
  echo "Plugin desinstalado. Los perfiles siguen en $CONFIG."
fi
