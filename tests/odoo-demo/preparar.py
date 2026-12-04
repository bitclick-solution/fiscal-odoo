"""Prepara el Odoo demo de compose.yaml para probar el plugin.

Da a la empresa española de demostración el nombre y el NIF ficticios de las
facturas de tests/golden («Empresa Ejemplo SL», ESB12345674). Después crea el
usuario «fiscal» (contraseña «fiscal»), que solo pertenece a esa empresa y tiene
permisos de administrador contable y de creación de contactos. Así el servidor MCP trabaja en esa empresa
sin tocar las demás.

Uso, con el Odoo demo arrancado:

    python tests/odoo-demo/preparar.py

Después, configura bitclick-odoo-mcp con la URL http://127.0.0.1:8169, la base de datos
«demo», el usuario «fiscal» y la contraseña «fiscal». Solo para el Odoo demo.
El usuario «fiscal» trabaja en español, como una pyme española.
"""

import sys
import xmlrpc.client

URL = "http://127.0.0.1:8169"
BD = "demo"
ADMIN = ("admin", "admin")
USUARIO = {"name": "Fiscal Demo", "login": "fiscal", "password": "fiscal", "lang": "es_ES", "tz": "Europe/Madrid"}
EMPRESA = {"name": "Empresa Ejemplo SL", "vat": "ESB12345674", "street": "Calle Mayor 10", "zip": "50001", "city": "Zaragoza"}


def main():
    uid = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/common").authenticate(BD, *ADMIN, {})
    if not uid:
        sys.exit("No puedo entrar en el Odoo demo. ¿Está arrancado y terminó el primer arranque?")
    obj = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/object")

    def llamar(modelo, metodo, *args, **kw):
        return obj.execute_kw(BD, uid, ADMIN[1], modelo, metodo, list(args), kw)

    dato = llamar("ir.model.data", "search_read", [("module", "=", "base"), ("name", "=", "demo_company_es")], fields=["res_id"])
    if not dato:
        sys.exit("No existe la empresa española de demostración. Arranca el Odoo demo con l10n_es y --with-demo.")
    empresa = dato[0]["res_id"]
    socio = llamar("res.company", "read", [empresa], fields=["partner_id"])[0]["partner_id"][0]
    llamar("res.partner", "write", [socio], EMPRESA)
    print(f"Empresa: {EMPRESA['name']} ({EMPRESA['vat']}).")

    idioma = llamar("res.lang", "search_read", [("code", "=", "es_ES"), ("active", "in", [True, False])], fields=["active"])
    if idioma and not idioma[0]["active"]:
        asistente = llamar("base.language.install", "create", {"lang_ids": [(6, 0, [idioma[0]["id"]])]})
        llamar("base.language.install", "lang_install", [asistente])
        print("Idioma español instalado.")

    grupos = []
    for xmlid in ("base.group_user", "base.group_partner_manager", "account.group_account_manager"):
        modulo, nombre = xmlid.split(".")
        dato = llamar("ir.model.data", "search_read", [("module", "=", modulo), ("name", "=", nombre)], fields=["res_id"])
        grupos.append(dato[0]["res_id"])

    existentes = llamar("res.users", "search", [("login", "=", USUARIO["login"])])
    valores = dict(USUARIO, company_id=empresa, company_ids=[(6, 0, [empresa])], group_ids=[(4, g) for g in grupos])
    if existentes:
        llamar("res.users", "write", existentes, valores)
        print(f"Usuario «{USUARIO['login']}» actualizado.")
    else:
        llamar("res.users", "create", valores)
        print(f"Usuario «{USUARIO['login']}» creado.")
    print("Configura bitclick-odoo-mcp con este usuario y la base de datos «demo».")


if __name__ == "__main__":
    main()
