#!/usr/bin/env python3
"""Busca datos privados en el repositorio antes de publicarlo.

Uso:
    python scripts/check_privado.py [RUTA ...] [--estricto]

Sin rutas revisa todo el repositorio. Aplica dos tipos de reglas:

- Reglas genéricas, incluidas en este script: identificadores fiscales españoles
  con control correcto que no están en tests/golden/nif_ficticios.txt, IBAN
  válidos, correos y enlaces de dominios no permitidos, ids de Odoo escritos en
  las skills y cifras de capital social.
- Lista privada de términos (nombres de personas, clientes, bases de datos).
  No se guarda en el repositorio. Se lee, en este orden, de la variable de
  entorno PRIVADO_LISTA (términos separados por saltos de línea) o del fichero
  que indique PRIVADO_LISTA_FICHERO. Con --estricto, falla si no hay lista.

Devuelve 0 si no encuentra nada y 1 si encuentra algo. Solo usa la biblioteca
estándar.
"""

import argparse
import os
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ALLOWLIST_NIF = RAIZ / "tests" / "golden" / "nif_ficticios.txt"
EXTENSIONES = {".md", ".json", ".py", ".txt", ".csv", ".yml", ".yaml", ".toml", ".sh", ".ps1", ".html"}
EXCLUIR = {".git", "__pycache__", "node_modules", ".venv"}
LETRAS_DNI = "TRWAGMYFPDXBNJZSQVHLCKE"

DOMINIOS_PERMITIDOS = {
    "github.com", "githubusercontent.com",
    "conectoreserp.es",
    "claude.com", "claude.ai", "anthropic.com",
    "boe.es", "agenciatributaria.gob.es", "agenciatributaria.es", "europa.eu",
    "odoo.com", "odoo-community.org",
    "astral.sh", "python.org", "opensource.org", "choosealicense.com",
    "pypi.org",  # bitclick-odoo-mcp, en «Conectar con Odoo» del README del plugin
    "example.com", "example.org", "example.net", "ejemplo.es",
    "img.shields.io",  # insignias del README
    "bitclick.solutions",  # web de la autora, en «Más de Bitclick»
    "127.0.0.1", "localhost",  # el Odoo demo de tests/odoo-demo
}

# Ids de Odoo escritos en la documentación: "(id 8)", "id: 157", "diario 9",
# "21% S (8)" o una columna "| id |". Solo en skills/, data/ y templates/ del plugin.
REGLAS_IDS = [
    (re.compile(r"\(\s*id\s*\d+\s*\)", re.I), "id de Odoo entre paréntesis"),
    (re.compile(r"\bids?\s*[:=]\s*\d+", re.I), "id de Odoo con valor"),
    (re.compile(r"\b(?:diario|journal|cuenta|impuesto|posici[oó]n fiscal)\s+[\w%. -]{0,20}\(\d{1,4}\)", re.I),
     "id de Odoo junto a un diario, cuenta o impuesto"),
    (re.compile(r"\d{1,2}\s?%\s?[A-Z]{1,4}[\w ]{0,12}\(\d{1,4}\)"), "id de Odoo junto a un impuesto"),
    (re.compile(r"\b(?:diario|journal)\s+\d{1,4}\b", re.I), "id de Odoo de un diario"),
    (re.compile(r"\|\s*id\s*\|", re.I), "columna de ids de Odoo"),
    (re.compile(r"\"id\"\s*:\s*\d+"), "id de Odoo en JSON"),
]
# Nombres públicos que contienen un término de la lista privada: se quitan de la
# línea antes de buscar esos términos. Es el paquete de PyPI que instala mcp-local.
NOMBRES_PUBLICOS = ("bitclick-odoo-mcp",)

REGLA_CAPITAL = re.compile(r"capital[^\n]{0,60}?\d{1,3}(?:\.\d{3})+(?:,\d{2})?\s?€", re.I)

PATRON_NIF = re.compile(r"\b(?:ES)?(?:\d{8}[A-Z]|[XYZ]\d{7}[A-Z]|[ABCDEFGHJNPQRSUVW]\d{7}[0-9A-J])\b")
PATRON_IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?:[ ]?[0-9A-Z]{4}){3,7}(?:[ ]?[0-9A-Z]{1,3})?\b")
# El dominio termina en letras: así «bitclick-odoo-mcp@1.6.0» (paquete y versión) no cuenta como correo.
PATRON_EMAIL = re.compile(r"\b[\w.+-]+@([\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,})\b")
PATRON_URL = re.compile(r"https?://([\w-]+(?:\.[\w-]+)+)", re.I)


def normaliza(texto):
    sin_tildes = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sin_tildes if not unicodedata.combining(c)).lower()


