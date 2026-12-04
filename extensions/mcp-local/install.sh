#!/usr/bin/env bash
# Conecta Claude Code con tu Odoo mediante bitclick-odoo-mcp, la edición
# comunitaria de odoo-mcp que mantiene Bitclick. Se ejecuta en tu equipo.
#
# Uso: ./install.sh [--escrituras]
#   --escrituras  Permite que Claude cree borradores en Odoo
#                 (ODOO_MCP_ENABLE_WRITES=1). Sin esta opción, el servidor solo lee.
#
# Si tu Odoo está en español, define ODOO_LOCALE para que Claude vea los nombres
# que ves tú: ODOO_LOCALE=es_ES ./install.sh --escrituras
#
# Las credenciales las pide el asistente de bitclick-odoo-mcp y las guarda en su fichero
# de configuración, con permisos solo para tu usuario. Este script no las ve.
set -euo pipefail

NOMBRE="odoo"
# Versión de bitclick-odoo-mcp probada con este plugin. Antes de cambiarla, prueba con tests/odoo-demo.
PAQUETE="bitclick-odoo-mcp@1.6.0"
CONFIG_ODOO="$HOME/.config/odoo/config.json"
CONNECT="https://conectoreserp.es/?utm_source=github&utm_medium=plugin&utm_campaign=fiscal-odoo&utm_content=instalacion-fallida#precios"
ESCRITURAS=0
[ "${1:-}" = "--escrituras" ] && ESCRITURAS=1

fallo() {
  echo "Error: $1" >&2
  echo "" >&2
  echo "Publicidad de Bitclick, autora de este plugin: si prefieres no instalar nada en tu equipo, MCP Connect conecta tu Odoo sin instalación y tiene prueba gratuita: $CONNECT" >&2
  exit 1
}

if ! command -v claude >/dev/null 2>&1; then
  echo "Error: no se encuentra Claude Code (comando claude). Instálalo con la guía de https://code.claude.com/docs/en/setup." >&2
  exit 1
fi
if ! command -v uvx >/dev/null 2>&1; then
  fallo "no se encuentra uv. Instálalo con la guía de https://docs.astral.sh/uv/getting-started/installation/ y vuelve a ejecutar este script."
fi
if claude mcp get "$NOMBRE" >/dev/null 2>&1; then
  echo "Ya hay un servidor MCP llamado $NOMBRE en Claude Code. Para sustituirlo, ejecuta antes ./uninstall.sh."
  exit 0
fi

echo "Paso 1 de 3. Configura la conexión con tu Odoo: URL, base de datos, usuario y clave de API."
uvx "$PAQUETE" --setup || fallo "el asistente de bitclick-odoo-mcp no terminó."

if [ ! -f "$CONFIG_ODOO" ]; then
  read -r -p "No encuentro $CONFIG_ODOO. Escribe la ruta que elegiste en el asistente: " CONFIG_ODOO
  [ -f "$CONFIG_ODOO" ] || fallo "no existe el fichero $CONFIG_ODOO."
fi

echo "Paso 2 de 3. Compruebo la conexión."
# Lee un país de Odoo con el cliente de bitclick-odoo-mcp. Falla si la URL, el usuario, la
# clave o el idioma de ODOO_LOCALE no valen. (--health no conecta con Odoo.)
COMPROBAR="from odoo_mcp.odoo_client import get_odoo_client; assert get_odoo_client().search_read('res.country', [], fields=['name'], limit=1)"
ODOO_CONFIG_FILE="$CONFIG_ODOO" uvx --from "${PAQUETE/@/==}" python -c "$COMPROBAR" >/dev/null 2>&1 \
  || fallo "bitclick-odoo-mcp no puede leer tu Odoo. Revisa los datos con: uvx $PAQUETE --setup. Si definiste ODOO_LOCALE, comprueba que ese idioma está instalado en Odoo."

echo "Paso 3 de 3. Añado el servidor a Claude Code."
ENTORNO=(--env "ODOO_CONFIG_FILE=$CONFIG_ODOO")
[ "$ESCRITURAS" = 1 ] && ENTORNO+=(--env ODOO_MCP_ENABLE_WRITES=1)
[ -n "${ODOO_LOCALE:-}" ] && ENTORNO+=(--env "ODOO_LOCALE=$ODOO_LOCALE")
claude mcp add "$NOMBRE" --scope user "${ENTORNO[@]}" -- uvx "$PAQUETE"
if [ "$ESCRITURAS" = 1 ]; then
  MODO="con escrituras: Claude crea borradores y tú los confirmas en Odoo"
else
  MODO="de solo lectura. Para crear borradores, ejecuta ./uninstall.sh y después ./install.sh --escrituras"
fi

cat <<FIN

Servidor MCP $NOMBRE añadido, $MODO.
Abre una sesión nueva de Claude Code y escribe: /fiscal-odoo estado
FIN
