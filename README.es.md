# Tema moderno para Thunderbird

Un tema minimalista y redondeado para [Thunderbird](https://www.thunderbird.net), inspirado en el
estilo de los clientes de correo web modernos: lista de correos limpia, buscador en píldora,
etiquetas de colores, encabezados de mensaje más aireados, pestañas modernas y una ventana de
redacción sin cajas.

*[Read in English](README.md)*

No está afiliado a Mozilla, a MZLA (Thunderbird) ni a Google.

![Thunderbird en macOS con el tema: bandeja agrupada por fecha y una conversación con adjuntos](capturas/mac.jpg)

| Respuesta rápida con botones de formato y adjuntar | Ventana de redacción como tarjeta, al estilo Gmail |
| --- | --- |
| ![Respuesta rápida](capturas/2-respuesta-rapida.jpg) | ![Ventana de redacción como tarjeta sobre la ventana principal](capturas/3-ventana-de-redaccion.jpg) |

*Las capturas usan un perfil de demostración con nombres y correos inventados
([`demo/crear_perfil_demo.py`](demo/crear_perfil_demo.py)).*

## Qué cambia

**Tema (`userChrome.css`, `userContent.css`)**
- Lista de mensajes, barra lateral y buscador con esquinas redondeadas y colores suaves. La lista y el mensaje
  abierto forman una sola tarjeta blanca con las esquinas de arriba redondeadas, separada de la barra lateral.
- Buscador de arriba al estilo macOS: lupa a la izquierda, gris neutro, el color de acento del sistema al hacer clic y
  el atajo ⌘K como una fichita.
- Botones de filtro rápido y barra de la izquierda (Correo, Contactos, Calendario, Tareas, Chat, Ajustes) con iconos de dos
  tonos y de colores ([Phosphor](https://phosphoricons.com), duotone), y sin las rayitas grises de activado (tampoco
  en el botón "Filtro rápido" de la lista).
- Botón "Nuevo mensaje" en píldora, carpetas con iconos grises y etiquetas de colores.
- Estrella a la izquierda de cada correo, junto a una marca de importante como la de Gmail (solo el contorno;
  amarilla cuando el complemento de más abajo encuentra que el correo es importante, y con clic para marcarlo o
  desmarcarlo).
- Encabezado del mensaje con avatar redondo y más espacio.
- En cada fila de la lista, el asunto alineado con el remitente (Thunderbird lo empieza unos píxeles más a la derecha).
- Consejo, como en la captura: ocultar la barra de estado de abajo con *Ver → Barras de herramientas → Barra de
  estado*, y usar tarjetas de dos líneas (botón de opciones de visualización de la lista, *Vista de tarjetas*).
- Grupos por fecha en la lista ("HOY", "AYER", "LOS ÚLTIMOS 7 DÍAS"…) como subtítulos pequeños, si activas la
  vista agrupada de Thunderbird: *Ver → Ordenar por → Agrupados por orden* (y *Ver → Conversaciones → Expandir
  todas las conversaciones* para abrir los grupos). En esa vista cada correo va en su propia fila, sin juntar
  las respuestas de una conversación; *Ver → Ordenar por → Anidado* lo devuelve como estaba.
- Citas de respuestas (Gmail, Outlook, Apple Mail) con una barra azul a la izquierda en vez de bloques pesados.
- Pestañas y barra de dirección de las pestañas web modernas.
- Ventana de redacción como la tarjeta "Mensaje nuevo" de Gmail: franja del título gris azulada, campos sin cajas con
  una línea gris fina que cruza toda la fila (las palabras a la izquierda y "Cc Cco" a la derecha de la fila "Para") y
  direcciones como píldoras. Las herramientas van abajo, como en Gmail: la barra de formato gris redondeada debajo
  del texto, y debajo de ella "Enviar" azul en píldora con "Adjuntar" al lado. El botón "Cifrar" se oculta (sin una
  clave OpenPGP solo muestra un candado tachado; si cifras tus correos, borra esa regla de `userChrome.css`).
  Al responder un correo de texto plano, el mensaje anterior sale con la letra normal y no con letra de máquina de
  escribir. Los adjuntos de la ventana de redacción salen como tarjetas redondeadas (con una **X** para quitar cada
  uno, si está el complemento de redactar de abajo) y "1 adjunto · 36 kB" en gris, sin la píldora azul.
- Sin la página de inicio de Thunderbird en el panel de lectura (queda en blanco si no hay un correo abierto).

**Parche opcional para Thunderbird Conversations (`conversations/`)**
- Respuesta rápida al estilo de los correos web: el mensaje anterior queda oculto tras un botón **•••** (no se borra por error) y se agrega solo al enviar.
- Botones **A** (formato) y **📎** (adjuntar) en la respuesta rápida: abren la respuesta completa de Thunderbird con lo que ya escribiste y los archivos puestos. También se pueden soltar archivos encima.
- Adjuntos como fichas compactas con iconos de colores según el tipo (PDF, Word, Excel, imágenes, Illustrator…).
- Más espacio dentro de cada mensaje, y cada correo sale de una vez con su alto completo: ya no se ve cortado con
  una barra por dentro ni crece por pedazos mientras carga (también las facturas cuyo HTML pide alto 100 %).
- Barra de arriba de la conversación en dos filas, como Gmail: arriba los botones (archivar, no deseado, eliminar,
  leído/no leído, plegar) y debajo el asunto grande con las etiquetas de la conversación al lado y los botones
  imprimir y abrir aparte a la derecha. Los mismos iconos de colores de Phosphor en botones circulares; el de correo
  no deseado es una señal de alerta en vez de una llama.
- Los correos más anchos que el panel (facturas, boletines) se achican para que quepan, en vez de quedar cortados
  a la derecha.
- Correo abierto al estilo de los correos web, sin recuadro alrededor (el panel de lectura ya es una tarjeta):
  remitente y dirección en la primera línea y "para mí" (solo nombres, sin direcciones) en la segunda, los correos
  de texto plano con la letra normal en vez de la de máquina de escribir, el texto alineado con los adjuntos y sin el
  espacio en blanco debajo de los correos cortos.
- Etiquetas como fichas pequeñas junto al asunto, como en Gmail (se cambian desde la lista); la etiqueta
  "Importante" de Gmail lleva la flecha amarilla de Gmail.
- Correos cerrados del hilo como filas compactas al estilo de los correos web: avatar pequeño, nombre, el comienzo del
  texto y la fecha, sin etiquetas ni dirección de correo, cada uno en su tarjeta y más pegados entre sí.
- Botones del correo abierto (responder, responder a todos, reenviar, detalles, más y el clip) con los mismos iconos
  de colores de Phosphor, en botones circulares.
- Abajo de la conversación, botones "Responder", "Responder a todos" y "Reenviar" en píldora como en Gmail, sin los
  iconos pequeños de encima que hacían lo mismo, y el asunto largo de arriba en máximo dos líneas (completo al pasar
  el mouse). Ya no están los enlaces "Reenviar esta conversación – Imprimir esta conversación" del final: imprimir es
  el botón de la impresora de arriba.

**Complemento opcional: marca de importante de Gmail (`importante-gmail/`)**
- La marca de importante junto a la estrella se pone amarilla en los correos de la bandeja de entrada que Gmail
  tiene como importantes, actualizada cada pocos minutos.
- Con un clic en la marca se marca o desmarca el correo como importante en Gmail.

**Complemento opcional: redactar como en Gmail (`cita-gmail/`)**
- La ventana de redacción se abre como la tarjeta de Gmail: abajo a la derecha de la ventana principal, encima de
  ella (sigue siendo una ventana aparte que se puede mover o agrandar; Thunderbird no deja redactar dentro de la
  ventana principal).
- Al responder en la ventana de redacción completa, el mensaje anterior queda oculto tras un botón **•••**, como en
  Gmail. Con un clic se muestra o se oculta. Se envía completo igual.
- Cada adjunto de la ventana de redacción lleva una **X** para quitarlo.
- El remitente sale una sola vez: sin el nombre de la cuenta repetido en gris y cursiva al lado.

## Requisitos

- Thunderbird 161 o 162 (probado en 162 en macOS). Una versión muy distinta puede cambiar la interfaz y algún detalle dejaría de verse.
- macOS o Linux para los scripts. En Windows se puede instalar a mano (ver abajo).
- Python 3 solo para los pasos opcionales (colores de carpetas y parche de Conversations).

## Instalación

1. Descarga este repositorio (botón **Code → Download ZIP**, o `git clone`).
2. En una terminal, dentro de la carpeta:

   ```bash
   ./instalar.sh
   ```

3. Cierra y vuelve a abrir Thunderbird.

El script busca solo tu perfil de Thunderbird. Si tienes varios, indica cuál:
`TB_PERFIL=/ruta/al/perfil ./instalar.sh`.

**Instalación manual (o en Windows):** en Thunderbird, abre *Ayuda → Información para solucionar
problemas → Carpeta de perfil*. Dentro, crea una carpeta `chrome` y copia ahí `userChrome.css` y
`userContent.css`; copia `user.js` en la carpeta del perfil. Reinicia Thunderbird.

### Colores de carpetas (opcional)

1. Copia `colores.ejemplo.json` como `colores.json` y pon tu cuenta y tus carpetas con sus colores.
2. Cierra Thunderbird y ejecuta `python3 colores.py`.

### Parche de Thunderbird Conversations (opcional)

1. Instala [Thunderbird Conversations](https://addons.thunderbird.net/thunderbird/addon/gmail-conversation-view/) desde la tienda de complementos.
2. Cierra Thunderbird y ejecuta:

   ```bash
   python3 conversations/parchar.py
   ```

3. Abre Thunderbird. Si la vista de conversación no aparece, ciérralo y ábrelo una vez más.

El script guarda una copia del complemento original en `conversations/original/` y modifica la
copia instalada en tu perfil: le quita el límite de versión máxima (para que funcione en
Thunderbird 162) y le agrega el permiso `compose` (para los botones **A** y **📎**). Thunderbird
acepta complementos sin firma, así que la copia modificada funciona.

- Para volver al original: `python3 conversations/parchar.py quitar` (con Thunderbird cerrado).
- Si Conversations se actualiza solo desde la tienda, el parche se pierde: vuelve a ejecutar
  `parchar.py`.
- Está hecho para Conversations 4.3.18. Si una versión nueva cambia el código, el script avisa y no
  modifica nada.

### Marca de importante de Gmail (opcional)

El "Importante" de Gmail es una etiqueta que Thunderbird muestra como la carpeta `[Gmail]/Importantes`, así que la
lista de la bandeja de entrada no sabe cuáles son importantes. Este complemento pequeño revisa qué correos de la
bandeja de entrada están también en esa carpeta (por su Message-ID) y les pone una etiqueta de Thunderbird,
*Importante*, que el tema muestra poniendo amarilla la marca junto a la estrella. Si Gmail deja de
considerarlo importante, la etiqueta se quita. Revisa al abrir Thunderbird, cuando llega correo, cuando cambia la
carpeta Importantes y cada 2 minutos.

Un clic en la marca de un correo de la bandeja de entrada lo marca como importante en Gmail copiándolo a la carpeta
Importantes (en Gmail las carpetas son etiquetas, así que eso le pone la etiqueta). Otro clic borra esa copia, lo
que en Gmail solo quita la etiqueta: el correo sigue en la bandeja de entrada. Para recibir el clic, el complemento
trae un pequeño *experimento* (`experimento/`, código con privilegios), por eso Thunderbird dice que tiene acceso
completo.

```bash
cd importante-gmail && zip -X ../importante-gmail.xpi manifest.json background.js experimento/*
```

Después, en Thunderbird: *Herramientas → Complementos y temas → ⚙ → Instalar complemento desde archivo…* y elegir
`importante-gmail.xpi`.

- Gmail guarda las etiquetas de Thunderbird como palabras clave IMAP ocultas: no aparecen como etiquetas en la web
  de Gmail.
- Thunderbird trae de fábrica una etiqueta roja *Importante* y no deja tener dos con el mismo nombre. Mientras exista,
  la del complemento se llama *Importante en Gmail*. Para que quede solo *Importante*, borra la roja en *Ajustes →
  General → Etiquetas*; el complemento renombra la suya en la siguiente revisión.
- La carpeta se busca por su nombre en el idioma de Gmail (Importantes, Important, Wichtig…) dentro de `[Gmail]` o
  `[Google Mail]`.

### Redactar como en Gmail (opcional)

Al abrirse una ventana de redacción (mensaje nuevo, respuesta o reenvío), el complemento la pone abajo a la derecha
de la ventana principal, pegada a su borde de abajo y a 16px del de la derecha, de 740×640 (el tamaño más angosto en
que cabe la barra de formato de Thunderbird). Si ya hay otras ventanas de redacción abiertas, la nueva va a la
izquierda de ellas, como las tarjetas de Gmail.

La respuesta rápida de Conversations ya esconde el mensaje anterior tras **•••**; este complemento pequeño hace lo
mismo en la ventana de redacción completa de Thunderbird (*Responder* desde la barra, o la respuesta abierta en su
propia ventana). Todo lo que hay dentro del editor se envía, así que el complemento no le agrega nada al correo: el
botón **•••** se dibuja con CSS sobre la línea "El … escribió:", y ocultar la cita es una hoja de estilo que el
complemento pone y quita por fuera del documento. El mensaje anterior se envía siempre completo, se haya abierto o
no. Con la cita plegada, el cursor no puede quedar dentro de lo oculto (con las flechas o con un clic abajo vuelve
al final de lo que escribiste).

```bash
cd cita-gmail && zip -X ../cita-gmail.xpi manifest.json background.js cita.js experimento/*
```

Después, en Thunderbird: *Herramientas → Complementos y temas → ⚙ → Instalar complemento desde archivo…* y elegir
`cita-gmail.xpi`. Thunderbird pide permiso para leer y modificar los mensajes mientras los redactas: es lo que
necesita para plegar la cita. También dice que tiene acceso completo: la **X** de los adjuntos necesita un
experimento (un script pequeño con privilegios, `experimento/`), porque los complementos normales no pueden poner
botones en la ventana de redacción. Solo le agrega la X a cada tarjeta de adjunto y, al hacerle clic, quita ese
adjunto con la misma función de Thunderbird que "Quitar adjunto".

- Solo pliega respuestas escritas en HTML (lo normal). Las de texto plano y los reenvíos quedan como están.

## Llevar tu configuración a otro computador

Lo más sencillo es copiar el perfil completo de Thunderbird: así llegan la cuenta, las
contraseñas, los ajustes, el tema, los colores de las carpetas, los paneles y los complementos
(también Conversations parchado). No hace falta volver a instalar nada de este repositorio.

**En el computador de siempre** (con Thunderbird cerrado):

```bash
./llevar.sh
```

Deja en Documentos un archivo `Thunderbird-perfil-AAAA-MM-DD.zip`, con el perfil en una carpeta
`perfil/` y un instalador para Mac. No incluye la copia local de los correos IMAP (pesa mucho y se
vuelve a descargar sola del servidor), así que suele quedar pequeño.

> El .zip lleva tus contraseñas y el acceso a tu correo: pásalo por una memoria USB o una carpeta
> privada, no lo compartas, y bórralo cuando termines.

**En otro Mac:** descomprime el .zip (doble clic) y, en la carpeta que sale, haz doble clic en
**Instalar en este Mac.command**. No hace falta nada más:

- si Thunderbird no está instalado, baja la última versión de mozilla.org y lo instala;
- copia el perfil a `~/Library/Thunderbird` y lo deja como el que abre Thunderbird (los
  `profiles.ini` e `installs.ini` que hubiera quedan respaldados como `.antes-FECHA`);
- si el .zip trae un ícono propio para la app (`icono/*.icns`, ver `llevar.sh`), se lo pone;
- abre Thunderbird.

Si macOS no deja abrir el instalador (pasa cuando el .zip llegó por AirDrop o descarga), córrelo
desde la Terminal: `bash "Instalar en este Mac.command"`.

**En Windows o Linux:**

1. Instala Thunderbird, ábrelo y cierra el asistente de cuenta sin crear nada.
2. Descomprime el .zip y deja su carpeta `perfil` en un lugar que no vayas a mover (por ejemplo
   `Documentos/Thunderbird-perfil`).
3. En Thunderbird: *Ayuda → Información para solucionar problemas*, y en esa página abre
   **about:profiles** (enlace "Perfiles").
4. **Crear un perfil nuevo → Siguiente →** ponle un nombre, pulsa **Elegir carpeta…**, escoge la
   carpeta del paso 2 y **Finalizar**.
5. En el perfil nuevo pulsa **Establecer como perfil predeterminado** y luego **Reiniciar normalmente…**

En los dos casos Thunderbird abre con todo igual y empieza a bajar los correos. Si te pide la
contraseña o iniciar sesión con Google, hazlo una vez. Después borra el .zip y la carpeta
descomprimida.

En Windows, para *crear* el .zip sin el script: *Ayuda → Información para solucionar problemas →
Carpeta de perfil → Abrir carpeta*, cierra Thunderbird y comprime esa carpeta (puedes dejar fuera
`ImapMail` y `cache2`).

## Quitar el tema

```bash
./instalar.sh quitar
```

Y reinicia Thunderbird. Para personalizar algo, edita `userChrome.css` (todo está comentado en
español) y reinicia Thunderbird.

## Licencia

- El tema, los scripts y los iconos: [MIT](LICENSE).
- La carpeta `conversations/` modifica Thunderbird Conversations, que se distribuye bajo la
  [Mozilla Public License 2.0](https://mozilla.org/MPL/2.0/); ese parche se ofrece bajo la misma
  licencia (ver `conversations/LICENSE`).
- Los iconos de `iconos-phosphor/` son de [Phosphor](https://phosphoricons.com) (licencia MIT); ver
  `iconos-phosphor/LICENSE`.
