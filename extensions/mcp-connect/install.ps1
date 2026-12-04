<#
.SYNOPSIS
Conecta Claude Code con tu Odoo mediante MCP Connect, el servidor MCP alojado
de Conectores ERP. No instala nada en tu equipo.

.DESCRIPTION
Necesitas la URL de tu organización y una clave (empieza por ocx_). Las ves en
la aplicación de Conectores ERP. Claude Code guarda la clave en su
configuración de usuario.
#>
$Nombre = "odoo"
$Registro = "https://app.conectoreserp.es/auth/registro?utm_source=github&utm_medium=plugin&utm_campaign=fiscal-odoo&utm_content=extension-mcp-connect"

if (-not (Get-Command claude -ErrorAction SilentlyContinue)) {
    Write-Host "Error: no se encuentra Claude Code (comando claude). Instálalo con la guía de https://code.claude.com/docs/en/setup." -ForegroundColor Red
    exit 1
}
& claude mcp get $Nombre *> $null
if ($LASTEXITCODE -eq 0) {
    Write-Host "Ya hay un servidor MCP llamado $Nombre en Claude Code. Para sustituirlo, ejecuta antes .\uninstall.ps1."
    exit 0
}

Write-Host "Publicidad de Bitclick, autora de este plugin: si aún no tienes cuenta de MCP Connect, créala aquí (prueba gratuita): $Registro"
Write-Host ""
$Url = Read-Host "URL de tu organización (https://mcp.conectoreserp.es/o/TU_ORGANIZACION/mcp)"
if ($Url -notmatch '^https://mcp\.conectoreserp\.es/o/[^/]+/mcp$') {
    Write-Host "Error: la URL debe tener la forma https://mcp.conectoreserp.es/o/TU_ORGANIZACION/mcp." -ForegroundColor Red
    exit 1
}
$Segura = Read-Host "Clave de MCP Connect (no se muestra al escribir)" -AsSecureString
$Clave = [System.Net.NetworkCredential]::new("", $Segura).Password
if (-not $Clave.StartsWith("ocx_")) {
    Write-Host "Aviso: la clave no empieza por ocx_. Compruébala en la aplicación si la conexión falla."
}

& claude mcp add --transport http $Nombre $Url --scope user --header "Authorization: Bearer $Clave"
$resultado = $LASTEXITCODE
$Clave = $null
if ($resultado -ne 0) { exit $resultado }

Write-Host ""
& claude mcp get $Nombre
Write-Host ""
Write-Host "Servidor MCP $Nombre añadido. Abre una sesión nueva de Claude Code y escribe: /fiscal-odoo estado"
Write-Host "Las escrituras y los permisos se configuran en la aplicación de Conectores ERP."
