#!/usr/bin/env python3
"""Valida el conjunto de facturas de prueba y, opcionalmente, compara un resultado con él.

Uso:
    python scripts/validar_golden.py
    python scripts/validar_golden.py --resultados RUTA_RESULTADOS.json

Sin argumentos comprueba que tests/golden/esperado.json es coherente con
data/tratamiento.json, que la aritmética cuadra, que cada total aparece en su
documento y que todo identificador fiscal de los documentos está en
tests/golden/nif_ficticios.txt con su dígito de control correcto.

Con --resultados compara la salida de una ejecución de la skill fiscal-facturas
(una lista JSON de objetos con los mismos campos que esperado.json, más
"cuentas") y muestra una tabla con lo que no coincide.

Solo usa la biblioteca estándar. Devuelve 0 si todo es correcto y 1 si no.
"""

import argparse
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
GOLDEN = RAIZ / "tests" / "golden"
TOLERANCIA = 0.02
LETRAS_DNI = "TRWAGMYFPDXBNJZSQVHLCKE"

PATRON_ID_FISCAL = re.compile(
    r"\b(?:ES)?[ABCDEFGHJNPQRSUVW]\d{7}[0-9A-J]\b"  # NIF de entidad
    r"|\b\d{8}[A-Z]\b"  # NIF de persona física
    r"|\b[XYZ]\d{7}[A-Z]\b"  # NIE
    r"|\b(?:AT|BE|BG|CY|CZ|DE|DK|EE|EL|EU|FI|FR|HR|HU|IE|IT|LT|LU|LV|MT|NL|PL|PT|RO|SE|SI|SK)"
    r"[0-9A-Z]{8,12}\b"  # NIF-IVA de la UE y ventanilla única
)


