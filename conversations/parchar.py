#!/usr/bin/env python3
"""Parche local del complemento "Thunderbird Conversations" para que se parezca más a Gmail.

Qué cambia:
  1. Respuesta rápida: la cita del mensaje anterior ya no aparece dentro del cuadro de texto.
     Queda oculta tras un botón "•••" (como Gmail) y se agrega sola al enviar, así no se
     borra por error. Además, la línea de cita sale en español ("El ... escribió:").
  1b. Botones "A" (formato) y adjuntar en la respuesta rápida (o soltar archivos encima): abren la
     respuesta completa de Thunderbird con lo escrito y los archivos ya puestos, porque la respuesta
     rápida solo envía texto plano. Para eso se agrega el permiso "compose".
  2. Estilo moderno de la respuesta rápida: botones "Responder" tipo píldora, tarjeta con sombra,
     botón "Enviar" azul y campos sin cajas.
  3. Adjuntos como fichas compactas (icono, nombre y tamaño en una línea; botones al pasar el mouse) e iconos
     de archivo planos y modernos (PDF, Word, Excel, imágenes, diseño, zip...). Si el tipo del archivo
     es genérico, el icono se elige por la extensión.
  4. Barra de arriba de la conversación moderna: asunto grande sin negrita y botones (abrir aparte,
     leído/no leído, plegar, no deseado, archivar, eliminar) en círculos, con los iconos duotono de colores de
     Phosphor (los mismos de la barra de filtros del tema) en vez de los rellenos del complemento.
  5. Los correos más anchos que el panel (facturas, boletines) se achican para que quepan, en vez de quedar
     cortados a la derecha.
  6. El alto de cada correo se mide por el fondo real de su contenido: sale completo de una vez, sin cortarse con
     una barra por dentro, sin crecer por pedazos y sin espacio en blanco debajo (también correos cuyo HTML pide
     alto 100 %).
  7. Encabezado del correo abierto en dos líneas, como Gmail (nombre y correo arriba, "para ..." abajo) y
     etiquetas como fichas pequeñas; la de "Importante" (de Gmail) sin la "x" (quitarla ahí no cambia Gmail).
  8. Correos cerrados del hilo como filas compactas de Gmail: avatar pequeño, nombre, comienzo del texto y fecha,
     sin etiquetas ni dirección de correo; cada uno en su tarjeta, más pegadas entre sí.
  9. Botones del correo abierto (responder, responder a todos, reenviar, detalles, más, clip) con los mismos
     iconos duotono de Phosphor de colores, en círculos que se marcan al pasar el mouse.
 10. Abajo de la conversación, botones "Responder", "Responder a todos" y "Reenviar" como Gmail (sin los
     iconos pequeños que repetían lo mismo) y asunto largo en máximo dos líneas.
 11. Correo abierto como en Gmail: sin recuadro; arriba la fila de botones y debajo el asunto grande con las
     etiquetas de la conversación al lado (ya no dentro del correo) y los botones imprimir y abrir aparte a la
     derecha (el enlace "Imprimir esta conversación" de abajo se quitó); "para mí" en vez de
     "para Yo <correo>".
 12. Al abrir un correo largo, la conversación se desplaza teniendo en cuenta el alto real de la barra de arriba
     (el complemento suponía 44 px), así la fila del remitente no queda tapada.

Cómo funciona: toma el .xpi instalado en el perfil (o la copia original, si ya está parchado),
aplica los cambios de abajo, quita la firma (Thunderbird no la exige: xpinstall.signatures.required=false),
le sube la versión (4.3.18 -> 4.3.18.1) para que Thunderbird note el cambio, le quita el tope de
compatibilidad (strict_max_version, ver abajo) y lo guarda en el perfil.
Cada reemplazo de código se busca exacto. Si una versión nueva del complemento cambió ese código,
el script se detiene sin tocar nada.

El perfil se busca solo (profiles.ini); también se puede indicar con TB_PERFIL=/ruta/al/perfil.

Uso (con Thunderbird CERRADO):
    python3 parchar.py            -> aplica el parche
    python3 parchar.py quitar     -> vuelve a poner el complemento original
Si el complemento se actualiza solo desde la tienda, el parche se pierde: basta con volver a ejecutarlo.
"""
import configparser
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import zipfile

def carpeta_thunderbird():
    casa = pathlib.Path.home()
    if sys.platform == "darwin":
        return casa / "Library/Thunderbird"
    if sys.platform.startswith("win"):
        return pathlib.Path(os.environ["APPDATA"]) / "Thunderbird"
    return casa / ".thunderbird"


def perfil_por_defecto():
    """El perfil que usa Thunderbird: variable TB_PERFIL, o el [Install...] de profiles.ini."""
    if os.environ.get("TB_PERFIL"):
        return pathlib.Path(os.environ["TB_PERFIL"]).expanduser()
    base = carpeta_thunderbird()
    ini = configparser.ConfigParser()
    ini.read(base / "profiles.ini", encoding="utf-8")
    for seccion in ini.sections():
        if seccion.startswith("Install") and ini[seccion].get("Default"):
            return base / ini[seccion]["Default"]
    for seccion in ini.sections():
        if ini[seccion].get("Default") == "1" and ini[seccion].get("Path"):
            ruta = ini[seccion]["Path"]
            return base / ruta if ini[seccion].get("IsRelative", "1") == "1" else pathlib.Path(ruta)
    sys.exit(f"No encontré el perfil de Thunderbird en {base}/profiles.ini (se puede indicar con TB_PERFIL=...)")