def control_nif_es(valor):
    v = valor.upper()
    if v.startswith("ES"):
        v = v[2:]
    if re.fullmatch(r"\d{8}[A-Z]", v):
        return LETRAS_DNI[int(v[:8]) % 23] == v[8]
    if re.fullmatch(r"[XYZ]\d{7}[A-Z]", v):
        return LETRAS_DNI[int(str("XYZ".index(v[0])) + v[1:8]) % 23] == v[8]
    digitos = [int(c) for c in v[1:8]]
    pares = sum(digitos[1::2])
    impares = sum((2 * d) // 10 + (2 * d) % 10 for d in digitos[0::2])
    c = (10 - (pares + impares) % 10) % 10
    return v[8] in (str(c), "JABCDEFGHI"[c])


def iban_valido(valor):
    v = valor.replace(" ", "").upper()
    if len(v) < 15 or len(v) > 34:
        return False
    reordenado = v[4:] + v[:4]
    numero = "".join(str(int(c, 36)) for c in reordenado)
    return int(numero) % 97 == 1


def dominio_permitido(dominio):
    d = dominio.lower().rstrip(".")
    return any(d == p or d.endswith("." + p) for p in DOMINIOS_PERMITIDOS)


def cargar_lista_privada():
    texto = os.environ.get("PRIVADO_LISTA")
    if not texto and os.environ.get("PRIVADO_LISTA_FICHERO"):
        ruta = Path(os.environ["PRIVADO_LISTA_FICHERO"]).expanduser()
        if ruta.exists():
            texto = ruta.read_text(encoding="utf-8")
    if not texto:
        return []
    return [normaliza(l.strip()) for l in texto.splitlines() if l.strip() and not l.strip().startswith("#")]


def cargar_allowlist_nif():
    if not ALLOWLIST_NIF.exists():
        return set()
    lineas = ALLOWLIST_NIF.read_text(encoding="utf-8").splitlines()
    return {l.strip().upper() for l in lineas if l.strip() and not l.startswith("#")}


def ficheros(rutas):
    for ruta in rutas:
        ruta = Path(ruta)
        if ruta.is_file():
            yield ruta
            continue
        for f in sorted(ruta.rglob("*")):
            if f.is_file() and f.suffix.lower() in EXTENSIONES and not (set(f.parts) & EXCLUIR):
                yield f


def es_documentacion_de_odoo(ruta):
    try:
        partes = ruta.resolve().relative_to(RAIZ).parts
    except ValueError:
        return True  # Fuera del repositorio: aplica todas las reglas.
    return partes[:2] == ("plugins", "fiscal-odoo") and len(partes) > 2 and partes[2] in {"skills", "data", "templates"}


def revisar(ruta, lista_privada, allowlist_nif):
    hallazgos = []
    texto = ruta.read_text(encoding="utf-8", errors="replace")
    es_este_script = ruta.resolve() == Path(__file__).resolve()
    reglas_ids = es_documentacion_de_odoo(ruta)
    for n, linea in enumerate(texto.splitlines(), start=1):
        plana = normaliza(linea)
        sin_publicos = plana
        for nombre in NOMBRES_PUBLICOS:
            sin_publicos = sin_publicos.replace(nombre, "")
        for termino in lista_privada:
            if termino and termino in sin_publicos:
                hallazgos.append((n, "término de la lista privada", f"«{termino[:2]}…» ({len(termino)} caracteres)"))
        for m in PATRON_NIF.finditer(linea):
            valor = m.group(0).upper()
            if valor not in allowlist_nif and control_nif_es(valor):
                hallazgos.append((n, "identificador fiscal real o no autorizado", valor))
        for m in PATRON_IBAN.finditer(linea):
            if iban_valido(m.group(0)):
                hallazgos.append((n, "IBAN válido", m.group(0)))
        for m in PATRON_EMAIL.finditer(linea):
            if not dominio_permitido(m.group(1)):
                hallazgos.append((n, "correo de un dominio no permitido", m.group(0)))
        if not es_este_script:
            for m in PATRON_URL.finditer(linea):
                if not dominio_permitido(m.group(1)):
                    hallazgos.append((n, "enlace a un dominio no permitido", m.group(1)))
            if reglas_ids:
                for patron, motivo in REGLAS_IDS:
                    if patron.search(linea):
                        hallazgos.append((n, motivo, linea.strip()[:90]))
            if REGLA_CAPITAL.search(linea):
                hallazgos.append((n, "cifra de capital social", linea.strip()[:90]))
    return hallazgos


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("rutas", nargs="*", help="Ficheros o carpetas. Por defecto, el repositorio")
    parser.add_argument("--estricto", action="store_true", help="Falla si no hay lista privada")
    args = parser.parse_args()

    lista_privada = cargar_lista_privada()
    if not lista_privada:
        aviso = "Sin lista privada: solo se aplican las reglas genéricas."
        if args.estricto:
            print(f"Error. {aviso} Define PRIVADO_LISTA o PRIVADO_LISTA_FICHERO.")
            return 1
        print(f"Aviso. {aviso}")

    allowlist_nif = cargar_allowlist_nif()
    total = 0
    for f in ficheros(args.rutas or [RAIZ]):
        for n, motivo, detalle in revisar(f, lista_privada, allowlist_nif):
            total += 1
            try:
                nombre = f.resolve().relative_to(RAIZ)
            except ValueError:
                nombre = f
            print(f"{nombre}:{n}: {motivo}: {detalle}")
    if total:
        print(f"\n{total} hallazgos. Corrige o justifica cada uno antes de publicar.")
        return 1
    print("Sin hallazgos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
