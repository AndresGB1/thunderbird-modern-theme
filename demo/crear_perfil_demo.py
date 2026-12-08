#!/usr/bin/env python3
"""Crea un perfil de Thunderbird de DEMOSTRACIÓN, con correos y nombres inventados, para tomar
capturas del tema sin mostrar datos reales.

Uso:  python3 demo/crear_perfil_demo.py /ruta/carpeta-nueva [ruta/al/conversations-parchado.xpi]
Luego: open -n -a Thunderbird --args -no-remote -profile /ruta/carpeta-nueva

- Cuenta POP de mentira (ana@example.com) que nunca se conecta: no revisa correo al abrir.
- Carpetas tipo Gmail (Destacados, Importantes) y etiquetas con colores.
- Una conversación con adjuntos (PDF, Excel, imagen) para ver la vista de Conversations.
- Copia el tema; como la cuenta es POP y no IMAP, en la copia las reglas de la barra de carpetas
  se aplican a "pop3" (en una cuenta de Gmail real se aplican a "imap").
"""
import base64
import json
import pathlib
import shutil
import struct
import sys
import zlib
from email.message import EmailMessage
from email.utils import format_datetime, make_msgid
from datetime import datetime, timedelta, timezone

RAIZ = pathlib.Path(__file__).resolve().parent.parent
HOST = "pop.example.com"
CUENTA_URI = f"mailbox://ana@{HOST}/"
AHORA = datetime(2026, 12, 8, 16, 30, tzinfo=timezone(timedelta(hours=-5)))

ETIQUETAS = {
    "Clientes": "#4a86e8",
    "Proveedores": "#8e63ce",
    "Facturas": "#16a766",
    "Envíos": "#a46a21",
    "Licitaciones": "#ffad47",
    "Boletines": "#b9b9b9",
}


def png(ancho, alto, c1, c2):
    """PNG con un degradado diagonal (sin librerías externas)."""
    filas = []
    for y in range(alto):
        fila = bytearray([0])
        for x in range(ancho):
            t = (x + y) / (ancho + alto)
            fila += bytes(int(a + (b - a) * t) for a, b in zip(c1, c2))
        filas.append(bytes(fila))
    def trozo(tipo, datos):
        return struct.pack(">I", len(datos)) + tipo + datos + struct.pack(">I", zlib.crc32(tipo + datos))
    return (b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", struct.pack(">IIBBBBB", ancho, alto, 8, 2, 0, 0, 0))
            + trozo(b"IDAT", zlib.compress(b"".join(filas))) + trozo(b"IEND", b""))


PDF = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj "
       b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n")


