#!/usr/bin/env bash
# Instala el plugin «Fiscalidad española para Odoo» en Claude Code.
#
# Uso: ./install.sh [ORIGEN]
#   ORIGEN  Repositorio de GitHub (propietario/nombre) o ruta local del plugin.
#           Por defecto: bitclick-solution/fiscal-odoo
#
# Requisitos: Claude Code (comando `claude`) en el PATH.
set -euo pipefail

ORIGEN="${1:-bitclick-solution/fiscal-odoo}"
MARKETPLACE="bitclick"
PLUGIN="fiscal-odoo"
CONFIG="$HOME/.config/fiscal-odoo"

if ! command -v claude >/dev/null 2>&1; then
  echo "Error: no se encuentra Claude Code (comando claude)." >&2
  echo "Instálalo con la guía de https://code.claude.com/docs/en/setup y vuelve a ejecutar este script." >&2
  exit 1
fi

if claude plugin marketplace list 2>/dev/null | grep -qw "$MARKETPLACE"; then
  echo "El marketplace $MARKETPLACE ya está añadido: se actualiza."
  claude plugin marketplace update "$MARKETPLACE"
else
  claude plugin marketplace add "$ORIGEN"
fi

claude plugin install "$PLUGIN@$MARKETPLACE"

mkdir -p "$CONFIG"
chmod 700 "$CONFIG"

cat <<FIN

Plugin instalado.

Siguientes pasos:
  1. Abre Claude Code en cualquier carpeta.
  2. Escribe: /fiscal-odoo estado
  3. Crea el perfil de tu empresa con: /fiscal-odoo perfil

El perfil se guarda en $CONFIG y no sale de tu equipo.
FIN
