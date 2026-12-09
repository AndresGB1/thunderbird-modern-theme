"use strict";

// La X para quitar adjuntos en la ventana de redactar (ver experimento/implementation.js).
browser.adjuntosGmail?.activar().catch(console.error);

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

// La ventana Escribir como la tarjeta de "Mensaje nuevo" de Gmail: al abrirse se pone abajo a la derecha,
// encima de la ventana principal (pegada a su borde de abajo, a 16px del de la derecha). Si ya hay otras
// ventanas Escribir abiertas, la nueva va a la izquierda de ellas, como las tarjetas de Gmail.
// Sigue siendo una ventana aparte (Thunderbird no deja redactar dentro de la principal): se puede mover o
// agrandar como cualquier otra. 740px es el ancho mínimo en que cabe la barra de formato de Thunderbird.
const TARJETA = { ancho: 740, alto: 640, margen: 16, separacion: 12 };

async function ubicarComoTarjeta(ventana) {
  if (ventana.type !== "messageCompose") {
    return;
  }
  // Se filtra a mano: windows.getLastFocused({ windowTypes: ["normal"] }) devolvía la misma ventana Escribir
  // (recién enfocada) en vez de la principal.
  const todas = await browser.windows.getAll();
  const principales = todas.filter(v => v.type === "normal" && v.state !== "minimized" && v.left != null);
  const principal = principales.find(v => v.focused) || principales[0];
  if (!principal) {
    return;
  }
  const otras = todas.filter(v => v.type === "messageCompose" && v.id !== ventana.id).length;
  const width = Math.min(TARJETA.ancho, principal.width - 2 * TARJETA.margen);
  const height = Math.min(TARJETA.alto, principal.height - 40);
  const derecha = principal.left + principal.width - TARJETA.margen;
  const left = Math.max(
    principal.left + TARJETA.margen,
    derecha - width - otras * (width + TARJETA.separacion)
  );
  const top = principal.top + principal.height - height;
  const ubicar = () => browser.windows.update(ventana.id, { left, top, width, height });
  await ubicar();
  // Thunderbird recupera el tamaño y la posición guardados de la última ventana Escribir mientras la abre:
  // se vuelve a ubicar un momento después por si eso pasó después de la primera vez.
  setTimeout(() => ubicar().catch(() => {}), 400);
}

browser.windows.onCreated.addListener(ventana => {
  ubicarComoTarjeta(ventana).catch(console.error);
});
