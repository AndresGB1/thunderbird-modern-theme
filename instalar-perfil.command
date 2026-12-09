#!/bin/bash
# Deja en este Mac el Thunderbird que se empacó con llevar.sh, sin pasos a mano.
# llevar.sh lo mete en el .zip como "Instalar en este Mac.command", junto a la carpeta perfil/
# (y a icono/, si había un ícono propio). Se abre con doble clic después de descomprimir el .zip.
# También se puede correr desde la Terminal:  bash "Instalar en este Mac.command"
#
# Qué hace:
#   1. Si no hay Thunderbird en /Applications, baja la última versión oficial en español de mozilla.org
#      y la instala.
#   2. Copia el perfil a ~/Library/Thunderbird/Profiles/ y lo deja como el perfil que abre Thunderbird.
#      Escribe profiles.ini e installs.ini; los que hubiera quedan con copia (.antes-FECHA), y los
#      perfiles que ya existían siguen en la lista.
#   3. Si el .zip trae un ícono (icono/*.icns), se lo pone a Thunderbird (Dock, ⌘Tab y Finder).
#   4. Abre Thunderbird.
#
# Para pruebas: SIN_PAUSA=1 no espera Enter al final, ABRIR=0 no abre Thunderbird y APP=/otra/Thunderbird.app
# trabaja sobre otra copia de la app (con HOME=/otra/carpeta, el perfil va a otra parte).
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
ORIGEN="$AQUI/perfil"
APP="${APP:-/Applications/Thunderbird.app}"
TB="$HOME/Library/Thunderbird"
FECHA="$(date +%Y-%m-%d-%H%M%S)"
NOMBRE="llevado.default-release"
# Clave con la que Thunderbird reconoce su instalación de /Applications/Thunderbird.app.
# Sale de esa ruta, así que es la misma en cualquier Mac.
HASH="712DAF5A23ABECDC"

pausa() { [[ "${SIN_PAUSA:-0}" == "1" ]] || { echo; read -r -p "Presiona Enter para cerrar esta ventana." _ || true; }; }
trap pausa EXIT
falla() { echo; echo "ERROR: $*" >&2; exit 1; }

echo "== Thunderbird: instalar el perfil traído de otro computador"
[[ -f "$ORIGEN/prefs.js" ]] || falla "No encontré la carpeta 'perfil' junto a este archivo. Descomprime el .zip y abre este archivo desde la carpeta que sale."
if pgrep -f "$APP/Contents/MacOS/thunderbird" >/dev/null; then
  falla "Thunderbird está abierto. Ciérralo (⌘Q) y vuelve a abrir este archivo."
fi

# 1. Thunderbird
if [[ ! -d "$APP" ]]; then
  echo "== Bajando Thunderbird de mozilla.org…"
  TMP="$(mktemp -d)"
  curl -fL --progress-bar -o "$TMP/Thunderbird.dmg" \
    "https://download.mozilla.org/?product=thunderbird-latest-SSL&os=osx&lang=es-ES"
  hdiutil attach -nobrowse -quiet -mountpoint "$TMP/volumen" "$TMP/Thunderbird.dmg"
  ditto "$TMP/volumen/Thunderbird.app" "$APP" || { hdiutil detach -quiet "$TMP/volumen"; falla "No se pudo copiar Thunderbird a Aplicaciones."; }
  hdiutil detach -quiet "$TMP/volumen"
  rm -rf "$TMP"
  echo "   Instalado en $APP"
fi

# Un Thunderbird más viejo que el del perfil se niega a abrirlo
VERSION_APP="$(defaults read "$APP/Contents/Info.plist" CFBundleShortVersionString)"
VERSION_PERFIL="$(awk -F'[=_]' '/^LastVersion=/{print $2; exit}' "$ORIGEN/compatibility.ini" 2>/dev/null || true)"
if [[ -n "$VERSION_PERFIL" && "$(printf '%s\n%s\n' "$VERSION_APP" "$VERSION_PERFIL" | sort -V | head -1)" != "$VERSION_PERFIL" ]]; then
  falla "El Thunderbird de este Mac ($VERSION_APP) es más viejo que el del perfil ($VERSION_PERFIL). Actualízalo (menú Thunderbird → Acerca de Thunderbird) y vuelve a abrir este archivo."
fi

# 2. Perfil
echo "== Copiando el perfil…"
DESTINO="$TB/Profiles/$NOMBRE"
mkdir -p "$TB/Profiles"
[[ -e "$DESTINO" ]] && mv "$DESTINO" "$DESTINO.antes-$FECHA"
ditto "$ORIGEN" "$DESTINO"

