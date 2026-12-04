#!/usr/bin/env python3
"""Comprueba la cabecera y los enlaces de cada skill.

Uso:
    python scripts/validar_skills.py

Para cada plugins/fiscal-odoo/skills/*/SKILL.md comprueba que la cabecera YAML tiene name,
description, license y metadata.version; que name coincide con la carpeta;
que description no pasa de 1024 caracteres; y que cada ruta relativa citada
entre comillas invertidas (`references/...`, `../../data/...`,
`../../templates/...`) existe. Revisa también las rutas de skills/*/references/*.md.

Solo usa la biblioteca estándar. Devuelve 0 si todo es correcto y 1 si no.
"""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SKILLS = RAIZ / "plugins" / "fiscal-odoo" / "skills"
PATRON_RUTA = re.compile(r"`((?:\.\./)+(?:data|templates)/[\w./-]+|references/[\w./-]+)`")


def leer_cabecera(texto):
    if not texto.startswith("---\n"):
        return None
    fin = texto.find("\n---\n", 4)
    if fin == -1:
        return None
    cabecera = {}
    metadata = {}
    actual = cabecera
    for linea in texto[4:fin].splitlines():
        if not linea.strip():
            continue
        if linea.startswith("metadata:"):
            actual = metadata
            continue
        if not linea.startswith(" "):
            actual = cabecera
        clave, _, valor = linea.strip().partition(":")
        actual[clave.strip()] = valor.strip().strip('"')
    cabecera["metadata"] = metadata
    return cabecera


def revisar_rutas(fichero, texto, errores):
    for m in PATRON_RUTA.finditer(texto):
        ruta = m.group(1)
        if "*" in ruta or "NOMBRE" in ruta:
            continue
        destino = (fichero.parent / ruta).resolve()
        if not destino.exists():
            errores.append(f"{fichero.relative_to(RAIZ)}: la ruta `{ruta}` no existe")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    errores = []
    skills = sorted(SKILLS.glob("*/SKILL.md"))
    if not skills:
        errores.append("No hay skills en plugins/fiscal-odoo/skills/*/SKILL.md")
    for skill in skills:
        texto = skill.read_text(encoding="utf-8")
        cab = leer_cabecera(texto)
        nombre = skill.parent.name
        if cab is None:
            errores.append(f"{nombre}: falta la cabecera YAML")
            continue
        for clave in ("name", "description", "license"):
            if not cab.get(clave):
                errores.append(f"{nombre}: falta `{clave}` en la cabecera")
        if cab.get("name") != nombre:
            errores.append(f"{nombre}: `name` es {cab.get('name')!r} y la carpeta es {nombre!r}")
        if len(cab.get("description", "")) > 1024:
            errores.append(f"{nombre}: `description` pasa de 1024 caracteres")
        if not cab["metadata"].get("version"):
            errores.append(f"{nombre}: falta `metadata.version`")
        revisar_rutas(skill, texto, errores)
        for ref in sorted((skill.parent / "references").glob("*.md")):
            revisar_rutas(ref, ref.read_text(encoding="utf-8"), errores)

    if errores:
        print("Errores en las skills:")
        for e in errores:
            print(f"- {e}")
        return 1
    print(f"Skills correctas: {len(skills)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
