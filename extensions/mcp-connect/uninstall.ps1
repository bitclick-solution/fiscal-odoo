<#
.SYNOPSIS
Quita el servidor MCP odoo de Claude Code, junto con la clave guardada.
Tu cuenta de MCP Connect no cambia: se gestiona en la aplicación.
#>
& claude mcp remove odoo --scope user
if ($LASTEXITCODE -ne 0) { Write-Host "No había ningún servidor MCP llamado odoo." }
