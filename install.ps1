<#
.SYNOPSIS
Instala el plugin «Fiscalidad española para Odoo» en Claude Code.

.PARAMETER Origen
Repositorio de GitHub (propietario/nombre) o ruta local del plugin.
Por defecto: bitclick-solution/fiscal-odoo

.EXAMPLE
.\install.ps1
.\install.ps1 -Origen C:\ruta\fiscal-odoo
#>
param(
    [string]$Origen = "bitclick-solution/fiscal-odoo"
)
$ErrorActionPreference = "Stop"

$Marketplace = "bitclick"
$Plugin = "fiscal-odoo"
$Config = Join-Path $HOME ".config\fiscal-odoo"

if (-not (Get-Command claude -ErrorAction SilentlyContinue)) {
    Write-Error "No se encuentra Claude Code (comando claude). Instálalo con la guía de https://code.claude.com/docs/en/setup y vuelve a ejecutar este script."
    exit 1
}

$lista = (& claude plugin marketplace list 2>$null) -join "`n"
if ($lista -match "\b$Marketplace\b") {
    Write-Host "El marketplace $Marketplace ya está añadido: se actualiza."
    & claude plugin marketplace update $Marketplace
} else {
    & claude plugin marketplace add $Origen
}
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& claude plugin install "$Plugin@$Marketplace"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

New-Item -ItemType Directory -Force -Path $Config | Out-Null

Write-Host ""
Write-Host "Plugin instalado."
Write-Host ""
Write-Host "Siguientes pasos:"
Write-Host "  1. Abre Claude Code en cualquier carpeta."
Write-Host "  2. Escribe: /fiscal-odoo estado"
Write-Host "  3. Crea el perfil de tu empresa con: /fiscal-odoo perfil"
Write-Host ""
Write-Host "El perfil se guarda en $Config y no sale de tu equipo."
