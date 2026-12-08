/*
 * Parte con privilegios del complemento: escucha los clics en la marca de importante que el tema
 * dibuja a la izquierda de cada tarjeta (un ::after de la columna .read-status-column) y se los
 * pasa a background.js con el id del correo. El clic no llega a la lista, así que no selecciona
 * ni abre el correo.
 *
 * La lista de correos (about:3pane) es un documento dentro de la ventana; sus eventos pasan
 * primero por window.windowRoot de la ventana, que es donde se escuchan.
 */
"use strict";

var { ExtensionCommon } = ChromeUtils.importESModule("resource://gre/modules/ExtensionCommon.sys.mjs");
var { ExtensionSupport } = ChromeUtils.importESModule("resource:///modules/ExtensionSupport.sys.mjs");

const VENTANA = "chrome://messenger/content/messenger.xhtml";
const CLAVE = "gmail_importante";
const EVENTOS = ["mousedown", "click", "dblclick"];
// Ancho de la zona de la marca, al final de la columna (la marca mide 15px)
const ZONA = 22;

let contador = 0;

// Si el evento cayó sobre la marca, devuelve la ventana de la lista y la fila
function enLaMarca(event) {
  const columna = event.target?.closest?.(".read-status-column");
  if (!columna || event.button !== 0) {
    return null;
  }
  const win = columna.ownerDocument.defaultView;
  const fila = columna.closest("tr");
  if (!fila || !win.gDBView || !columna.closest('[rows="thread-card"]')) {
    return null;
  }
  const caja = columna.getBoundingClientRect();
  const rtl = win.getComputedStyle(columna).direction == "rtl";
  const dentro = rtl ? event.clientX <= caja.left + ZONA : event.clientX >= caja.right - ZONA;
  return dentro ? { win, fila } : null;
}

this.marcaImportante = class extends ExtensionCommon.ExtensionAPI {
  getAPI(context) {
    const { extension } = context;
    return {
      marcaImportante: {
        onClic: new ExtensionCommon.EventManager({
          context,
          name: "marcaImportante.onClic",
          register(fire) {
            const nombre = `${extension.id}-marca-${++contador}`;
            const ventanas = new Set();

            function alEvento(event) {
              const marca = enLaMarca(event);
              if (!marca) {
                return;
              }
              event.stopPropagation();
              event.preventDefault();
              if (event.type != "click" || event.detail > 1) {
                return;
              }
              const hdr = marca.win.gDBView.getMsgHdrAt(marca.fila.index);
              const mensaje = hdr && extension.messageManager.convert(hdr);
              if (!mensaje) {
                return;
              }
              const claves = (hdr.getStringProperty("keywords") || "").split(" ");
              fire.async(mensaje.id, claves.includes(CLAVE));
            }

            ExtensionSupport.registerWindowListener(nombre, {
              chromeURLs: [VENTANA],
              onLoadWindow(win) {
                for (const tipo of EVENTOS) {
                  win.windowRoot.addEventListener(tipo, alEvento, true);
                }
                ventanas.add(win);
              },
              onUnloadWindow(win) {
                ventanas.delete(win);
              },
            });

            return () => {
              ExtensionSupport.unregisterWindowListener(nombre);
              for (const win of ventanas) {
                for (const tipo of EVENTOS) {
                  win.windowRoot?.removeEventListener(tipo, alEvento, true);
                }
              }
              ventanas.clear();
            };
          },
        }).api(),
      },
    };
  }
};
