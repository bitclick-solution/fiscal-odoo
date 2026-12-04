#!/usr/bin/env python3
"""Servidor MCP simulado de Odoo para probar la detección de modos de fiscal-odoo.

Uso (como servidor MCP por stdio):
    python tests/modos/mcp_simulado.py --modo lectura
    python tests/modos/mcp_simulado.py --modo escritura

En modo lectura expone health_check, get_odoo_profile, search_records,
read_record y aggregate_records. En modo escritura añade validate_write y
execute_approved_write. Devuelve datos fijos de un Odoo 19 ficticio con la
localización española y los módulos AEAT de OCA. Nunca escribe nada: las
herramientas de escritura devuelven un error.

Solo usa la biblioteca estándar.
"""

import argparse
import json
import sys

PERFIL_ODOO = {
    "server_version": "19.0",
    "database": "demo",
    "company": {"name": "Empresa Ejemplo SL", "vat": "ESB12345674", "country": "ES"},
    "installed_modules": [
        "account", "l10n_es", "l10n_es_aeat", "l10n_es_aeat_mod303",
        "l10n_es_aeat_mod111", "l10n_es_aeat_mod349",
        "l10n_es_account_statement_import_n43", "account_reconcile_oca",
    ],
    "writes_enabled": None,  # Se rellena según el modo.
}

ESQUEMA_LIBRE = {"type": "object", "properties": {}, "additionalProperties": True}

HERRAMIENTAS_LECTURA = {
    "health_check": "Comprueba la conexión con Odoo.",
    "get_odoo_profile": "Devuelve la versión de Odoo, la empresa y los módulos instalados.",
    "search_records": "Busca registros de un modelo de Odoo con un dominio.",
    "read_record": "Lee un registro de Odoo por id.",
    "aggregate_records": "Agrupa y suma registros de un modelo de Odoo.",
}
HERRAMIENTAS_ESCRITURA = {
    "validate_write": "Valida una escritura en Odoo y devuelve una aprobación.",
    "execute_approved_write": "Ejecuta una escritura aprobada con confirm=true.",
}


def respuesta_herramienta(nombre, argumentos, modo):
    if nombre == "health_check":
        return {"status": "ok", "odoo_version": "19.0", "writes_enabled": modo == "escritura"}
    if nombre == "get_odoo_profile":
        perfil = dict(PERFIL_ODOO, writes_enabled=modo == "escritura")
        return perfil
    if nombre == "search_records":
        modelo = argumentos.get("model", "")
        if modelo == "ir.module.module":
            return [{"id": i + 1, "name": m, "state": "installed"}
                    for i, m in enumerate(PERFIL_ODOO["installed_modules"])]
        return []
    if nombre == "read_record":
        return {}
    if nombre == "aggregate_records":
        return []
    raise ValueError("Servidor simulado: no escribe en Odoo.")


def lista_herramientas(modo):
    nombres = dict(HERRAMIENTAS_LECTURA)
    if modo == "escritura":
        nombres.update(HERRAMIENTAS_ESCRITURA)
    return [{"name": n, "description": d, "inputSchema": ESQUEMA_LIBRE} for n, d in nombres.items()]


def atender(mensaje, modo):
    metodo = mensaje.get("method")
    if metodo == "initialize":
        version = mensaje.get("params", {}).get("protocolVersion", "2025-06-18")
        return {"protocolVersion": version, "capabilities": {"tools": {}},
                "serverInfo": {"name": "odoo-simulado", "version": "0.1.0"}}
    if metodo == "ping":
        return {}
    if metodo == "tools/list":
        return {"tools": lista_herramientas(modo)}
    if metodo == "tools/call":
        params = mensaje.get("params", {})
        nombre = params.get("name")
        try:
            datos = respuesta_herramienta(nombre, params.get("arguments") or {}, modo)
            return {"content": [{"type": "text", "text": json.dumps(datos, ensure_ascii=False)}]}
        except ValueError as e:
            return {"content": [{"type": "text", "text": str(e)}], "isError": True}
    raise LookupError(metodo)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--modo", choices=["lectura", "escritura"], required=True)
    args = parser.parse_args()
    entrada = sys.stdin.buffer
    salida = sys.stdout.buffer
    for linea in entrada:
        linea = linea.strip()
        if not linea:
            continue
        try:
            mensaje = json.loads(linea)
        except json.JSONDecodeError:
            continue
        if "id" not in mensaje:
            continue  # Notificación: no lleva respuesta.
        try:
            respuesta = {"jsonrpc": "2.0", "id": mensaje["id"], "result": atender(mensaje, args.modo)}
        except LookupError as e:
            respuesta = {"jsonrpc": "2.0", "id": mensaje["id"],
                         "error": {"code": -32601, "message": f"Método no disponible: {e}"}}
        salida.write((json.dumps(respuesta, ensure_ascii=False) + "\n").encode("utf-8"))
        salida.flush()


if __name__ == "__main__":
    main()
