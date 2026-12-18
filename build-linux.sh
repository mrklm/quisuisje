#!/bin/bash
# Construit les livrables Linux de Quisuisje dans releases/ :
#   - Quisuisje-<version>-Linux.tar.gz        : sources + installateur (toutes distributions)
#   - Quisuisje-<version>-x86_64.AppImage     : exécutable autonome (Python et Tk inclus)
# Usage : bash build-linux.sh
# Prérequis : python3 avec venv et tkinter (Debian/Ubuntu : sudo apt install python3-venv python3-tk).
# L'AppImage fonctionne sur les distributions dont la glibc est au moins celle de la machine de build.
set -euo pipefail
cd "$(dirname "$0")"

VERSION=$(sed -n 's/^VERSION = "\(.*\)"/\1/p' quisuisje.py)
[ -n "$VERSION" ] || { echo "Version introuvable dans quisuisje.py" >&2; exit 1; }
ARCH=$(uname -m)
[ "$ARCH" = x86_64 ] || { echo "Ce script vise x86_64 (machine : $ARCH)." >&2; exit 1; }
python3 -c "import tkinter" 2>/dev/null || { echo "Tkinter manque : sudo apt install python3-tk" >&2; exit 1; }
mkdir -p releases
echo "==> Quisuisje $VERSION — Python $(python3 -c 'import sys;print(sys.version.split()[0])'), glibc $(ldd --version | head -1 | awk '{print $NF}')"

# --- 1) Archive des sources
NOM="Quisuisje-$VERSION-Linux"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir "$TMP/$NOM"
cp -r quisuisje.py installer-linux.sh README.md LICENSE CHANGELOG.md assets "$TMP/$NOM/"
tar -C "$TMP" --owner=0 --group=0 -czf "releases/$NOM.tar.gz" "$NOM"
echo "==> Archive : releases/$NOM.tar.gz"

# --- 2) Exécutable PyInstaller (dossier)
VENV=.venv-build-linux
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
"$VENV/bin/python" -m pip install --quiet --upgrade pip
"$VENV/bin/python" -m pip install --quiet "pyinstaller==6.22.3"
rm -rf build dist Quisuisje.spec
"$VENV/bin/python" -m PyInstaller --clean --noconfirm --windowed --name Quisuisje \
    --add-data "assets:assets" quisuisje.py

# --- 3) AppDir
APPDIR="$TMP/Quisuisje.AppDir"
mkdir -p "$APPDIR/usr/lib"
cp -a dist/Quisuisje "$APPDIR/usr/lib/quisuisje"
cp assets/quisuisje.png "$APPDIR/quisuisje.png"
ln -s quisuisje.png "$APPDIR/.DirIcon"
cat > "$APPDIR/AppRun" <<'FIN'
#!/bin/sh
ICI="$(dirname "$(readlink -f "$0")")"
exec "$ICI/usr/lib/quisuisje/Quisuisje" "$@"
FIN
chmod +x "$APPDIR/AppRun"
cat > "$APPDIR/quisuisje.desktop" <<'FIN'
[Desktop Entry]
Type=Application
Name=Qui suis-je ?
Comment=Nom de cet ordinateur et adresse IP
Exec=Quisuisje
Icon=quisuisje
Terminal=false
Categories=Utility;
StartupWMClass=Quisuisje
FIN

# --- 4) appimagetool (téléchargé une fois dans .cache-build/)
OUTIL=.cache-build/appimagetool-x86_64.AppImage
if [ ! -x "$OUTIL" ]; then
    mkdir -p .cache-build
    curl -fsSL -o "$OUTIL" https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage
    chmod +x "$OUTIL"
fi
SORTIE="releases/Quisuisje-$VERSION-x86_64.AppImage"
rm -f "$SORTIE"
ARCH=x86_64 APPIMAGE_EXTRACT_AND_RUN=1 "$OUTIL" --no-appstream "$APPDIR" "$SORTIE" >"$TMP/appimagetool.log" 2>&1 \
    || { cat "$TMP/appimagetool.log" >&2; exit 1; }
chmod +x "$SORTIE"

# --- 5) Vérifications
echo "==> Vérifications"
"$SORTIE" --texte | head -3
( cd releases && sha256sum "$NOM.tar.gz" "Quisuisje-$VERSION-x86_64.AppImage" > "Quisuisje-$VERSION-Linux.sha256" )
ls -lh "releases/$NOM.tar.gz" "$SORTIE" | awk '{print "==> " $5 "  " $NF}'