for f in profiles.ini installs.ini; do
  [[ -f "$TB/$f" ]] && mv "$TB/$f" "$TB/$f.antes-$FECHA"
done
{
  printf '[General]\nStartWithLastProfile=1\nVersion=2\n\n'
  printf '[Install%s]\nDefault=Profiles/%s\nLocked=1\n\n' "$HASH" "$NOMBRE"
  printf '[Profile0]\nName=llevado\nIsRelative=1\nPath=Profiles/%s\nDefault=1\n\n' "$NOMBRE"
  # Los perfiles que ya había siguen en la lista (sin ser el predeterminado)
  if [[ -f "$TB/profiles.ini.antes-$FECHA" ]]; then
    awk -v propio="Profiles/$NOMBRE" -v hash="Install$HASH" '
      function volcar() {
        if (tipo == "perfil" && ruta != propio) printf "[Profile%d]\n%s\n", ++n, cuerpo
        else if (tipo == "install" && clave != hash) printf "[%s]\n%s\n", clave, cuerpo
      }
      /^\[/ {
        volcar(); cuerpo = ""; ruta = ""; clave = substr($0, 2, length($0) - 2)
        tipo = clave ~ /^Profile[0-9]+$/ ? "perfil" : (clave ~ /^Install/ ? "install" : "otro"); next
      }
      tipo == "perfil" && /^Default=1$/ { next }
      /^Path=/ { ruta = substr($0, 6) }
      NF { cuerpo = cuerpo $0 "\n" }
      END { volcar() }' "$TB/profiles.ini.antes-$FECHA"
  fi
} > "$TB/profiles.ini"
{
  printf '[%s]\nDefault=Profiles/%s\nLocked=1\n\n' "$HASH" "$NOMBRE"
  if [[ -f "$TB/installs.ini.antes-$FECHA" ]]; then
    awk -v propio="[$HASH]" '/^\[/ { sirve = ($0 != propio) } sirve' "$TB/installs.ini.antes-$FECHA"
  fi
} > "$TB/installs.ini"
echo "   Perfil listo en $DESTINO"

# 3. Ícono propio, si el .zip trae uno
ICONO="$(ls "$AQUI"/icono/*.icns 2>/dev/null | head -1 || true)"
if [[ -n "$ICONO" ]]; then
  echo "== Poniendo el ícono…"
  NOMBRE_ICNS="$(defaults read "$APP/Contents/Info.plist" CFBundleIconFile)"
  ICNS="$APP/Contents/Resources/${NOMBRE_ICNS%.icns}.icns"
  RESPALDO="$HOME/Library/Application Support/thunderbird-tema/thunderbird-original.icns"
  mkdir -p "$(dirname "$RESPALDO")"
  cmp -s "$ICNS" "$ICONO" || cp "$ICNS" "$RESPALDO"
  if cp "$ICONO" "$ICNS" 2>/dev/null; then
    rm -f "$APP/Icon"$'\r'
    xattr -d com.apple.FinderInfo "$APP" 2>/dev/null || true
    # Firma local que conserva los permisos de la de Mozilla; sin firmar de nuevo, macOS ve la app cambiada
    if codesign --force --sign - --preserve-metadata=entitlements,flags,runtime "$APP" 2>/dev/null &&
      codesign --verify --deep --strict "$APP" 2>/dev/null; then
      touch "$APP"
      /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$APP"
      rm -f "$(getconf DARWIN_USER_CACHE_DIR)com.apple.dock.iconcache"
      killall Dock 2>/dev/null || true
      echo "   Ícono puesto."
    else
      cp "$RESPALDO" "$ICNS"
      echo "   No se pudo firmar la app con el ícono nuevo: se dejó el original."
    fi
  else
    echo "   macOS no dejó cambiar el ícono. Para ponerlo: Ajustes del Sistema → Privacidad y seguridad →"
    echo "   Gestión de apps → activar Terminal, y volver a abrir este archivo."
  fi
fi

# 4. Abrir
if [[ "${ABRIR:-1}" == "1" ]]; then
  echo "== Abriendo Thunderbird…"
  open -a "$APP"
fi
echo
echo "Listo. Thunderbird abre con tu cuenta y empieza a bajar los correos. Si pide iniciar sesión con Google, hazlo una vez."
echo "Cuando todo esté bien, borra el .zip y la carpeta descomprimida: llevan tus contraseñas."
