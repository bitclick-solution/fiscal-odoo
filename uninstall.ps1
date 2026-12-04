<#
.SYNOPSIS
Desinstala el plugin «Fiscalidad española para Odoo» de Claude Code.

.PARAMETER BorrarPerfil
Borra también ~\.config\fiscal-odoo (perfiles de empresa).
Sin esta opción, los perfiles se conservan.
#>
param(
    [switch]$BorrarPerfil
)

$Marketplace = "bitclick"
$Plugin = "fiscal-odoo"
$Config = Join-Path $HOME ".config\fiscal-odoo"

& claude plugin uninstall "$Plugin@$Marketplace"
if ($LASTEXITCODE -ne 0) { Write-Host "El plugin no estaba instalado." }
& claude plugin marketplace remove $Marketplace
if ($LASTEXITCODE -ne 0) { Write-Host "El marketplace no estaba añadido." }

if ($BorrarPerfil) {
    if (Test-Path $Config) { Remove-Item -Recurse -Force -Path $Config }
    Write-Host "Perfiles borrados de $Config."
} else {
    Write-Host "Plugin desinstalado. Los perfiles siguen en $Config."
}