PERFIL = perfil_por_defecto()
ID = "gconversation@xulforum.org"
XPI = PERFIL / "extensions" / f"{ID}.xpi"
AQUI = pathlib.Path(__file__).resolve().parent
ORIGINAL = AQUI / "original" / f"{ID}.xpi"
MARCA = "tema-moderno.txt"  # archivo que se agrega al xpi parchado, para reconocerlo
MARCAS_VIEJAS = ["tema-gmail.txt"]  # nombre que usaba antes

# El widget de redacción (ComposeWidget) existe dos veces: el módulo composeWidget.mjs y una copia
# empaquetada por webpack (en 4.3.18 es content/670.bundle.js), que es la que usa el panel de lectura.
# WIDGET significa "cada archivo que contenga esa clase".
WIDGET = "<ComposeWidget>"
CLASE_WIDGET = "class ComposeWidget extends HTMLElement"

# (archivo dentro del xpi, texto original exacto, texto nuevo)
REEMPLAZOS = [
    # --- 1. La cita va aparte, no dentro del cuadro de texto ---
    (
        "content/stub.bundle.js",
        """      let body = await browser.conversations.quoteMsgHdr(id, true);
      body =
        (replyOnTop == 1 ? "\\n\\n" : "") +
        citation +
        body
          .split("\\n")
          .map((l) => `> ${l}`)
          .join("\\n") +
        (replyOnTop == 0 ? "\\n\\n" : "");
""",
        """      let body = await browser.conversations.quoteMsgHdr(id, true);
      // [tema-moderno] La cita no va en el cuadro de texto: queda oculta tras "•••"
      // y el compose-widget la agrega al enviar.
      let quote =
        citation +
        body
          .split("\\n")
          .map((l) => `> ${l}`)
          .join("\\n");
      body = "";
""",
    ),
    (
        "content/stub.bundle.js",
        "          body,\n          showSubject: false,",
        "          body,\n          quote,\n          replyType: type,\n          showSubject: false,",
    ),
    (
        "content/stub.bundle.js",
        "          body: quickReplyState.body,",
        '          body: quickReplyState.body,\n          quote: quickReplyState.quote ?? "",\n'
        '          replyType: quickReplyState.replyType ?? "reply",',
    ),
    # --- Botón "•••" y la cita oculta en el widget de redacción ---
    (
        WIDGET,
        '<text-area class="body"></text-area>',
        '<text-area class="body"></text-area>\n'
        '          <div class="quoteToggleRow" hidden><button class="quoteToggle" type="button">&#8226;&#8226;&#8226;</button></div>\n'
        '          <div class="quotedText" hidden></div>',
    ),
    (
        WIDGET,
        'body.setAttribute("initialvalue", this.getAttribute("body") ?? "");',
        """body.setAttribute("initialvalue", this.getAttribute("body") ?? "");

    // [tema-moderno] Cita oculta tras "•••", como en Gmail. Se muestra sin los "> ".
    let quote = this.getAttribute("quote") ?? "";
    if (quote) {
      let quoteRow = this.shadowRoot.querySelector(".quoteToggleRow");
      let quoteBox = this.shadowRoot.querySelector(".quotedText");
      let quoteToggle = this.shadowRoot.querySelector(".quoteToggle");
      quoteBox.textContent = quote
        .split("\\n")
        .map((l) => l.replace(/^> ?/, ""))
        .join("\\n");
      quoteRow.hidden = false;
      quoteToggle.title = browser.i18n.getMessage("messageBody.showQuotedText");
      quoteToggle.addEventListener("click", () => {
        quoteBox.hidden = !quoteBox.hidden;
        quoteToggle.classList.toggle("open", !quoteBox.hidden);
        quoteToggle.title = browser.i18n.getMessage(
          quoteBox.hidden
            ? "messageBody.showQuotedText"
            : "messageBody.hideQuotedText"
        );
      });
    }""",
    ),
    (
        WIDGET,
        "if (body.value) {",
        'if (body.value || this.getAttribute("quote")) {',
    ),
    (
        WIDGET,
        """      body:
        /** @type {TextAreaRenderer} */ (this.shadowRoot.querySelector(".body"))
          .value ?? "",""",
        "      body: this.#bodyWithQuote(),",
    ),
    (
        WIDGET,
        "  /**\n   * Checks if the form has been modified",
        """  // [tema-moderno] Solo lo que se escribió en el cuadro.
  #rawBody() {
    return (
      /** @type {TextAreaRenderer} */ (this.shadowRoot.querySelector(".body"))
        .value ?? ""
    );
  }

  // [tema-moderno] Lo escrito + la cita oculta, respetando "responder arriba/abajo de la cita".
  #bodyWithQuote() {
    let text = this.#rawBody();
    let quote = this.getAttribute("quote") ?? "";
    if (!quote) {
      return text;
    }
    let onTop = this.getAttribute("replyOnTop");
    if (onTop !== null && Number(onTop) == 0) {
      return quote + "\\n\\n" + text;
    }
    return text.replace(/\\s+$/, "") + "\\n\\n" + quote;
  }

  /**
   * Checks if the form has been modified""",
    ),
    (
        WIDGET,
        'values.body != (this.getAttribute("body") ?? "")',
        'this.#rawBody() != (this.getAttribute("body") ?? "")',
    ),
    # --- Botones "A" (formato) y adjuntar: pasan lo escrito a la ventana completa de respuesta ---
    (
        WIDGET,
        '            <button class="send">',
        '            <button class="tool attach" type="button" hidden><svg-icon aria-hidden="true" hash="attachment"></svg-icon></button>\n'
        '            <button class="tool format" type="button" hidden><span class="fmtA">A</span></button>\n'
        '            <input class="filePicker" type="file" multiple hidden />\n'
        '            <button class="send">',
    ),
    (
        WIDGET,
        '    let discardBtn = this.shadowRoot.querySelector(".discard");',
        """    // [tema-moderno] La respuesta rápida solo envía texto plano. Para adjuntar o dar formato, estos
    // botones abren la respuesta completa de Thunderbird con lo escrito (y los archivos) ya puestos.
    // También se pueden soltar archivos encima del cuadro.
    if (this.getAttribute("inReplyTo")) {
      let attachBtn = this.shadowRoot.querySelector(".attach");
      let formatBtn = this.shadowRoot.querySelector(".format");
      let picker = this.shadowRoot.querySelector(".filePicker");
      attachBtn.hidden = false;
      formatBtn.hidden = false;
      attachBtn.title = browser.i18n.getMessage("compose.attachFiles");
      formatBtn.title = "Formato (abre la ventana completa)";
      attachBtn.addEventListener("click", () => picker.click());
      picker.addEventListener("change", () => {
        let files = Array.from(picker.files ?? []);
        picker.value = "";
        if (files.length) {
          this.#openFullCompose(files);
        }
      });
      formatBtn.addEventListener("click", () => this.#openFullCompose([]));
      this.addEventListener("dragover", (event) => {
        if (event.dataTransfer?.types?.includes("Files")) {
          event.preventDefault();
        }
      });
      this.addEventListener("drop", (event) => {
        let files = Array.from(event.dataTransfer?.files ?? []);
        if (files.length) {
          event.preventDefault();
          this.#openFullCompose(files);
        }
      });
    }

    let discardBtn = this.shadowRoot.querySelector(".discard");""",
    ),
    (
        WIDGET,
        "  // [tema-moderno] Solo lo que se escribió en el cuadro.\n  #rawBody() {",
        """  // [tema-moderno] Abre la respuesta completa (con formato y adjuntos), pone lo escrito arriba de
  // la cita, agrega los archivos y cierra la respuesta rápida. Si algo falla, no cierra nada.
  async #openFullCompose(files) {
    let sendStatus = this.shadowRoot.querySelector(".sendStatus");
    try {
      let modes = {
        reply: "replyToSender",
        replyAll: "replyToAll",
        replyList: "replyToList",
      };
      let mode = modes[this.getAttribute("replyType")] ?? "replyToSender";
      let text = this.#rawBody().replace(/\\s+$/, "");
      let tab = await browser.compose.beginReply(
        Number(this.getAttribute("inReplyTo")),
        mode
      );
      if (text) {
        let current = await browser.compose.getComposeDetails(tab.id);
        if (current.isPlainText) {
          await browser.compose.setComposeDetails(tab.id, {
            plainTextBody: text + "\\n\\n" + (current.plainTextBody ?? ""),
          });
        } else {
          let doc = new DOMParser().parseFromString(current.body ?? "", "text/html");
          let p = doc.createElement("p");
          text.split("\\n").forEach((line, i) => {
            if (i) {
              p.append(doc.createElement("br"));
            }
            p.append(line);
          });
          doc.body.prepend(p);
          await browser.compose.setComposeDetails(tab.id, {
            body: doc.documentElement.outerHTML,
          });
        }
      }
      for (let file of files) {
        await browser.compose.addAttachment(tab.id, { file });
      }
      document.dispatchEvent(new CustomEvent("quick-reply-finished"));
    } catch (ex) {
      console.error(ex);
      sendStatus.textContent = "No se pudo abrir la ventana de respuesta.";
      sendStatus.style.display = "revert";
    }
  }

  // [tema-moderno] Solo lo que se escribió en el cuadro.
  #rawBody() {""",
    ),
    # --- Alto del cuerpo: se vuelve a medir cuando termina de cargar cada imagen o letra ---
    # Conversations mide el alto del correo una sola vez, al cargar. Hay correos (facturas con imágenes o
    # letras que llegan después) que siguen creciendo: el cuerpo se veía cortado, con una barra de
    # desplazamiento por dentro, y antes solo se arreglaba con medidas a ciegas a los 0,3, 1 y 2,5 s (el
    # correo se veía crecer por saltos). Ahora se mide justo cuando termina de cargar cada imagen o letra,
    # y las medidas a ciegas quedan de respaldo. OJO: no usar ResizeObserver. En correos cuyo contenido
    # mide "100 % del alto" (como la cabecera gris de algunas facturas electrónicas), cada medida cambia el
    # tamaño del contenido, eso avisa otra vez, y el correo crece sin parar (bloque gris enorme).
    (
        "content/stub.bundle.js",
        """    // TODO: Handle BIDI

    this.adjustHeight();
""",
        """    // TODO: Handle BIDI

    this.adjustHeight();
    // [tema-moderno] Volver a medir cuando termine de cargar cada imagen o letra del correo.
    const docCorreo = this.iframe?.contentDocument;
    if (docCorreo?.documentElement) {
      let pendiente = false;
      // Tope de seguridad: nunca más de 40 medidas por correo.
      let medidas = 0;
      const remedir = () => {
        if (pendiente || ++medidas > 40) {
          return;
        }
        pendiente = true;
        window.requestAnimationFrame(() => {
          pendiente = false;
          if (this.iframe?.contentDocument === docCorreo) {
            this.adjustHeight();
          }
        });
      };
      // Imágenes que terminan de cargar ("load" no sube, pero se oye en fase de captura) y letras web.
      docCorreo.addEventListener("load", remedir, true);
      docCorreo.fonts?.addEventListener("loadingdone", remedir);
      // Respaldo, por si el aviso no llega: las mismas medidas que antes. Si el alto ya es el correcto, no cambia nada.
      for (const espera of [300, 1000, 2500]) {
        setTimeout(remedir, espera);
      }
    }
""",
    ),
    # Encabezado del correo abierto en dos líneas, como Gmail: nombre y correo arriba, "para ..." abajo.
    # Los destinatarios venían sueltos (un texto y varias etiquetas seguidas); se envuelven en un
    # <span class="tm-para"> para que css/conversation.css los pueda pasar a la segunda línea.
    (
        "content/stub.bundle.js",
        """    extraContacts = react__WEBPACK_IMPORTED_MODULE_0__.createElement(
      react__WEBPACK_IMPORTED_MODULE_0__.Fragment,
      null,
      browser.i18n.getMessage("header.to") + " ",
""",
        """    extraContacts = react__WEBPACK_IMPORTED_MODULE_0__.createElement(
      "span",
      { className: "tm-para" },
      browser.i18n.getMessage("header.to") + " ",
""",
    ),
    # Marca el documento de cada correo dentro de Conversations, para que userContent.css le quite su
    # margen propio y el texto quede alineado con las etiquetas y los adjuntos (la tarjeta ya tiene margen).
    (
        "content/stub.bundle.js",
        """    head.appendChild(style);
""",
        """    head.appendChild(style);
    // [tema-moderno] Para userContent.css: este correo se ve dentro de Conversations.
    iframeDoc.documentElement.classList.add("tm-conversations");
""",
    ),
    # Botón "Reenviar" junto a "Responder" y "Responder a todos", como en Gmail (css/conversation.css oculta
    # los botones pequeños de abajo del correo que repetían lo mismo).
    (
        "content/stub.bundle.js",
        """          react.createElement("svg-icon", { hash: "reply_all" })
        )
    )
  );
}
QuickReply.propTypes = {""",
        """          react.createElement("svg-icon", { hash: "reply_all" })
        ),
      // [tema-moderno] Reenviar, como en Gmail.
      react.createElement(
        "div",
        {
          role: "button",
          tabIndex: "0",
          className: "replyBox forward",
          onClick: (event) =>
            Promise.resolve(
              messageUtils/* messageUtils */.B.forwardMessage(id, event.shiftKey)
            ).catch(console.error),
        },
        react.createElement(
          "span",
          null,
          browser.i18n.getMessage("action.forward")
        ),
        " ",
        react.createElement("svg-icon", { hash: "forward" })
      )
    )
  );
}
QuickReply.propTypes = {""",
    ),
    # El asunto de arriba se corta en dos líneas (css/conversation.css); completo al pasar el mouse.
    (
        "content/833.bundle.js",
        """    if (name == "subject") {
      document.title = subjectElement.textContent;
""",
        """    if (name == "subject") {
      document.title = subjectElement.textContent;
      // [tema-moderno] Asunto completo al pasar el mouse (se ve en máximo dos líneas).
      subjectElement.title = subjectElement.textContent;
""",
    ),
    # --- 3. Iconos de adjuntos: más tipos y elección por extensión ---
    (
        "content/219.bundle.js",
        '  ["application/rtf", "x-office-document"],\n',
        """  ["application/rtf", "x-office-document"],
  // [tema-moderno] Formatos de Office modernos, OpenDocument y comprimidos comunes.
  ["application/vnd.openxmlformats-officedocument.wordprocessingml.document", "x-office-document"],
  ["application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "x-office-spreadsheet"],
  ["application/vnd.openxmlformats-officedocument.presentationml.presentation", "x-office-presentation"],
  ["application/vnd.oasis.opendocument.text", "x-office-document"],
  ["application/vnd.oasis.opendocument.spreadsheet", "x-office-spreadsheet"],
  ["application/vnd.oasis.opendocument.presentation", "x-office-presentation"],
  ["text/csv", "x-office-spreadsheet"],
  ["application/x-zip-compressed", "package-x-generic"],
  ["application/x-rar-compressed", "package-x-generic"],
  ["application/vnd.rar", "package-x-generic"],
  ["application/x-7z-compressed", "package-x-generic"],
  ["application/postscript", "x-office-drawing"],
  ["application/illustrator", "x-office-drawing"],
  ["image/vnd.adobe.photoshop", "x-office-drawing"],
""",
    ),
    (
        "content/219.bundle.js",
        '    return "gtk-file.png";\n',
        """    // [tema-moderno] Tipo genérico (p. ej. application/octet-stream): adivinar por la extensión.
    let ext = (this.#attachmentDetails?.name ?? "").split(".").pop().toLowerCase();
    let byExt = {
      pdf: "application-pdf",
      doc: "x-office-document", docx: "x-office-document", odt: "x-office-document", rtf: "x-office-document",
      xls: "x-office-spreadsheet", xlsx: "x-office-spreadsheet", ods: "x-office-spreadsheet", csv: "x-office-spreadsheet",
      ppt: "x-office-presentation", pptx: "x-office-presentation", odp: "x-office-presentation",
      zip: "package-x-generic", rar: "package-x-generic", "7z": "package-x-generic", gz: "package-x-generic",
      jpg: "image-x-generic", jpeg: "image-x-generic", png: "image-x-generic", gif: "image-x-generic",
      webp: "image-x-generic", heic: "image-x-generic", tif: "image-x-generic", tiff: "image-x-generic",
      ai: "x-office-drawing", eps: "x-office-drawing", psd: "x-office-drawing", cdr: "x-office-drawing",
      svg: "x-office-drawing", indd: "x-office-drawing",
      txt: "text-x-generic", html: "text-html", htm: "text-html",
      ics: "x-office-calendar", vcf: "x-office-address-book",
      mp4: "video-x-generic", mov: "video-x-generic", mp3: "audio-x-generic", wav: "audio-x-generic",
      m4a: "audio-x-generic", ogg: "audio-x-generic",
    }[ext];
    if (byExt) {
      return byExt + ".svg";
    }
    return "file-generic.svg";
""",
    ),
    # Barra de la conversación como Gmail: el asunto va en un contenedor propio (.tm-asunto) para poner al lado
    # las etiquetas de la conversación; css/conversation.css arma las dos filas.
    (
        "content/833.bundle.js",
        """            <div class="conversationHeader">
              <linkified-subject></linkified-subject>
""",
        """            <div class="conversationHeader">
              <div class="tm-asunto"><linkified-subject></linkified-subject></div>
""",
    ),
    (
        "content/833.bundle.js",
        """      let canJunk = this.canJunk(msgData);
""",
        """      // [tema-moderno] Etiquetas de toda la conversación junto al asunto, como Gmail (css/conversation.css
      // oculta las del cuerpo de cada correo abierto). Mismo componente que las de los correos, sin la "x".
      let etiquetas = this.shadowRoot.querySelector(".tm-etiquetas");
      if (!etiquetas) {
        etiquetas = document.createElement("ul", { is: "message-tags" });
        etiquetas.setAttribute("tags", "[]");
        etiquetas.classList.add("tm-etiquetas");
        this.shadowRoot.querySelector(".tm-asunto").append(etiquetas);
      }
      let unicas = new Map();
      for (let msg of msgData) {
        for (let tag of msg.tags ?? []) {
          unicas.set(tag.key, tag);
        }
      }
      let json = JSON.stringify([...unicas.values()]);
      if (etiquetas.getAttribute("tags") != json) {
        etiquetas.setAttribute("tags", json);
      }
      let canJunk = this.canJunk(msgData);
""",
    ),
    # Botón imprimir en la barra (como Gmail); hace lo mismo que el enlace "Imprimir esta conversación" de abajo,
    # que css/conversation.css oculta.
    (
        "content/833.bundle.js",
        """          <button class="button-flat actions-button open-in-new">
""",
        """          <button class="button-flat actions-button print">
            <svg-icon aria-hidden="true" hash="print"></svg-icon>
          </button>
          <button class="button-flat actions-button open-in-new">
""",
    ),
    (
        "content/833.bundle.js",
        """    trash.addEventListener("click", this.#trash.bind(this));
  }
""",
        """    trash.addEventListener("click", this.#trash.bind(this));

    // [tema-moderno] Imprimir la conversación.
    let print = this.shadowRoot.querySelector(".print");
    print.title = browser.i18n.getMessage("message.printConversation");
    print.addEventListener("click", () =>
      ConversationHeader.dispatch(
        _reducer_reducerSummary_mjs__WEBPACK_IMPORTED_MODULE_1__/* .summaryActions */ .kC.printConversation()
      )
    );
  }
""",
    ),
    # --- Medida del alto del correo (reemplaza la del complemento) ---
    # El complemento medía documentElement.scrollHeight con el marco a su alto actual. Eso falla en
    # correos cuyo html/body piden "height: 100 %" (algunas facturas electrónicas, por ejemplo): el body mide
    # lo mismo que el marco y, como trae overflow-x:hidden, se vuelve una caja con barra de desplazamiento
    # propia. Cada medida daba "el alto que ya tenía + 19 px": el correo salía cortado, con una barra por
    # dentro, y crecía por pedazos con cada nueva medida (o sin fin, si se mide cada vez que cambia).
    # Visto con un registro (dump) en el Thunderbird real: 39 → 97 → 155 → 213 → 271 px. Además, poner el
    # marco a 20 px para medir no achicaba la ventana del correo (seguía midiendo con el alto anterior).
    # Ahora:
    #  1. html y body del correo se ponen con alto automático y sin caja de desplazamiento propia.
    #  2. Si el correo es más ancho que el panel, se achica con zoom para que quepa (nunca a menos de 60 %).
    #  3. El alto es el fondo real del contenido (el borde de abajo del body y de sus hijos), que no
    #     depende del alto del marco. Se mide igual con el marco bajito (con el contenedor sostenido para
    #     que la conversación no salte), por si algún hijo depende del alto (tablas al 100 % en modo
    #     antiguo).
    #  4. Solo si de verdad queda desplazamiento horizontal se deja espacio para su barra.
    (
        "content/stub.bundle.js",
        """      const scrollHeight = iframeDoc.documentElement.scrollHeight + 3;
      this.iframe.style.height = scrollHeight + "px";

      // So now we might overflow horizontally, which causes a horizontal
      // scrollbar to appear, which narrows the vertical height available,
      // which causes a vertical scrollbar to appear.
      let iframeStyle = window.getComputedStyle(this.iframe);
      let iframeExternalWidth = parseInt(iframeStyle.width);
      // 20px is a completely arbitrary default value which I hope is
      // greater
      if (iframeDoc.body.scrollWidth > iframeExternalWidth) {
        this.iframe.style.height =
          iframeDoc.documentElement.scrollHeight + 23 + "px";
      }
    };
""",
        """      // [tema-moderno] Medida propia del alto (ver conversations/parchar.py).
      const raiz = iframeDoc.documentElement;
      const cuerpo = iframeDoc.body;
      const v = iframeDoc.defaultView;
      if (!cuerpo || !v) {
        this.iframe.style.height = raiz.scrollHeight + 3 + "px";
        return;
      }
      // 1. html y body con alto automático y sin caja de desplazamiento propia.
      for (const el of [raiz, cuerpo]) {
        el.style.setProperty("height", "auto", "important");
        el.style.setProperty("min-height", "0", "important");
        el.style.setProperty("max-height", "none", "important");
        el.style.setProperty("overflow", "visible", "important");
      }
      // 2. Correos más anchos que el panel: achicarlos para que quepan.
      cuerpo.style.zoom = "";
      const anchoPanel = raiz.clientWidth;
      const anchoCorreo = Math.max(cuerpo.scrollWidth, raiz.scrollWidth);
      if (anchoPanel > 0 && anchoCorreo > anchoPanel + 2) {
        cuerpo.style.zoom = String(Math.max(0.6, anchoPanel / anchoCorreo));
      }
      // 3. Fondo real del contenido, medido con el marco bajito y el contenedor sostenido.
      const desplazados = [];
      for (let el = this.iframe.parentElement; el; el = el.parentElement) {
        if (el.scrollTop) {
          desplazados.push([el, el.scrollTop]);
        }
      }
      const contenedor = this.iframe.parentElement;
      contenedor.style.minHeight = this.iframe.getBoundingClientRect().height + "px";
      this.iframe.style.height = "20px";
      this.iframe.getBoundingClientRect();
      const altoVentana = v.innerHeight;
      let fondo = cuerpo.getBoundingClientRect().bottom;
      for (const hijo of cuerpo.children) {
        const caja = hijo.getBoundingClientRect();
        if (caja.width || caja.height) {
          fondo = Math.max(fondo, caja.bottom);
        }
      }
      const zoom = parseFloat(cuerpo.style.zoom) || 1;
      fondo +=
        v.scrollY +
        (parseFloat(v.getComputedStyle(cuerpo).marginBottom) || 0) * zoom +
        (parseFloat(v.getComputedStyle(raiz).paddingBottom) || 0);
      // 4. Espacio para la barra horizontal solo si hay desplazamiento horizontal de verdad.
      const horizontal = raiz.scrollWidth > raiz.clientWidth + 2;
      const alto = Math.ceil(fondo) + 3 + (horizontal ? 16 : 0);
      this.iframe.style.height = alto + "px";
      contenedor.style.minHeight = "";
      for (const [el, y] of desplazados) {
        el.scrollTop = y;
      }
    };
""",
    ),
    # Al abrir un correo, Conversations desplaza la conversación para dejarlo justo debajo del encabezado
    # fijo de arriba, que supone de 44 px (lo dice su código: "hardcoded and ugly"). El encabezado de dos
    # líneas del tema (botones arriba, asunto abajo) mide más, así que la fila del remitente quedaba tapada
    # en los correos largos. Se usa el alto real del encabezado, que está dentro del shadow DOM de
    # <conversation-header> (document.querySelector solo no lo encuentra).
    (
        "content/stub.bundle.js",
        """        window.scrollTo(
          0,
          this.li.getBoundingClientRect().top + window.scrollY + 5 - 44
        );""",
        """        window.scrollTo(
          0,
          // [tema-moderno] Alto real del encabezado (el del tema mide más de 44 px).
          this.li.getBoundingClientRect().top + window.scrollY - 4 -
            (document.querySelector("conversation-header")?.shadowRoot?.querySelector(".conversationHeaderWrapper")
              ?.getBoundingClientRect().height ?? 44)
        );""",
    ),
    (
        "content/stub.bundle.js",
        """          window.scrollTo(
            0,
            // The header is 44px high (yes, this is hardcoded and ugly).
            this.li.getBoundingClientRect().top + window.scrollY + 5 - 44
          );""",
        """          window.scrollTo(
            0,
            // [tema-moderno] Alto real del encabezado (el del tema mide más de 44 px).
            this.li.getBoundingClientRect().top + window.scrollY - 4 -
              (document.querySelector("conversation-header")?.shadowRoot?.querySelector(".conversationHeaderWrapper")
              ?.getBoundingClientRect().height ?? 44)
          );""",
    ),
]

