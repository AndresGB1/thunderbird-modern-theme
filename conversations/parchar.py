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
  4. Barra de arriba de la conversación como la de Gmail: asunto grande sin negrita y botones (abrir aparte,
     leído/no leído, plegar, spam, archivar, eliminar) con iconos de contorno grises en círculos. Los iconos
     rellenos del complemento se cambian por los "Material Symbols Rounded" de Google (los de Gmail,
     Apache 2.0); el de correo no deseado pasa de una llama a la señal de spam de Gmail.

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
    # --- Alto del cuerpo: se vuelve a medir un poco después de cargar ---
    # Conversations mide el alto del correo una sola vez al cargar; en correos con tablas o
    # imágenes incrustadas que terminan de acomodarse después, el cuerpo se veía cortado.
    (
        "content/stub.bundle.js",
        """    // TODO: Handle BIDI

    this.adjustHeight();
""",
        """    // TODO: Handle BIDI

    this.adjustHeight();
    // [tema-moderno] Volver a medir cuando el contenido termina de acomodarse.
    for (let espera of [300, 1000, 2500]) {
      setTimeout(() => {
        if (this.iframe?.contentDocument?.documentElement) {
          this.adjustHeight();
        }
      }, espera);
    }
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
]

# CSS que se agrega al final de los archivos del complemento (gana por ir después).
CSS = {
    "content/components/message/attachments.css": AQUI / "css/attachments.css",
    "content/components/compose/composeWidget.css": AQUI / "css/composeWidget.css",
    "content/components/compose/composeFields.css": AQUI / "css/composeFields.css",
    "content/quickreply.css": AQUI / "css/quickreply.css",
    "content/conversation.css": AQUI / "css/conversation.css",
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

# Iconos de la barra de arriba de la conversación: los rellenos del complemento se cambian por
# "Material Symbols Rounded" de Google (los de Gmail; github.com/google/material-design-icons,
# Apache 2.0), versión de 20 px. Vienen en una cuadrícula de 960 (viewBox "0 -960 960 960"); el
# transform los lleva a la de 24 del archivo de iconos. Se cambia el dibujo dentro del mismo id de
# content/icons/material-icons.svg, así el código del complemento no cambia.
AJUSTE_960_A_24 = "translate(0 24) scale(0.025)"
ICONOS_CONTORNO = {
    # Abrir en otra pestaña (open_in_new)
    "open_in_new": "M216-144q-29.7 0-50.85-21.15Q144-186.3 144-216v-528q0-29.7 21.15-50.85Q186.3-816 216-816h228q15.3 0 25.65 10.29Q480-795.42 480-780.21t-10.35 25.71Q459.3-744 444-744H216v528h528v-228q0-15.3 10.29-25.65Q764.58-480 779.79-480t25.71 10.35Q816-459.3 816-444v228q0 29.7-21.15 50.85Q773.7-144 744-144H216Zm528-549L412-361q-11 11-25 10.5T362-362q-11-11-11-25.5t11-25.5l331-331h-81q-15.3 0-25.65-10.29Q576-764.58 576-779.79t10.35-25.71Q596.7-816 612-816h168q15.3 0 25.65 10.35Q816-795.3 816-780v168q0 15.3-10.29 25.65Q795.42-576 780.21-576t-25.71-10.35Q744-596.7 744-612v-81Z",
    # Leído / no leído: sobre con punto (mark_email_unread)
    "new": "M168-192q-29.7 0-50.85-21.16Q96-234.32 96-264.04v-432.24Q96-726 117.15-747T168-768h348q14.45 0 24.22 10Q550-748 551-734q1 16-9.64 27T515-696H168v432h624v-253.6q0-15.4 10.29-25.9 10.29-10.5 25.5-10.5t25.71 10.42q10.5 10.43 10.5 25.84v253.82Q864-234 842.85-213T792-192H168Zm0-504v432-432Zm312 179 123-71q16-9 29.5-3.5T653-574q7 12 4.5 26.5T639-524l-140 81q-8 5-18.5 5t-18.5-5L168-611v-85l312 179Zm264-107q-50 0-85-35t-35-85q0-50 35-85t85-35q50 0 85 35t35 85q0 50-35 85t-85 35Z",
    # Plegar (expand_less)
    "expand_less": "M480-525 316-361q-11 11-25.5 11T265-361q-11-11-11-25.5t11.34-25.84L455-602q5.4-5 11.7-7.5 6.3-2.5 13.5-2.5t13.5 2.5Q500-607 505-602l189.66 189.66Q706-401 706-387t-11 25q-11 11-25.5 11T644-362L480-525Z",
    # Desplegar (expand_more)
    "expand_more": "M479.8-348q-7.2 0-13.5-2.5T455-358L265.34-547.66Q254-559 254.5-573.5T266-599q11-11 25.5-11t25.5 11l163 164 164-164q11-11 25.5-10.5T695-598q11 11 11 25.5t-11.34 25.78L505-358q-5.4 5-11.7 7.5-6.3 2.5-13.5 2.5Z",
    # Correo no deseado: la señal de spam de Gmail en vez de la llama (report)
    "whatshot": "M479.79-300q15.21 0 25.71-10.29t10.5-25.5q0-15.21-10.29-25.71t-25.5-10.5q-15.21 0-25.71 10.29t-10.5 25.5q0 15.21 10.29 25.71t25.5 10.5Zm0-132q15.21 0 25.71-10.35T516-468v-168q0-15.3-10.29-25.65Q495.42-672 480.21-672t-25.71 10.35Q444-651.3 444-636v168q0 15.3 10.29 25.65Q464.58-432 479.79-432ZM371-144q-14.22 0-27.11-5Q331-154 320-165L165-321q-10.04-10.17-15.52-23.59Q144-358 144-372v-217q0-14.22 5-27.11Q154-629 165-640l155-155q11-11 23.89-16t27.11-5h218q14.22 0 27.11 5Q629-806 640-795l155 155q11 11 16 23.89t5 27.11v218q0 14.22-5 27.11Q806-331 795-320L639-165q-10.17 10.04-23.59 15.52Q602-144 588-144H371Zm0-72h218l155-155v-218L588-744H371L216-589v218l155 155Zm109-264Z",
    # Archivar (archive)
    "archive": "M480.21-564q-15.21 0-25.71 10.27T444-528.29V-414l-32-32q-11-11-25.5-11T361-446q-11 11-11 25.5t11 25.5l94.14 94.14Q466-290 480.18-290T505-301l94-94q11-11 11-25.5T599-446q-11-11-25.5-11T548-446l-32 32v-114.29q0-15.17-10.29-25.44Q495.42-564 480.21-564ZM216-624v408h528v-408H216Zm0 480q-29.7 0-50.85-21.15Q144-186.3 144-216v-474q0-14 5.25-27T165-741l54-54q11-11 23.94-16 12.94-5 27.06-5h420q14.12 0 27.06 5T741-795l54 54q10.5 11 15.75 24t5.25 27v474q0 29.7-21.15 50.85Q773.7-144 744-144H216Zm6-552h516l-48-48H270l-48 48Zm258 276Z",
    # Eliminar (delete)
    "delete": "M312-144q-29.7 0-50.85-21.15Q240-186.3 240-216v-480h-12q-15.3 0-25.65-10.29Q192-716.58 192-731.79t10.35-25.71Q212.7-768 228-768h156v-12q0-15.3 10.35-25.65Q404.7-816 420-816h120q15.3 0 25.65 10.35Q576-795.3 576-780v12h156q15.3 0 25.65 10.29Q768-747.42 768-732.21t-10.35 25.71Q747.3-696 732-696h-12v479.57Q720-186 698.85-165T648-144H312Zm336-552H312v480h336v-480ZM419.79-288q15.21 0 25.71-10.35T456-324v-264q0-15.3-10.29-25.65Q435.42-624 420.21-624t-25.71 10.35Q384-603.3 384-588v264q0 15.3 10.29 25.65Q404.58-288 419.79-288Zm120 0q15.21 0 25.71-10.35T576-324v-264q0-15.3-10.29-25.65Q555.42-624 540.21-624t-25.71 10.35Q504-603.3 504-588v264q0 15.3 10.29 25.65Q524.58-288 539.79-288ZM312-696v480-480Z",
    # Modo oscuro del mensaje (solo con el Mac en modo oscuro) (invert_colors)
    "invert_colors": "M480-144q-125 0-212.5-86.5T180-440q0-60 22.5-112.5T264-645l178-180q8-8 17.5-12t20.5-4q11 0 20.5 4t17.5 12l179 181q38 40 60.5 92T780-440q0 123-87.5 209.5T480-144Zm0-72v-545L315-594q-31 32-47 71t-16 83q0 93 66.5 158.5T480-216Z",
}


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
    for id_icono, trazado in ICONOS_CONTORNO.items():
        patron = re.compile(r'<path id="' + re.escape(id_icono) + r'" d="[^"]*"')
        nuevo_trazado = f'<path id="{id_icono}" transform="{AJUSTE_960_A_24}" d="{trazado}"'
        sprite, n = patron.subn(lambda m: nuevo_trazado, sprite)
        if n != 1:
            sys.exit(f"No se aplicó nada: el icono {id_icono!r} aparece {n} veces en material-icons.svg. Revisar el parche.")
    archivos["content/icons/material-icons.svg"] = sprite.encode("utf-8")

    loc = json.loads(archivos["_locales/es/messages.json"].decode("utf-8"))
    loc["compose.reply_header_citation"] = CITA_ES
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
