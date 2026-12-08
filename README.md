# Tema moderno para Thunderbird

Un tema minimalista y redondeado para [Thunderbird](https://www.thunderbird.net), inspirado en el
estilo de los clientes de correo web modernos: lista de correos limpia, buscador en píldora,
etiquetas de colores, encabezados de mensaje más aireados, pestañas modernas y una ventana de
redacción sin cajas.

> *English:* A minimalist, rounded theme for Thunderbird (userChrome.css / userContent.css), plus an
> optional patch that modernizes the Thunderbird Conversations add-on (hidden quote in quick reply,
> compact attachments, attach/format buttons). Tested on Thunderbird 162 on macOS. Docs in Spanish.

No está afiliado a Mozilla, a MZLA (Thunderbird) ni a Google.

## Qué cambia

**Tema (`userChrome.css`, `userContent.css`)**
- Lista de mensajes, barra lateral y buscador con esquinas redondeadas y colores suaves.
- Botón "Nuevo mensaje" en píldora, carpetas con iconos grises y etiquetas de colores.
- Encabezado del mensaje con avatar redondo y más espacio.
- Citas de respuestas (Gmail, Outlook, Apple Mail) con una barra azul a la izquierda en vez de bloques pesados.
- Pestañas y barra de dirección de las pestañas web modernas.
- Ventana de redacción: "Enviar" azul en píldora, campos sin cajas, direcciones como píldoras y barra de formato gris redondeada.
- Sin la página de inicio de Thunderbird en el panel de lectura (queda en blanco si no hay un correo abierto).

**Parche opcional para Thunderbird Conversations (`conversations/`)**
- Respuesta rápida al estilo de los correos web: el mensaje anterior queda oculto tras un botón **•••** (no se borra por error) y se agrega solo al enviar.
- Botones **A** (formato) y **📎** (adjuntar) en la respuesta rápida: abren la respuesta completa de Thunderbird con lo que ya escribiste y los archivos puestos. También se pueden soltar archivos encima.
- Adjuntos como fichas compactas con iconos de colores según el tipo (PDF, Word, Excel, imágenes, Illustrator…).
- Más espacio dentro de cada mensaje, y el cuerpo de correos con tablas o imágenes ya no se ve cortado.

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
