/*
 * Importante de Gmail
 *
 * Gmail guarda "Importante" como una etiqueta, que Thunderbird muestra como la carpeta
 * [Gmail]/Importantes. Las copias de la bandeja de entrada no dicen nada de eso, así que la
 * lista no puede mostrarlo. Este complemento busca qué correos de la bandeja de entrada están
 * también en Importantes (por su Message-ID) y les pone una etiqueta de Thunderbird amarilla,
 * "Importante", que la tarjeta del correo muestra junto a la estrella. Si Gmail deja de
 * considerarlo importante, la etiqueta se quita.
 *
 * Revisa al abrir Thunderbird, cuando llega correo, cuando cambia la carpeta Importantes y cada
 * 2 minutos.
 *
 * Con un clic en la marca (lo avisa experimento/implementation.js) se marca o desmarca en Gmail,
 * solo para correos de la bandeja de entrada:
 * - Marcar: copia el correo a la carpeta Importantes. En Gmail las carpetas son etiquetas, así que
 *   copiar a esa carpeta es ponerle la etiqueta "Importante".
 * - Desmarcar: borra la copia que está en Importantes. En Gmail, borrar de una carpeta que es una
 *   etiqueta solo le quita esa etiqueta; el correo sigue en la bandeja de entrada.
 *
 * Gmail guarda las etiquetas de Thunderbird como "palabras clave" IMAP ocultas: no aparecen como
 * etiquetas en la web de Gmail ni cambian nada allá.
 */

const CLAVE = "gmail_importante";
const NOMBRE = "Importante";
// Thunderbird no deja dos etiquetas con el mismo nombre y trae de fábrica una roja "Importante": mientras
// exista, la nuestra se llama así. Si se borra la roja (Ajustes → General → Etiquetas), se renombra sola.
const NOMBRE_ALTERNO = "Importante en Gmail";
const COLOR = "#F2B400";

// Nombre de la carpeta Importantes según el idioma de Gmail
const NOMBRES_IMPORTANTES = [
  "Importantes", "Important", "Importants", "Importante", "Importanti", "Wichtig", "Belangrijk",
];
const RUTA_GMAIL = /^\/\[(Gmail|Google Mail)\]\/[^/]+$/;

let enCurso = null;
let repetir = false;
let espera = null;

// Cambios hechos con clic que la carpeta Importantes todavía no refleja (Thunderbird tarda un poco
// en ver la copia nueva): Message-ID -> { debe, hasta }. Mientras tanto la revisión los respeta.
const pendientes = new Map();
const ESPERA_PENDIENTE = 5 * 60 * 1000;

async function asegurarEtiqueta() {
  const etiquetas = await messenger.messages.tags.list();
  const nuestra = etiquetas.find(e => e.key == CLAVE);
  const libre = !etiquetas.some(e => e.key != CLAVE && e.tag == NOMBRE);
  if (!nuestra) {
    await messenger.messages.tags.create(CLAVE, libre ? NOMBRE : NOMBRE_ALTERNO, COLOR);
  } else if (nuestra.tag == NOMBRE_ALTERNO && libre) {
    await messenger.messages.tags.update(CLAVE, { tag: NOMBRE });
  }
}

async function* mensajes(folderId) {
  let pagina = await messenger.messages.list(folderId);
  while (true) {
    yield* pagina.messages;
    if (!pagina.id) {
      return;
    }
    pagina = await messenger.messages.continueList(pagina.id);
  }
}

// Pares bandeja de entrada / Importantes de cada cuenta de Gmail
async function cuentasGmail() {
  const pares = [];
  for (const cuenta of await messenger.accounts.list(false)) {
    if (cuenta.type != "imap") {
      continue;
    }
    const carpetas = await messenger.folders.query({ accountId: cuenta.id });
    const entrada = carpetas.find(c => c.specialUse?.includes("inbox"));
    const importantes = carpetas.find(
      c => RUTA_GMAIL.test(c.path) && NOMBRES_IMPORTANTES.includes(c.name)
    );
    if (entrada && importantes) {
      pares.push({ entrada, importantes });
    }
  }
  return pares;
}

async function revisarCuenta({ entrada, importantes }) {
  const ids = new Set();
  for await (const m of mensajes(importantes.id)) {
    if (m.headerMessageId) {
      ids.add(m.headerMessageId);
    }
  }
  let cambios = 0;
  for await (const m of mensajes(entrada.id)) {
    const tiene = m.tags.includes(CLAVE);
    let debe = ids.has(m.headerMessageId);
    const pendiente = pendientes.get(m.headerMessageId);
    if (pendiente) {
      if (pendiente.debe == debe || Date.now() > pendiente.hasta) {
        pendientes.delete(m.headerMessageId);
      } else {
        debe = pendiente.debe;
      }
    }
    if (tiene != debe) {
      const tags = debe ? [...m.tags, CLAVE] : m.tags.filter(t => t != CLAVE);
      await messenger.messages.update(m.id, { tags });
      cambios++;
    }
  }
  return cambios;
}

async function revisar() {
  // Una revisión a la vez; si piden otra mientras tanto, se hace una más al terminar
  if (enCurso) {
    repetir = true;
    return enCurso;
  }
  enCurso = (async () => {
    try {
      do {
        repetir = false;
        await asegurarEtiqueta();
        for (const par of await cuentasGmail()) {
          const cambios = await revisarCuenta(par);
          if (cambios) {
            console.log(`Importante de Gmail: ${cambios} correos actualizados`);
          }
        }
      } while (repetir);
    } catch (e) {
      console.error("Importante de Gmail:", e);
    } finally {
      enCurso = null;
    }
  })();
  return enCurso;
}

// Agrupa avisos seguidos (llegan varios al sincronizar) en una sola revisión
function revisarPronto() {
  clearTimeout(espera);
  espera = setTimeout(revisar, 3000);
}

async function alClicEnLaMarca(id, importante) {
  try {
    const m = await messenger.messages.get(id);
    const par = (await cuentasGmail()).find(p => p.entrada.id == m.folder?.id);
    if (!par) {
      return;
    }
    pendientes.set(m.headerMessageId, { debe: !importante, hasta: Date.now() + ESPERA_PENDIENTE });
    if (importante) {
      await messenger.messages.update(id, { tags: m.tags.filter(t => t != CLAVE) });
      const copias = [];
      for await (const c of mensajes(par.importantes.id)) {
        if (c.headerMessageId == m.headerMessageId) {
          copias.push(c.id);
        }
      }
      if (copias.length) {
        await messenger.messages.delete(copias, { deletePermanently: true });
      }
    } else {
      await messenger.messages.update(id, { tags: [...new Set([...m.tags, CLAVE])] });
      await messenger.messages.copy([id], par.importantes.id);
    }
  } catch (e) {
    console.error("Importante de Gmail (clic):", e);
  }
}

messenger.marcaImportante.onClic.addListener(alClicEnLaMarca);
messenger.runtime.onStartup.addListener(revisarPronto);
messenger.runtime.onInstalled.addListener(revisarPronto);
messenger.messages.onNewMailReceived.addListener(revisarPronto);
messenger.folders.onFolderInfoChanged.addListener(carpeta => {
  if (RUTA_GMAIL.test(carpeta.path) && NOMBRES_IMPORTANTES.includes(carpeta.name)) {
    revisarPronto();
  }
});
messenger.alarms.create("revisar", { periodInMinutes: 2 });
messenger.alarms.onAlarm.addListener(revisar);
revisarPronto();