# CSS que se agrega al final de los archivos del complemento (gana por ir después).
CSS = {
    "content/components/message/attachments.css": AQUI / "css/attachments.css",
    "content/components/compose/composeWidget.css": AQUI / "css/composeWidget.css",
    "content/components/compose/composeFields.css": AQUI / "css/composeFields.css",
    "content/quickreply.css": AQUI / "css/quickreply.css",
    "content/conversation.css": AQUI / "css/conversation.css",
    "content/components/message/messageHeader.css": AQUI / "css/messageHeader.css",
    "content/components/message/messageActionButton.css": AQUI / "css/messageActionButton.css",
    "content/components/message/messageHeaderOptions.css": AQUI / "css/messageHeaderOptions.css",
}

# Línea de cita en español (el complemento no la trae traducida y salía "On ... wrote:").
CITA_ES = {
    "message": "El $date$ a las $time$, $author$ escribió:",
    "placeholders": {
        "author": {"content": "$1", "example": "John Smith"},
        "date": {"content": "$2", "example": "12/01/21"},
        "time": {"content": "$3", "example": "12:14"},
    },
}

# Iconos de la barra de arriba de la conversación: los rellenos del complemento se cambian por los
# "duotone" de Phosphor (phosphor-icons.com, licencia MIT; copia y licencia en ../iconos-phosphor), los
# mismos que usa el tema en la barra de filtros. Cada icono entra como un <g> (escalado de 256 a 24) en el
# mismo id de content/icons/material-icons.svg, así el código del complemento no cambia. El color de cada
# botón lo pone css/conversation.css.
PHOSPHOR = AQUI.parent / "iconos-phosphor"
ICONOS_PHOSPHOR = {
    "open_in_new": "arrow-square-out",
    "new": "envelope-open",  # leído / no leído
    "expand_less": "caret-up",
    "expand_more": "caret-down",
    "whatshot": "warning-octagon",  # correo no deseado (antes una llama)
    "archive": "archive",
    "delete": "trash",
    "invert_colors": "circle-half",  # modo oscuro del mensaje (solo con el Mac en modo oscuro)
    # Botones del correo abierto (arriba a la derecha y abajo); los colores van en css/messageActionButton.css y
    # css/messageHeaderOptions.css
    "reply": "arrow-bend-up-left",
    "reply_all": "arrow-bend-double-up-left",
    "forward": "arrow-bend-up-right",
    "info": "info",  # detalles abiertos
    "info_outline": "info",  # detalles cerrados
    "more_vert": "dots-three-vertical",
    "attachment": "paperclip",
    "print": "printer",  # imprimir la conversación (botón agregado a la barra de arriba)
}
# De estos se quita la parte tenue del duotono (en los tres puntos es un rectángulo que parece una píldora)
SIN_FONDO = {"dots-three-vertical"}
AJUSTE_256_A_24 = 'transform="scale(0.09375)"'


