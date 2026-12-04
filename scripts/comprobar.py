#!/usr/bin/env python3
"""Ejecuta todas las comprobaciones del repositorio, como la CI.

Uso:
    python scripts/comprobar.py

Ejecuta validar_skills.py, validar_golden.py y check_privado.py. Si hay una
lista privada (PRIVADO_LISTA o PRIVADO_LISTA_FICHERO), check_privado.py se
ejecuta en modo estricto. Si Claude Code está instalado, ejecuta también
`claude plugin validate --strict` sobre el manifiesto, el marketplace y las
skills.

Devuelve 0 si todo es correcto y 1 si algo falla.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def ejecutar(nombre, orden):
    print(f"\n== {nombre} ==", flush=True)
    resultado = subprocess.run(orden, cwd=RAIZ)
    return resultado.returncode == 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    py = sys.executable
    pasos = [
        ("Skills", [py, "scripts/validar_skills.py"]),
        ("Conjunto de prueba", [py, "scripts/validar_golden.py"]),
    ]
    privado = [py, "scripts/check_privado.py"]
    if os.environ.get("PRIVADO_LISTA") or os.environ.get("PRIVADO_LISTA_FICHERO"):
        privado.append("--estricto")
    pasos.append(("Datos privados", privado))

    claude = shutil.which("claude")
    if claude:
        for ruta in ("plugins/fiscal-odoo/.claude-plugin/plugin.json", ".claude-plugin/marketplace.json", "plugins/fiscal-odoo/skills"):
            pasos.append((f"claude plugin validate {ruta}", [claude, "plugin", "validate", ruta, "--strict"]))
    else:
        print("Aviso. Claude Code no está instalado: se omite claude plugin validate.")

    fallos = [nombre for nombre, orden in pasos if not ejecutar(nombre, orden)]
    print()
    if fallos:
        print(f"Fallan {len(fallos)} comprobaciones: {', '.join(fallos)}.")
        return 1
    print(f"Las {len(pasos)} comprobaciones son correctas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
