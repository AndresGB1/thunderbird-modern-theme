/*
 * Parte con privilegios del complemento: la X para quitar un adjunto en la ventana de redactar.
 *
 * A cada tarjeta de adjunto de #attachmentBucket se le agrega al final un <span class="tm-quitar">,
 * que el tema (userChrome.css) dibuja como una X. Es un elemento de verdad (no un ::after) para poder
 * medir dónde está y aceptar solo los clics que caen sobre ella. Los hijos de la tarjeta no reciben clics
 * (pointer-events: none de Thunderbird), así que se escucha el clic en fase de captura en cada ventana
 * de redactar: si cae sobre la X (medida con su getBoundingClientRect), se detiene (no selecciona, no abre ni
 * arrastra el adjunto) y se quita con RemoveAttachments, la misma función que usa el menú "Quitar
 * adjunto" de Thunderbird.
 *
 * Mientras el puntero está sobre la X, la tarjeta lleva el atributo tm-sobre-x, para que el tema la
 * resalte.
 *
 * También oculta el correo en gris y cursiva que Thunderbird repite después del remitente (el nombre de
 * la cuenta, que casi siempre es el mismo correo). Está dentro del shadow DOM de #msgIdentity, adonde
 * no llega userChrome.css (probado con ::part(description): no aplica).
 */
"use strict";

var { ExtensionCommon } = ChromeUtils.importESModule("resource://gre/modules/ExtensionCommon.sys.mjs");
var { ExtensionSupport } = ChromeUtils.importESModule("resource:///modules/ExtensionSupport.sys.mjs");

const VENTANA = "chrome://messenger/content/messengercompose/messengercompose.xhtml";
const EVENTOS = ["mousedown", "click", "dblclick", "mousemove"];
// Margen alrededor de la X que también cuenta como clic en ella (la X mide 20px)
const HOLGURA = 4;

let nombre = null;
const ventanas = new Set();

// Si el evento cayó sobre la X de un adjunto, devuelve la ventana y la tarjeta. Solo cuenta si la X
// existe y se ve (tiene tamaño): sin X visible, un clic nunca quita el adjunto.
function enLaX(event) {
  const tarjeta = event.target?.closest?.("#attachmentBucket .attachmentItem");
  if (!tarjeta) {
    return null;
  }
  const win = tarjeta.ownerDocument.defaultView;
  const x = tarjeta.querySelector(":scope > .tm-quitar");
  const caja = x?.getBoundingClientRect();
  const dentro =
    !!caja &&
    caja.width > 0 &&
    win.getComputedStyle(x).visibility != "hidden" &&
    event.clientX >= caja.left - HOLGURA &&
    event.clientX <= caja.right + HOLGURA &&
    event.clientY >= caja.top - HOLGURA &&
    event.clientY <= caja.bottom + HOLGURA;
  return { win, tarjeta, dentro };
}

function alEvento(event) {
  const x = enLaX(event);
  if (event.type == "mousemove") {
    const doc = event.target?.ownerDocument;
    for (const otra of doc?.querySelectorAll?.("#attachmentBucket .attachmentItem[tm-sobre-x]") ?? []) {
      if (otra != x?.tarjeta || !x.dentro) {
        otra.removeAttribute("tm-sobre-x");
      }
    }
    if (x?.dentro) {
      x.tarjeta.setAttribute("tm-sobre-x", "true");
    }
    return;
  }
  if (!x?.dentro || event.button !== 0) {
    return;
  }
  event.stopPropagation();
  event.preventDefault();
  if (event.type == "click" && event.detail <= 1) {
    x.win.RemoveAttachments([x.tarjeta]);
  }
}

// Agrega la X a las tarjetas que no la tienen
function ponerX(lista) {
  for (const tarjeta of lista.querySelectorAll(".attachmentItem")) {
    if (tarjeta.querySelector(":scope > .tm-quitar")) {
      continue;
    }
    const x = tarjeta.ownerDocument.createElementNS("http://www.w3.org/1999/xhtml", "span");
    x.className = "tm-quitar";
    tarjeta.append(x);
  }
}

const observadores = new WeakMap();

function correoRepetido(win) {
  return win.document.getElementById("msgIdentity")?.shadowRoot?.getElementById("description");
}

function vigilarLista(win) {
  const lista = win.document.getElementById("attachmentBucket");
  if (!lista) {
    return;
  }
  ponerX(lista);
  const observador = new win.MutationObserver(() => ponerX(lista));
  observador.observe(lista, { childList: true });
  observadores.set(win, observador);
}

function escuchar(win, si) {
  for (const tipo of EVENTOS) {
    if (si) {
      win.addEventListener(tipo, alEvento, true);
    } else {
      win.removeEventListener(tipo, alEvento, true);
    }
  }
}

this.adjuntosGmail = class extends ExtensionCommon.ExtensionAPI {
  getAPI(context) {
    const { extension } = context;
    return {
      adjuntosGmail: {
        async activar() {
          if (nombre) {
            return;
          }
          nombre = `${extension.id}-quitar-adjunto`;
          ExtensionSupport.registerWindowListener(nombre, {
            chromeURLs: [VENTANA],
            onLoadWindow(win) {
              escuchar(win, true);
              vigilarLista(win);
              correoRepetido(win)?.style.setProperty("display", "none", "important");
              ventanas.add(win);
            },
            onUnloadWindow(win) {
              ventanas.delete(win);
            },
          });
        },
      },
    };
  }

  onShutdown(isAppShutdown) {
    if (!nombre) {
      return;
    }
    ExtensionSupport.unregisterWindowListener(nombre);
    nombre = null;
    if (isAppShutdown) {
      return;
    }
    for (const win of ventanas) {
      escuchar(win, false);
      observadores.get(win)?.disconnect();
      for (const x of win.document.querySelectorAll(".tm-quitar")) {
        x.remove();
      }
      for (const tarjeta of win.document.querySelectorAll("[tm-sobre-x]")) {
        tarjeta.removeAttribute("tm-sobre-x");
      }
      correoRepetido(win)?.style.removeProperty("display");
    }
    ventanas.clear();
  }
};