def dibujo_phosphor(nombre):
    """El contenido del <svg> de un icono duotone de Phosphor (sin el cuadro vacío de fondo)."""
    texto = (PHOSPHOR / f"{nombre}-duotone.svg").read_text(encoding="utf-8")
    m = re.search(r"<svg[^>]*>(.*)</svg>", texto, re.S)
    if not m or 'viewBox="0 0 256 256"' not in texto:
        sys.exit(f"Icono de Phosphor inesperado: {nombre}-duotone.svg")
    dibujo = m.group(1).replace('<rect width="256" height="256" fill="none"/>', "")
    if nombre in SIN_FONDO:
        dibujo = re.sub(r'<path [^>]*opacity="0\.2"\s*/>', "", dibujo)
    return " ".join(dibujo.split())


def thunderbird_abierto():
    if not shutil.which("pgrep"):
        return False  # (Windows) no se puede comprobar: hay que cerrarlo a mano
    return subprocess.run(["pgrep", "-ix", "thunderbird"], capture_output=True).returncode == 0


def leer_zip(ruta):
    with zipfile.ZipFile(ruta) as z:
        return {i.filename: z.read(i.filename) for i in z.infolist() if not i.is_dir()}


def escribir_zip(archivos, destino):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        # manifest.json primero, como en los xpi normales
        for nombre in sorted(archivos, key=lambda n: (n != "manifest.json", n)):
            z.writestr(nombre, archivos[nombre])
    tmp = destino.with_suffix(".tmp")
    tmp.write_bytes(buf.getvalue())
    tmp.replace(destino)


