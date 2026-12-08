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

# zip guarda el contenido de los enlaces simbólicos (userChrome.css, userContent.css), no el enlace.
( cd "$PERFIL" && zip -r -q "$DESTINO" . \
    -x "ImapMail/*" "News/*" "cache2/*" "startupCache/*" "crashes/*" "minidumps/*" \
       "datareporting/*" "saved-telemetry-pings/*" "shader-cache/*" "security_state/*" \
       "lock" ".parentlock" "parent.lock" "global-messages-db.sqlite" "*.bak" "*.bak-*" )

echo "Listo: $DESTINO ($(du -h "$DESTINO" | cut -f1))"
echo
echo "En el otro computador:"
echo "  1. Instala Thunderbird, ábrelo y cierra el asistente de cuenta sin crear nada."
echo "  2. Descomprime el .zip en una carpeta fija (por ejemplo Documentos/Thunderbird-perfil)."
echo "  3. En Thunderbird: Ayuda > Información para solucionar problemas > about:profiles >"
echo "     Crear un perfil nuevo > Elegir carpeta… (la del paso 2) > Finalizar."
echo "  4. En ese perfil: Establecer como perfil predeterminado > Reiniciar normalmente."
echo "  5. Borra el .zip."
