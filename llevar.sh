#!/bin/bash
# Guarda tu Thunderbird en un .zip para pasarlo a otro computador (Mac, Windows o Linux) tal cual:
# cuenta, contraseñas, ajustes, el tema, los colores de las carpetas, la distribución de paneles y
# los complementos (también Conversations parchado).
#
# No incluye la copia local de los correos de IMAP (carpeta ImapMail, que puede pesar gigas):
# en el otro computador se vuelven a descargar solos del servidor. Los correos de "Carpetas locales"
# sí van incluidos.
#
# Uso (con Thunderbird CERRADO):
#   ./llevar.sh                 -> deja el .zip en Documentos
#   ./llevar.sh /otra/carpeta   -> lo deja en esa carpeta
#
# El .zip lleva la carpeta perfil/ y el instalador "Instalar en este Mac.command" (instalar-perfil.command).
# En otro Mac basta descomprimirlo y abrir el instalador con doble clic: instala Thunderbird si falta,
# copia el perfil y lo deja elegido. Si existe un ícono propio en privado/icono/*.icns, también va en el
# .zip (icono/) y el instalador se lo pone a Thunderbird. En Windows o Linux el perfil se elige a mano
# (ver README).
#
# OJO: el .zip lleva tus contraseñas y el acceso a tu correo. No lo compartas ni lo subas a ningún lado
# público; bórralo cuando ya esté en el otro computador.
set -euo pipefail

if [[ "$(uname)" == "Darwin" ]]; then
  TB="$HOME/Library/Thunderbird"
else
  TB="$HOME/.thunderbird"
fi

if [[ -n "${TB_PERFIL:-}" ]]; then
  PERFIL="$TB_PERFIL"
else
  REL=$(awk -F= '/^\[Install/{f=1;next} /^\[/{f=0} f&&$1=="Default"{print $2; exit}' "$TB/profiles.ini")
  PERFIL="$TB/$REL"
fi
[[ -d "$PERFIL" ]] || { echo "No encontré el perfil: $PERFIL"; exit 1; }

if pgrep -ix thunderbird >/dev/null 2>&1; then
  echo "Thunderbird está abierto: ciérralo primero (si no, la copia puede quedar dañada)."
  exit 1
fi

DESTINO_DIR="${1:-$HOME/Documents}"
mkdir -p "$DESTINO_DIR"
DESTINO="$DESTINO_DIR/Thunderbird-perfil-$(date +%Y-%m-%d).zip"
rm -f "$DESTINO"

# Se arma en una carpeta temporal: perfil/ es un enlace al perfil (zip guarda lo que hay detrás de los
# enlaces, también los de userChrome.css y userContent.css), más el instalador y el ícono.
RAIZ="$(cd "$(dirname "$0")" && pwd)"
ARMADO="$(mktemp -d)"
trap 'rm -rf "$ARMADO"' EXIT
ln -s "$PERFIL" "$ARMADO/perfil"
cp "$RAIZ/instalar-perfil.command" "$ARMADO/Instalar en este Mac.command"
chmod +x "$ARMADO/Instalar en este Mac.command"
ICONO="$(ls "$RAIZ"/privado/icono/*.icns 2>/dev/null | head -1 || true)"
if [[ -n "$ICONO" ]]; then
  mkdir "$ARMADO/icono"
  cp "$ICONO" "$ARMADO/icono/"
fi
( cd "$ARMADO" && zip -r -q "$DESTINO" . \
    -x "perfil/ImapMail/*" "perfil/News/*" "perfil/cache2/*" "perfil/startupCache/*" "perfil/crashes/*" \
       "perfil/minidumps/*" "perfil/datareporting/*" "perfil/saved-telemetry-pings/*" "perfil/shader-cache/*" \
       "perfil/security_state/*" "perfil/lock" "perfil/.parentlock" "perfil/parent.lock" \
       "perfil/global-messages-db.sqlite" "*.bak" "*.bak-*" )

echo "Listo: $DESTINO ($(du -h "$DESTINO" | cut -f1))"
echo
echo "En otro Mac:"
echo "  1. Copia el .zip (mejor por USB o cable) y descomprímelo con doble clic."
echo "  2. En la carpeta que sale, doble clic en \"Instalar en este Mac.command\"."
echo "     Si macOS no deja abrirlo, en la Terminal: bash \"<arrastra aquí el archivo>\""
echo "  3. Cuando Thunderbird abra bien, borra el .zip y la carpeta (llevan tus contraseñas)."
echo
echo "En Windows o Linux: instala Thunderbird y en about:profiles crea un perfil con"
echo "\"Elegir carpeta…\" apuntando a la carpeta perfil/ del .zip (ver README)."
