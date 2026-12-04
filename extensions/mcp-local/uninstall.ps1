<#
.SYNOPSIS
Quita el servidor MCP odoo de Claude Code.

.DESCRIPTION
No borra el fichero de configuración de bitclick-odoo-mcp (~\.config\odoo\config.json),
que contiene tus credenciales: bórralo tú si ya no lo necesitas.
#>
& claude mcp remove odoo --scope user
if ($LASTEXITCODE -ne 0) { Write-Host "No había ningún servidor MCP llamado odoo." }
Write-Host "Las credenciales siguen en ~\.config\odoo\config.json. Bórralo si ya no lo necesitas."