def correo(de, para, asunto, texto, hace, leido=True, destacado=False, adjuntos=(), msgid=None, responde=None,
           referencias=None):
    m = EmailMessage()
    m["From"] = de
    m["To"] = para
    m["Subject"] = asunto
    m["Date"] = format_datetime(AHORA - hace)
    m["Message-ID"] = msgid or make_msgid(domain="example.com")
    if responde:
        m["In-Reply-To"] = responde
        m["References"] = " ".join(referencias or [responde])
    m.set_content(texto)
    for nombre, tipo, datos in adjuntos:
        principal, sub = tipo.split("/")
        m.add_attachment(datos, maintype=principal, subtype=sub, filename=nombre)
    estado = (0x0001 if leido else 0) | (0x0004 if destacado else 0)
    crudo = m.as_bytes().replace(b"\r\n", b"\n")
    crudo = b"".join(b">" + l if l.startswith(b"From ") else l for l in crudo.splitlines(keepends=True))
    return (b"From - " + (AHORA - hace).strftime("%a %b %d %H:%M:%S %Y").encode() + b"\n"
            + f"X-Mozilla-Status: {estado:04x}\nX-Mozilla-Status2: 00000000\n".encode() + crudo + b"\n")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    perfil = pathlib.Path(sys.argv[1]).expanduser().resolve()
    if perfil.exists() and any(perfil.iterdir()):
        sys.exit(f"{perfil} ya existe y no está vacía.")
    carpeta = perfil / "Mail" / HOST
    carpeta.mkdir(parents=True)
    (perfil / "Mail" / "Local Folders").mkdir(parents=True)

    ana = "Ana Torres <ana@example.com>"
    laura = "Laura Gómez <laura.gomez@example.com>"
    id_cotizacion = make_msgid(domain="example.com")
    id_respuesta = make_msgid(domain="example.com")
    entrada = [
        correo("Banco Ejemplo <avisos@example.org>", ana, "Tu extracto de noviembre ya está disponible",
               "Hola Ana,\n\nTu extracto de noviembre ya se puede consultar.\n", timedelta(days=6)),
        correo(laura, ana, "Cotización de tarjetas de presentación",
               "Hola Ana,\n\n¿Nos puedes cotizar 1.000 tarjetas de presentación a full color, papel de 300 g?\n\n"
               "Gracias,\nLaura", timedelta(days=2, hours=3), msgid=id_cotizacion),
        correo("Transportes Rápidos <despachos@example.net>", ana, "Guía de despacho #48213",
               "Buenos días,\n\nAdjuntamos la guía del despacho de hoy.\n", timedelta(days=1, hours=5),
               adjuntos=[("guia-48213.pdf", "application/pdf", PDF)]),
        correo("Carlos Ruiz <carlos.ruiz@example.org>", ana, "Reunión del jueves",
               "Ana, ¿confirmamos la reunión del jueves a las 10?\n", timedelta(hours=26), destacado=True),
        correo("Papeles del Norte <ventas@example.net>", ana, "Lista de precios 2027",
               "Estimada Ana,\n\nCompartimos la nueva lista de precios.\n", timedelta(hours=20),
               adjuntos=[("precios-2027.xlsx",
                          "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", b"PK\x03\x04demo")]),
        correo("Boletín Gráfico <boletin@example.org>", ana, "Tendencias de diseño para 2027",
               "Las tendencias de diseño de este año…\n", timedelta(hours=9), leido=False),
        correo(laura, ana, "Re: Cotización de tarjetas de presentación",
               "Hola Ana,\n\nPerfecto, aprobamos la cotización. Te envío el logo y el diseño final para que "
               "empiecen la impresión.\n\n¿Nos confirmas la fecha de entrega?\n\nGracias,\nLaura",
               timedelta(hours=2), leido=False, responde=id_respuesta, referencias=[id_cotizacion, id_respuesta],
               adjuntos=[("diseño-final.pdf", "application/pdf", PDF),
                         ("logo.png", "image/png", png(96, 96, (26, 115, 232), (194, 231, 255))),
                         ("cantidades.xlsx",
                          "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", b"PK\x03\x04demo")]),
        correo("Equipo de Facturación <facturas@example.com>", ana, "Factura FE-1024",
               "Adjuntamos la factura electrónica FE-1024.\n", timedelta(minutes=40), leido=False,
               adjuntos=[("FE-1024.pdf", "application/pdf", PDF)]),
    ]
    enviados = [
        correo(ana, laura, "Re: Cotización de tarjetas de presentación",
               "Hola Laura,\n\nClaro que sí: 1.000 tarjetas a full color en papel de 300 g quedan en $180.000.\n\n"
               "Saludos,\nAna", timedelta(days=1, hours=8), msgid=id_respuesta, responde=id_cotizacion),
    ]
    (carpeta / "Inbox").write_bytes(b"".join(entrada))
    (carpeta / "Sent").write_bytes(b"".join(enviados))
    for nombre in ["Drafts", "Trash", "Destacados", "Importantes", *ETIQUETAS]:
        (carpeta / nombre).write_bytes(b"")
    (perfil / "Mail" / "Local Folders" / "Trash").write_bytes(b"")

    prefs = {
        "toolkit.legacyUserProfileCustomizations.stylesheets": True,
        "mailnews.start_page.enabled": False,
        "mailnews.start_page_override.mstone": "ignore",
        "mail.shell.checkDefaultClient": False,
        "mail.rights.version": 1,
        "datareporting.policy.dataSubmissionPolicyBypassNotification": True,
        "toolkit.telemetry.reportingpolicy.firstRun": False,
        "app.donation.eoy.version.viewed": 999,
        "mail.uidensity": 1,
        "mail.addressDisplayFormat": 2,
        "mailnews.default_view_flags": 1,
        "mailnews.default_sort_order": 2,
        "extensions.autoDisableScopes": 0,
        "extensions.enabledScopes": 15,
        "intl.locale.requested": "es-ES",
        "mail.accountmanager.accounts": "account1,account2",
        "mail.accountmanager.defaultaccount": "account1",
        "mail.accountmanager.localfoldersserver": "server2",
        "mail.account.account1.identities": "id1",
        "mail.account.account1.server": "server1",
        "mail.account.account2.server": "server2",
        "mail.identity.id1.fullName": "Ana Torres",
        "mail.identity.id1.useremail": "ana@example.com",
        "mail.identity.id1.valid": True,
        "mail.identity.id1.smtpServer": "smtp1",
        "mail.identity.id1.fcc_folder": CUENTA_URI + "Sent",
        "mail.identity.id1.draft_folder": CUENTA_URI + "Drafts",
        "mail.server.server1.type": "pop3",
        "mail.server.server1.hostname": HOST,
        "mail.server.server1.userName": "ana",
        "mail.server.server1.name": "ana@example.com",
        "mail.server.server1.directory-rel": f"[ProfD]Mail/{HOST}",
        "mail.server.server1.login_at_startup": False,
        "mail.server.server1.check_new_mail": False,
        "mail.server.server1.download_on_biff": False,
        "mail.server.server2.type": "none",
        "mail.server.server2.hostname": "Local Folders",
        "mail.server.server2.userName": "nobody",
        "mail.server.server2.name": "Carpetas locales",
        "mail.server.server2.directory-rel": "[ProfD]Mail/Local Folders",
        "mail.smtpservers": "smtp1",
        "mail.smtp.defaultserver": "smtp1",
        "mail.smtpserver.smtp1.hostname": "smtp.example.com",
        "mail.smtpserver.smtp1.username": "ana",
    }
    lineas = [f"user_pref({json.dumps(k)}, {json.dumps(v)});" for k, v in prefs.items()]
    (perfil / "user.js").write_text("\n".join(lineas) + "\n", encoding="utf-8")

    # Colores de las etiquetas y tamaño de la ventana
    colores = {CUENTA_URI + n: c for n, c in ETIQUETAS.items()}
    (perfil / "folderTree.json").write_text(json.dumps({"colors": colores}, ensure_ascii=False), encoding="utf-8")
    ventana = "chrome://messenger/content/messenger.xhtml"
    (perfil / "xulstore.json").write_text(json.dumps({ventana: {
        "messengerWindow": {"screenX": "60", "screenY": "60", "width": "1380", "height": "820", "sizemode": "normal"},
        "folderPaneBox": {"width": "250"},
        "messagepaneboxwrapper": {"width": "640", "collapsed": "false"},
        "folderTree": {"mode": "all"},
    }}), encoding="utf-8")

    # Tema (copia, no enlace) adaptado a la cuenta POP de la demo
    (perfil / "chrome").mkdir()
    css = (RAIZ / "userChrome.css").read_text(encoding="utf-8").replace(
        'data-server-type="imap"', 'data-server-type="pop3"')
    extra = []
    for nombre in ["Destacados", "Importantes"]:
        rid = "all-" + base64.b64encode((CUENTA_URI + nombre).encode()).decode()
        extra.append(rid)
    css += ("\n/* Solo para la demo: Destacados e Importantes de la cuenta POP de ejemplo */\n"
            f'#folderTree li[data-server-type="pop3"] > ul > li[id="{extra[0]}"] {{ order: -9 !important; }}\n'
            f'#folderTree li[data-server-type="pop3"] > ul > li[id="{extra[1]}"] {{ order: -8 !important; }}\n'
            f'#folderTree li[data-server-type="pop3"] li:not([data-folder-type])[id="{extra[0]}"] > .container > .icon '
            '{ content: var(--icon-star) !important; --icon-color: #f4b400 !important; fill: #f4b400 !important; '
            'stroke: #e2a300 !important; }\n'
            f'#folderTree li[data-server-type="pop3"] li:not([data-folder-type])[id="{extra[1]}"] > .container > .icon '
            '{ --icon-color: #f4b400 !important; fill: #f4b400 !important; stroke: #e2a300 !important; }\n')
    (perfil / "chrome" / "userChrome.css").write_text(css, encoding="utf-8")
    shutil.copy(RAIZ / "userContent.css", perfil / "chrome" / "userContent.css")

    if len(sys.argv) > 2:
        (perfil / "extensions").mkdir()
        shutil.copy(sys.argv[2], perfil / "extensions" / "gconversation@xulforum.org.xpi")

    print(f"Perfil de demostración creado en {perfil}")


if __name__ == "__main__":
    main()
