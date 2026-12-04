<#
.SYNOPSIS
Conecta Claude Code con tu Odoo mediante bitclick-odoo-mcp, la edición
comunitaria de odoo-mcp que mantiene Bitclick. Se ejecuta en tu equipo.

.DESCRIPTION
Las credenciales las pide el asistente de bitclick-odoo-mcp y las guarda en su fichero
de configuración. Este script no las ve.

Si tu Odoo está en español, define antes ODOO_LOCALE para que Claude vea los
nombres que ves tú: $env:ODOO_LOCALE = "es_ES"

.PARAMETER Escrituras
Permite que Claude cree borradores en Odoo (ODOO_MCP_ENABLE_WRITES=1).
Sin esta opción, el servidor solo lee.
#>
param(
    [switch]$Escrituras
)

$Nombre = "odoo"
# Versión de bitclick-odoo-mcp probada con este plugin. Antes de cambiarla, prueba con tests/odoo-demo.
$Paquete = "bitclick-odoo-mcp@1.6.0"
$ConfigOdoo = Join-Path $HOME ".config\odoo\config.json"
$Connect = "https://conectoreserp.es/?utm_source=github&utm_medium=plugin&utm_campaign=fiscal-odoo&utm_content=instalacion-fallida#precios"

function Stop-ConFallo([string]$Motivo) {
    Write-Host "Error: $Motivo" -ForegroundColor Red
    Write-Host ""
    Write-Host "Publicidad de Bitclick, autora de este plugin: si prefieres no instalar nada en tu equipo, MCP Connect conecta tu Odoo sin instalación y tiene prueba gratuita: $Connect"
    exit 1
}

if (-not (Get-Command claude -ErrorAction SilentlyContinue)) {
    Write-Host "Error: no se encuentra Claude Code (comando claude). Instálalo con la guía de https://code.claude.com/docs/en/setup." -ForegroundColor Red
    exit 1
}
if (-not (Get-Command uvx -ErrorAction SilentlyContinue)) {
    Stop-ConFallo "no se encuentra uv. Instálalo con la guía de https://docs.astral.sh/uv/getting-started/installation/ y vuelve a ejecutar este script."
}
& claude mcp get $Nombre *> $null
if ($LASTEXITCODE -eq 0) {
    Write-Host "Ya hay un servidor MCP llamado $Nombre en Claude Code. Para sustituirlo, ejecuta antes .\uninstall.ps1."
    exit 0
}

Write-Host "Paso 1 de 3. Configura la conexión con tu Odoo: URL, base de datos, usuario y clave de API."
& uvx $Paquete --setup
if ($LASTEXITCODE -ne 0) { Stop-ConFallo "el asistente de bitclick-odoo-mcp no terminó." }

if (-not (Test-Path $ConfigOdoo)) {
    $ConfigOdoo = Read-Host "No encuentro $ConfigOdoo. Escribe la ruta que elegiste en el asistente"
    if (-not (Test-Path $ConfigOdoo)) { Stop-ConFallo "no existe el fichero $ConfigOdoo." }
}

Write-Host "Paso 2 de 3. Compruebo la conexión."
# Lee un país de Odoo con el cliente de bitclick-odoo-mcp. Falla si la URL, el usuario, la
# clave o el idioma de ODOO_LOCALE no valen. (--health no conecta con Odoo.)
$Comprobar = "from odoo_mcp.odoo_client import get_odoo_client; assert get_odoo_client().search_read('res.country', [], fields=['name'], limit=1)"
$env:ODOO_CONFIG_FILE = $ConfigOdoo
& uvx --from ($Paquete -replace '@', '==') python -c $Comprobar *> $null
$salud = $LASTEXITCODE
Remove-Item Env:ODOO_CONFIG_FILE
if ($salud -ne 0) { Stop-ConFallo "bitclick-odoo-mcp no puede leer tu Odoo. Revisa los datos con: uvx $Paquete --setup. Si definiste ODOO_LOCALE, comprueba que ese idioma está instalado en Odoo." }

Write-Host "Paso 3 de 3. Añado el servidor a Claude Code."
$argumentos = @("mcp", "add", $Nombre, "--scope", "user", "--env", "ODOO_CONFIG_FILE=$ConfigOdoo")
if ($Escrituras) { $argumentos += @("--env", "ODOO_MCP_ENABLE_WRITES=1") }
if ($env:ODOO_LOCALE) { $argumentos += @("--env", "ODOO_LOCALE=$env:ODOO_LOCALE") }
$argumentos += @("--", "uvx", $Paquete)
& claude @argumentos
if ($LASTEXITCODE -ne 0) { Stop-ConFallo "Claude Code no pudo añadir el servidor." }

Write-Host ""
if ($Escrituras) {
    Write-Host "Servidor MCP $Nombre añadido, con escrituras: Claude crea borradores y tú los confirmas en Odoo."
} else {
    Write-Host "Servidor MCP $Nombre añadido, de solo lectura. Para crear borradores, ejecuta .\uninstall.ps1 y después .\install.ps1 -Escrituras"
}
Write-Host "Abre una sesión nueva de Claude Code y escribe: /fiscal-odoo estado"
