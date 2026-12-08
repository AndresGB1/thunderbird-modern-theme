#!/bin/bash
# Instala el tema en el perfil de Thunderbird (Mac o Linux).
# Uso:  ./instalar.sh            -> instala (enlaza userChrome.css/userContent.css y copia user.js)
#       ./instalar.sh quitar     -> deshace la instalación
# Después hay que reiniciar Thunderbird.
# El perfil se busca solo (profiles.ini); también se puede indicar con TB_PERFIL=/ruta/al/perfil.
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
if [[ "$(uname)" == "Darwin" ]]; then
  TB="$HOME/Library/Thunderbird"
else
  TB="$HOME/.thunderbird"
fi

if [[ -n "${TB_PERFIL:-}" ]]; then
  PERFIL="$TB_PERFIL"
else
  # Perfil por defecto de la instalación (sección [Install...] de profiles.ini)
  REL=$(awk -F= '/^\[Install/{f=1;next} /^\[/{f=0} f&&$1=="Default"{print $2; exit}' "$TB/profiles.ini")
  PERFIL="$TB/$REL"
fi
[[ -d "$PERFIL" ]] || { echo "No encontré el perfil: $PERFIL"; exit 1; }

if [[ "${1:-}" == "quitar" ]]; then
  rm -f "$PERFIL/chrome/userChrome.css" "$PERFIL/chrome/userContent.css"
  rm -f "$PERFIL/user.js"
  echo "Tema quitado de $PERFIL. Reinicia Thunderbird."
  echo "(Las preferencias de user.js quedan guardadas; se pueden cambiar en Ajustes > Editor de configuración.)"
  exit 0
fi

mkdir -p "$PERFIL/chrome"
# Enlace simbólico: al editar userChrome.css aquí, basta con reiniciar Thunderbird.
ln -sf "$DIR/userChrome.css" "$PERFIL/chrome/userChrome.css"
ln -sf "$DIR/userContent.css" "$PERFIL/chrome/userContent.css"
cp "$DIR/user.js" "$PERFIL/user.js"
echo "Tema instalado en $PERFIL. Reinicia Thunderbird."
