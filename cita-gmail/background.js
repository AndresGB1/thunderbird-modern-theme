"use strict";

// Cita plegable en la ventana Escribir, como en Gmail.
//
// Todo lo que hay dentro del documento del editor se envía con el correo. Por eso el complemento no agrega
// nada al documento: el botón "•••" es un ::before de la línea "El … escribió:" y ocultar la cita es una
// hoja de estilo que este fondo pone y quita con tabs.insertCSS / tabs.removeCSS. Esas hojas quedan fuera
// del documento, así que el mensaje anterior se envía completo, se vea o no.

// La línea "El … escribió:" de la respuesta (no las de los mensajes citados dentro de la cita).
const PREFIJO = '.moz-cite-prefix:not(blockquote *):has(+ blockquote[type="cite"])';

// Siempre que hay cita: el botón "•••" encima de la línea "El … escribió:".
const BASE = `
${PREFIJO} {
  padding-top: 10px !important;
}
${PREFIJO}::before {
  content: "•••";
  display: block;
  width: max-content;
  margin: 0 0 8px;
  padding: 3px 7px;
  border-radius: 6px;
  /* Del color de la línea "El … escribió:", así se ve bien con el editor claro y con el oscuro */
  background-color: color-mix(in srgb, currentColor 20%, transparent);
  color: currentColor;
  font: 10px/1 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  letter-spacing: 1px;
  cursor: pointer;
  user-select: none;
}
${PREFIJO}:hover::before {
  background-color: color-mix(in srgb, currentColor 32%, transparent);
}
`;

// Cita plegada: solo queda el botón; la línea "El … escribió:" y el mensaje anterior se ocultan.
const PLEGADA = `
${PREFIJO} {
  font-size: 0 !important;
  line-height: 0 !important;
  user-select: none;
}
${PREFIJO} > * {
  display: none !important;
}
${PREFIJO} + blockquote[type="cite"] {
  display: none !important;
}
`;

browser.composeScripts.register({ js: [{ file: "cita.js" }] });

browser.runtime.onMessage.addListener((mensaje, quien) => {
  const tabId = quien?.tab?.id;
  const accion = mensaje?.citaGmail;
  if (tabId == null || !accion) {
    return undefined;
  }
  if (accion === "iniciar") {
    return browser.tabs
      .insertCSS(tabId, { code: BASE })
      .then(() => browser.tabs.insertCSS(tabId, { code: PLEGADA }));
  }
  if (accion === "plegar") {
    return browser.tabs.insertCSS(tabId, { code: PLEGADA });
  }
  if (accion === "desplegar") {
    return browser.tabs.removeCSS(tabId, { code: PLEGADA });
  }
  return undefined;
});
