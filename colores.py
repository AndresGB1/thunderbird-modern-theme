#!/usr/bin/env python3
"""Pone colores a las carpetas/etiquetas de Thunderbird (como las etiquetas de Gmail).

Thunderbird guarda el color de cada carpeta en <perfil>/folderTree.json, en
"colors": {URI de la carpeta: "#rrggbb"} (mail/modules/FolderTreeProperties.sys.mjs).
Es lo mismo que hacer clic derecho → Propiedades → color del icono, carpeta por carpeta.

Los colores se leen de colores.json (copia colores.ejemplo.json y edítalo):
  - "cuenta": el comienzo de la dirección de las carpetas de tu cuenta. Para IMAP es
    imap://<usuario, con @ escrito %40>@<servidor>/ (ej. imap://ana%40gmail.com@imap.gmail.com/).
  - "colores": nombre de la carpeta (subcarpetas con "/") → color.

IMPORTANTE: ejecutar con Thunderbird CERRADO (si está abierto, sobrescribe el archivo).
Uso:  python3 colores.py [archivo.json]
El perfil se busca solo (profiles.ini); también se puede indicar con TB_PERFIL=/ruta/al/perfil.
"""
import configparser
import json
import os
import pathlib
import shutil
import subprocess
import sys

AQUI = pathlib.Path(__file__).resolve().parent


def carpeta_thunderbird():
    casa = pathlib.Path.home()
    if sys.platform == "darwin":
        return casa / "Library/Thunderbird"
    if sys.platform.startswith("win"):
        return pathlib.Path(os.environ["APPDATA"]) / "Thunderbird"
    return casa / ".thunderbird"


def perfil_por_defecto():
    if os.environ.get("TB_PERFIL"):
        return pathlib.Path(os.environ["TB_PERFIL"]).expanduser()
    base = carpeta_thunderbird()
    ini = configparser.ConfigParser()
    ini.read(base / "profiles.ini", encoding="utf-8")
    for seccion in ini.sections():
        if seccion.startswith("Install") and ini[seccion].get("Default"):
            return base / ini[seccion]["Default"]
    for seccion in ini.sections():
        if ini[seccion].get("Default") == "1" and ini[seccion].get("Path"):
            ruta = ini[seccion]["Path"]
            return base / ruta if ini[seccion].get("IsRelative", "1") == "1" else pathlib.Path(ruta)
    sys.exit(f"No encontré el perfil de Thunderbird en {base}/profiles.ini (se puede indicar con TB_PERFIL=...)")


def main():
    config = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "colores.json"
    if not config.exists():
        sys.exit(f"Falta {config.name}: copia colores.ejemplo.json como colores.json y edítalo.")
    datos_config = json.loads(config.read_text(encoding="utf-8"))
    cuenta = datos_config["cuenta"].rstrip("/") + "/"
    colores_nuevos = datos_config["colores"]

    if shutil.which("pgrep") and subprocess.run(
        ["pgrep", "-ix", "thunderbird"], capture_output=True
    ).returncode == 0:
        sys.exit("Thunderbird está abierto: ciérralo primero.")

    archivo = perfil_por_defecto() / "folderTree.json"
    datos = json.loads(archivo.read_text(encoding="utf-8")) if archivo.exists() else {}
    if archivo.exists():
        shutil.copy(archivo, archivo.with_suffix(".json.bak"))  # copia de seguridad

    colores = datos.setdefault("colors", {})
    for carpeta, color in colores_nuevos.items():
        colores[cuenta + carpeta] = color

    archivo.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    print(f"{len(colores_nuevos)} colores guardados en {archivo} (copia en folderTree.json.bak)")


if __name__ == "__main__":
    main()
