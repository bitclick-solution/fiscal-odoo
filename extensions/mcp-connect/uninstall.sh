#!/usr/bin/env bash
# Quita el servidor MCP odoo de Claude Code, junto con la clave guardada.
# Tu cuenta de MCP Connect no cambia: se gestiona en la aplicación.
set -euo pipefail
claude mcp remove odoo --scope user || echo "No había ningún servidor MCP llamado odoo."
