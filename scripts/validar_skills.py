#!/usr/bin/env python3
"""Comprueba la cabecera y los enlaces de cada skill.

Uso:
    python scripts/validar_skills.py

Para cada plugins/fiscal-odoo/skills/*/SKILL.md comprueba que:

- La cabecera YAML tiene los ocho campos que pide el validador de Tons of
  Skills: name, description, allowed-tools, version, author, license,
  compatibility y tags.
- name coincide con la carpeta, description no pasa de 1024 caracteres y
  version es la del manifiesto del plugin.
- Ningún valor de la cabecera lleva comillas invertidas.
- El cuerpo tiene un título de nivel 1 y las siete secciones de ese
  validador: Overview, Prerequisites, Instructions, Output, Error Handling,
  Examples y Resources.
- Cada ruta relativa citada entre comillas invertidas (`references/...`,
  `../../data/...`, `../../templates/...`) existe. Revisa también las rutas
  de skills/*/references/*.md.

Solo usa la biblioteca estándar. Devuelve 0 si todo es correcto y 1 si no.
"""

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SKILLS = RAIZ / "plugins" / "fiscal-odoo" / "skills"
MANIFIESTO = RAIZ / "plugins" / "fiscal-odoo" / ".claude-plugin" / "plugin.json"
CAMPOS = ("name", "description", "allowed-tools", "version", "author", "license", "compatibility", "tags")
SECCIONES = ("Overview", "Prerequisites", "Instructions", "Output", "Error Handling", "Examples", "Resources")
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


def lineas_fuera_de_codigo(texto):
    dentro = False
    for linea in texto.splitlines():
        if linea.lstrip().startswith(("```", "~~~")):
            dentro = not dentro
            continue
        if not dentro:
            yield linea


def revisar_secciones(nombre, texto, errores):
    cuerpo = texto[texto.find("\n---\n", 4) + len("\n---\n"):]
    lineas = [l.strip() for l in lineas_fuera_de_codigo(cuerpo)]
    if not any(l.startswith("# ") for l in lineas):
        errores.append(f"{nombre}: falta el título de nivel 1")
    for seccion in SECCIONES:
        if f"## {seccion}" not in lineas:
            errores.append(f"{nombre}: falta la sección `## {seccion}`")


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
    version = json.loads(MANIFIESTO.read_text(encoding="utf-8"))["version"]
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
        for clave in CAMPOS:
            if not cab.get(clave):
                errores.append(f"{nombre}: falta `{clave}` en la cabecera")
        for clave, valor in cab.items():
            if isinstance(valor, str) and "`" in valor:
                errores.append(f"{nombre}: `{clave}` lleva comillas invertidas en la cabecera")
        if cab.get("name") != nombre:
            errores.append(f"{nombre}: `name` es {cab.get('name')!r} y la carpeta es {nombre!r}")
        if len(cab.get("description", "")) > 1024:
            errores.append(f"{nombre}: `description` pasa de 1024 caracteres")
        if cab.get("version") and cab["version"] != version:
            errores.append(f"{nombre}: `version` es {cab['version']!r} y el plugin es {version!r}")
        revisar_secciones(nombre, texto, errores)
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
