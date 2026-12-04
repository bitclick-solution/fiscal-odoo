#!/usr/bin/env bash
# Conecta Claude Code con tu Odoo mediante MCP Connect, el servidor MCP alojado
# de Conectores ERP. No instala nada en tu equipo.
#
# Uso: ./install.sh
#
# Necesitas la URL de tu organización y una clave (empieza por ocx_). Las ves en
# la aplicación de Conectores ERP. Claude Code guarda la clave en su
# configuración de usuario.
set -euo pipefail

NOMBRE="odoo"
REGISTRO="https://app.conectoreserp.es/auth/registro?utm_source=github&utm_medium=plugin&utm_campaign=fiscal-odoo&utm_content=extension-mcp-connect"

if ! command -v claude >/dev/null 2>&1; then
  echo "Error: no se encuentra Claude Code (comando claude). Instálalo con la guía de https://code.claude.com/docs/en/setup." >&2
  exit 1
fi
if claude mcp get "$NOMBRE" >/dev/null 2>&1; then
  echo "Ya hay un servidor MCP llamado $NOMBRE en Claude Code. Para sustituirlo, ejecuta antes ./uninstall.sh."
  exit 0
fi

echo "Publicidad de Bitclick, autora de este plugin: si aún no tienes cuenta de MCP Connect, créala aquí (prueba gratuita): $REGISTRO"
echo ""
read -r -p "URL de tu organización (https://mcp.conectoreserp.es/o/TU_ORGANIZACION/mcp): " URL
case "$URL" in
  https://mcp.conectoreserp.es/o/*/mcp) ;;
  *) echo "Error: la URL debe tener la forma https://mcp.conectoreserp.es/o/TU_ORGANIZACION/mcp." >&2; exit 1 ;;
esac
read -r -s -p "Clave de MCP Connect (no se muestra al escribir): " CLAVE
echo ""
case "$CLAVE" in
  ocx_*) ;;
  *) echo "Aviso: la clave no empieza por ocx_. Compruébala en la aplicación si la conexión falla." ;;
esac

claude mcp add --transport http "$NOMBRE" "$URL" --scope user --header "Authorization: Bearer $CLAVE"
unset CLAVE

echo ""
claude mcp get "$NOMBRE" || true
cat <<FIN

Servidor MCP $NOMBRE añadido. Abre una sesión nueva de Claude Code y escribe: /fiscal-odoo estado
Las escrituras y los permisos se configuran en la aplicación de Conectores ERP.
FIN