def parchar(archivos):
    widgets = [
        n for n in archivos
        if n.startswith("content/") and n.endswith((".js", ".mjs"))
        and CLASE_WIDGET.encode() in archivos[n]
    ]
    if len(widgets) < 2:
        sys.exit(f"Se esperaban 2 copias del widget de redacción y hay {len(widgets)}: {widgets}. Revisar el parche.")

    for destino, viejo, nuevo in REEMPLAZOS:
        for nombre in widgets if destino == WIDGET else [destino]:
            texto = archivos[nombre].decode("utf-8")
            n = texto.count(viejo)
            if n != 1:
                sys.exit(
                    f"No se aplicó nada: en {nombre} el texto a reemplazar aparece {n} veces (se esperaba 1).\n"
                    f"Probablemente el complemento cambió de versión; hay que revisar el parche.\n"
                    f"Texto buscado: {viejo[:80]!r}..."
                )
            archivos[nombre] = texto.replace(viejo, nuevo).encode("utf-8")

    for nombre, css in CSS.items():
        archivos[nombre] = archivos[nombre] + b"\n\n" + css.read_bytes()

    for icono in sorted((AQUI / "iconos").glob("*.svg")):
        archivos[f"content/icons/{icono.name}"] = icono.read_bytes()

    sprite = archivos["content/icons/material-icons.svg"].decode("utf-8")
    for id_icono, nombre in ICONOS_PHOSPHOR.items():
        patron = re.compile(r'<path id="' + re.escape(id_icono) + r'" d="[^"]*"\s*/>')
        nuevo = f'<g id="{id_icono}" fill="currentColor" {AJUSTE_256_A_24}>{dibujo_phosphor(nombre)}</g>'
        sprite, n = patron.subn(lambda m: nuevo, sprite)
        if n != 1:
            sys.exit(f"No se aplicó nada: el icono {id_icono!r} aparece {n} veces en material-icons.svg. Revisar el parche.")
    archivos["content/icons/material-icons.svg"] = sprite.encode("utf-8")

    loc = json.loads(archivos["_locales/es/messages.json"].decode("utf-8"))
    loc["compose.reply_header_citation"] = CITA_ES
    # "para mí" como Gmail, en vez de "para Yo" (solo cambia cuando el destinatario es uno mismo; el remitente
    # sigue siendo "Yo", que usa otro texto).
    loc["message.meFromSomeoneToMe"]["message"] = "mí"
    archivos["_locales/es/messages.json"] = json.dumps(loc, ensure_ascii=False, indent=2).encode("utf-8")

    manifest = json.loads(archivos["manifest.json"].decode("utf-8"))
    partes = manifest["version"].split(".")
    if len(partes) >= 4:
        sys.exit(f"Versión inesperada {manifest['version']}: revisar el parche.")
    manifest["version"] += ".1"
    # El manifest dice "compatible hasta 160". La tienda lo amplía (hasta 162) solo para la versión
    # publicada (4.3.18); para 4.3.18.1 no hay datos de la tienda y Thunderbird lo desactivaba.
    # Sin el tope, queda activo también cuando Thunderbird se actualice.
    manifest["applications"]["gecko"].pop("strict_max_version", None)
    # Permiso "compose": lo necesitan getComposeDetails/setComposeDetails/addAttachment (botones A y adjuntar).
    if "compose" not in manifest["permissions"]:
        manifest["permissions"].append("compose")
    archivos["manifest.json"] = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")

    # Sin firma: la firma ya no coincidiría con los archivos cambiados.
    for nombre in [n for n in archivos if n.startswith("META-INF/")]:
        del archivos[nombre]

    archivos[MARCA] = (
        "Parchado por conversations/parchar.py del tema moderno para Thunderbird "
        "(cita oculta tras ••• en la respuesta rápida, adjuntos e iconos modernos).\n"
    ).encode("utf-8")
    return manifest["version"]


