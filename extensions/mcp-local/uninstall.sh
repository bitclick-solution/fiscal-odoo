#!/usr/bin/env bash
# Quita el servidor MCP odoo de Claude Code. No borra el fichero de configuración
# de bitclick-odoo-mcp (~/.config/odoo/config.json), que contiene tus credenciales:
# bórralo tú si ya no lo necesitas.
set -euo pipefail
claude mcp remove odoo --scope user || echo "No había ningún servidor MCP llamado odoo."
echo "Las credenciales siguen en ~/.config/odoo/config.json. Bórralo si ya no lo necesitas."