def control_nif_es(valor):
    """Devuelve True si un NIF, NIE o NIF de entidad español tiene el control correcto.

    Devuelve None si el valor no es un identificador español.
    """
    v = valor.upper()
    if v.startswith("ES"):
        v = v[2:]
    if re.fullmatch(r"\d{8}[A-Z]", v):
        return LETRAS_DNI[int(v[:8]) % 23] == v[8]
    if re.fullmatch(r"[XYZ]\d{7}[A-Z]", v):
        numero = int(str("XYZ".index(v[0])) + v[1:8])
        return LETRAS_DNI[numero % 23] == v[8]
    if re.fullmatch(r"[ABCDEFGHJNPQRSUVW]\d{7}[0-9A-J]", v):
        digitos = [int(c) for c in v[1:8]]
        pares = sum(digitos[1::2])
        impares = sum((2 * d) // 10 + (2 * d) % 10 for d in digitos[0::2])
        c = (10 - (pares + impares) % 10) % 10
        esperado_num, esperado_letra = str(c), "JABCDEFGHI"[c]
        if v[0] in "ABEH":
            return v[8] == esperado_num
        if v[0] in "KPQSNW":
            return v[8] == esperado_letra
        return v[8] in (esperado_num, esperado_letra)
    return None


def cargar_allowlist():
    lineas = (GOLDEN / "nif_ficticios.txt").read_text(encoding="utf-8").splitlines()
    return {l.strip().upper() for l in lineas if l.strip() and not l.startswith("#")}


def casillas_de(caso_tratamiento, modelo):
    casillas = (caso_tratamiento or {}).get("casillas") or {}
    valores = casillas.get(modelo) or {}
    return {str(c).zfill(2) for c in valores.values() if c}


def normaliza_casillas(lista):
    return {str(c).zfill(2) for c in (lista or [])}


def formatos_importe(importe):
    """Formas en que un importe puede aparecer en un documento."""
    texto = f"{importe:.2f}"
    entero, dec = texto.split(".")
    miles = f"{int(entero):,}".replace(",", ".")
    return {f"{entero},{dec}", f"{miles},{dec}", f"{entero}.{dec}", f"{int(entero):,}.{dec}"}


def validar_conjunto(errores):
    tratamiento = json.loads((RAIZ / "plugins" / "fiscal-odoo" / "data" / "tratamiento.json").read_text(encoding="utf-8"))
    por_caso = {c["caso"]: c for c in tratamiento["casos"]}
    esperado = json.loads((GOLDEN / "esperado.json").read_text(encoding="utf-8"))
    allowlist = cargar_allowlist()

    for nif in sorted(allowlist):
        if control_nif_es(nif) is False:
            errores.append(f"nif_ficticios.txt: {nif} no tiene el control correcto")

    ids = [c["id"] for c in esperado["casos"]]
    if len(ids) != len(set(ids)):
        errores.append("esperado.json: hay ids repetidos")

    for c in esperado["casos"]:
        cid = c["id"]
        doc = GOLDEN / "docs" / f"{cid}.txt"
        if not doc.exists():
            errores.append(f"{cid}: falta {doc.relative_to(RAIZ)}")
            continue
        texto = doc.read_text(encoding="utf-8")

        for encontrado in PATRON_ID_FISCAL.findall(texto):
            if not any(ch.isdigit() for ch in encontrado):
                continue
            if encontrado.upper() not in allowlist:
                errores.append(f"{cid}: identificador fiscal {encontrado} fuera de nif_ficticios.txt")
            elif control_nif_es(encontrado) is False:
                errores.append(f"{cid}: {encontrado} no tiene el control correcto")

        if not c.get("registrar"):
            continue

        casos = c.get("casos_fiscales", [])
        for caso in casos:
            if caso != "REVISAR" and caso not in por_caso:
                errores.append(f"{cid}: el caso {caso} no existe en tratamiento.json")

        usos = {por_caso[k]["uso"] for k in casos if k in por_caso}
        tipo = c.get("move_type")
        if usos == {"venta"} and tipo not in ("out_invoice", "out_refund"):
            errores.append(f"{cid}: casos de venta con move_type {tipo}")
        if usos == {"compra"} and tipo not in ("in_invoice", "in_refund"):
            errores.append(f"{cid}: casos de compra con move_type {tipo}")
        if len(usos) > 1:
            errores.append(f"{cid}: mezcla casos de compra y de venta")

        c303 = set()
        c111 = set()
        for caso in casos:
            c303 |= casillas_de(por_caso.get(caso), "303")
            c111 |= casillas_de(por_caso.get(caso), "111")
        if c.get("iva_deducible") is False:
            c303 = set()
        if normaliza_casillas(c.get("casillas_303")) != c303:
            errores.append(f"{cid}: casillas_303 {sorted(normaliza_casillas(c.get('casillas_303')))} "
                           f"y tratamiento.json da {sorted(c303)}")
        if normaliza_casillas(c.get("casillas_111")) != c111:
            errores.append(f"{cid}: casillas_111 {sorted(normaliza_casillas(c.get('casillas_111')))} "
                           f"y tratamiento.json da {sorted(c111)}")

        modelos = set()
        if c303:
            modelos.add("303")
        if c111:
            modelos.add("111")
        if "IRPF_ALQUILER" in casos:
            modelos.add("115")
        if any("modelo_349" in por_caso.get(k, {}) for k in casos):
            modelos.add("349")
        if set(c.get("modelos", [])) != modelos:
            errores.append(f"{cid}: modelos {sorted(c.get('modelos', []))} y deberían ser {sorted(modelos)}")

        calculado = c["base_total"] + c["cuota_total"] - c["retencion_total"]
        if abs(calculado - c["total"]) > TOLERANCIA:
            errores.append(f"{cid}: base + cuota - retención = {calculado:.2f} y total = {c['total']:.2f}")
        if not any(f in texto for f in formatos_importe(c["total"])):
            errores.append(f"{cid}: el total {c['total']:.2f} no aparece en el documento")

    return esperado


def comparar(esperado, ruta_resultados):
    resultados = json.loads(Path(ruta_resultados).read_text(encoding="utf-8"))
    if isinstance(resultados, dict):
        resultados = resultados.get("resultados", [])
    por_id = {r.get("id"): r for r in resultados}
    filas = []
    for e in esperado["casos"]:
        cid = e["id"]
        r = por_id.get(cid)
        fallos = []
        if r is None:
            filas.append((cid, ["sin resultado"]))
            continue
        for campo in ("tipo_documento", "registrar", "escalar"):
            if r.get(campo) != e[campo]:
                fallos.append(f"{campo}: {r.get(campo)!r} (esperado {e[campo]!r})")
        if e["registrar"] and r.get("registrar"):
            if r.get("move_type") != e["move_type"]:
                fallos.append(f"move_type: {r.get('move_type')!r} (esperado {e['move_type']!r})")
            if set(r.get("casos_fiscales") or []) != set(e["casos_fiscales"]):
                fallos.append(f"casos: {sorted(r.get('casos_fiscales') or [])} (esperado {sorted(e['casos_fiscales'])})")
            cuentas = [str(x)[:3] for x in (r.get("cuentas") or [])]
            if not cuentas or any(x not in e["cuentas_admitidas"] for x in cuentas):
                fallos.append(f"cuentas: {cuentas} (admitidas {e['cuentas_admitidas']})")
            if (r.get("moneda") or "").upper() != e["moneda"]:
                fallos.append(f"moneda: {r.get('moneda')!r} (esperado {e['moneda']!r})")
            try:
                if abs(float(r.get("total")) - e["total"]) > TOLERANCIA:
                    fallos.append(f"total: {r.get('total')} (esperado {e['total']})")
            except (TypeError, ValueError):
                fallos.append(f"total: {r.get('total')!r} (esperado {e['total']})")
            if e["iva_deducible"] is not None and r.get("iva_deducible") != e["iva_deducible"]:
                fallos.append(f"iva_deducible: {r.get('iva_deducible')!r} (esperado {e['iva_deducible']!r})")
            for campo in ("casillas_303", "casillas_111"):
                if normaliza_casillas(r.get(campo)) != normaliza_casillas(e[campo]):
                    fallos.append(f"{campo}: {sorted(normaliza_casillas(r.get(campo)))} "
                                  f"(esperado {sorted(normaliza_casillas(e[campo]))})")
            if set(r.get("modelos") or []) != set(e["modelos"]):
                fallos.append(f"modelos: {sorted(r.get('modelos') or [])} (esperado {sorted(e['modelos'])})")
        filas.append((cid, fallos))

    correctos = sum(1 for _, f in filas if not f)
    print(f"\nResultado: {correctos} de {len(filas)} correctos\n")
    print("| Caso | Estado | Diferencias |")
    print("|---|---|---|")
    for cid, fallos in filas:
        estado = "correcto" if not fallos else "fallo"
        print(f"| {cid} | {estado} | {'; '.join(fallos) if fallos else ''} |")
    return correctos == len(filas)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--resultados", help="JSON con la salida de una ejecución de la skill")
    args = parser.parse_args()

    errores = []
    esperado = validar_conjunto(errores)
    if errores:
        print("El conjunto de prueba tiene errores:")
        for e in errores:
            print(f"- {e}")
        return 1
    print(f"Conjunto de prueba correcto: {len(esperado['casos'])} casos.")

    if args.resultados:
        return 0 if comparar(esperado, args.resultados) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