def main():
    if thunderbird_abierto():
        sys.exit("Thunderbird está abierto: ciérralo primero.")
    if not XPI.exists():
        sys.exit(f"No encontré el complemento instalado en {XPI}")

    instalado = leer_zip(XPI)
    ya_parchado = any(m in instalado for m in [MARCA, *MARCAS_VIEJAS])

    if len(sys.argv) > 1 and sys.argv[1] == "quitar":
        if not ya_parchado:
            sys.exit("El complemento instalado no está parchado; no hay nada que quitar.")
        shutil.copy2(ORIGINAL, XPI)
        print(f"Se volvió a poner el complemento original ({ORIGINAL.name}). Abre Thunderbird.")
        return

    if ya_parchado:
        if not ORIGINAL.exists():
            sys.exit(f"El instalado ya está parchado y falta la copia original en {ORIGINAL}.")
        fuente = leer_zip(ORIGINAL)
    else:
        ORIGINAL.parent.mkdir(exist_ok=True)
        shutil.copy2(XPI, ORIGINAL)  # copia del original, para poder deshacerlo
        fuente = instalado

    archivos = dict(fuente)
    version = parchar(archivos)
    escribir_zip(archivos, XPI)
    print(f"Listo: Conversations {version} parchado en {XPI}. Copia original en {ORIGINAL}. Abre Thunderbird.")


if __name__ == "__main__":
    main()
