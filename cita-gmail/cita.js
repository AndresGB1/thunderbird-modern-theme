"use strict";

// Corre dentro del editor de la ventana Escribir (ver background.js). No cambia el documento: solo le pide al
// fondo que ponga o quite el estilo, y cuida que el cursor no quede escondido dentro de la cita plegada.

(() => {
  if (window.citaGmailListo) {
    return;
  }
  window.citaGmailListo = true;

  const PREFIJO = '.moz-cite-prefix:not(blockquote *):has(+ blockquote[type="cite"])';
  // El botón "•••" ocupa la esquina de arriba a la izquierda de la línea "El … escribió:"
  // (10 px de margen + 16 px de alto, unos 36 px de ancho).
  const BOTON_ALTO = 30;
  const BOTON_ANCHO = 48;

  // null: no hay cita; true: plegada; false: a la vista.
  let plegada = null;

  const prefijo = () => document.body?.querySelector(PREFIJO) ?? null;

  const pedir = accion =>
    browser.runtime.sendMessage({ citaGmail: accion }).catch(() => {});

  function revisar() {
    if (plegada !== null || !prefijo()) {
      return false;
    }
    plegada = true;
    pedir("iniciar");
    return true;
  }

  function cambiar(plegar) {
    if (plegada === null || plegada === plegar) {
      return;
    }
    plegada = plegar;
    pedir(plegar ? "plegar" : "desplegar");
  }

  // La cita llega cuando Thunderbird termina de armar la respuesta: puede ser antes o después de este script.
  if (!revisar()) {
    const observador = new MutationObserver(() => {
      if (revisar()) {
        observador.disconnect();
      }
    });
    observador.observe(document.documentElement, { childList: true, subtree: true });
    setTimeout(() => observador.disconnect(), 15000);
  }

  // Clic en el "•••": mostrar u ocultar, sin mover el cursor.
  window.addEventListener(
    "mousedown",
    evento => {
      if (plegada === null || evento.button !== 0) {
        return;
      }
      const p = prefijo();
      if (!p || !(evento.target instanceof Node) || !p.contains(evento.target)) {
        return;
      }
      const caja = p.getBoundingClientRect();
      if (
        evento.clientY - caja.top > BOTON_ALTO ||
        evento.clientX - caja.left > BOTON_ANCHO
      ) {
        return;
      }
      evento.preventDefault();
      evento.stopPropagation();
      cambiar(!plegada);
    },
    true
  );

  // Con la cita plegada, el cursor no debe quedar dentro de lo oculto (al bajar con las flechas o al hacer
  // clic en el espacio vacío de abajo): se lleva al final de lo que uno escribió, o al principio de lo que
  // sigue a la cita si la respuesta va debajo.
  document.addEventListener("selectionchange", () => {
    if (plegada !== true) {
      return;
    }
    const p = prefijo();
    const seleccion = document.getSelection();
    if (!p || !seleccion || !seleccion.rangeCount || !seleccion.isCollapsed) {
      return;
    }
    const cita = p.nextElementSibling;
    const nodo = seleccion.anchorNode;
    if (!nodo || !(p.contains(nodo) || cita.contains(nodo))) {
      return;
    }
    const rango = document.createRange();
    if (p.previousSibling) {
      let ultimo = p.previousSibling;
      while (ultimo.lastChild) {
        ultimo = ultimo.lastChild;
      }
      if (ultimo.nodeType === Node.TEXT_NODE) {
        rango.setStart(ultimo, ultimo.length);
      } else if (ultimo.nodeName === "BR") {
        rango.setStartBefore(ultimo);
      } else {
        rango.setStartAfter(ultimo);
      }
    } else if (cita.nextSibling) {
      rango.setStart(cita.nextSibling, 0);
    } else {
      cambiar(false);
      return;
    }
    rango.collapse(true);
    seleccion.removeAllRanges();
    seleccion.addRange(rango);
  });
})();
