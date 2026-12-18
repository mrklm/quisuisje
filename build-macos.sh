#!/usr/bin/env bash
# build-macos.sh — Quisuisje pour macOS : application autonome (Python inclus),
# universelle (Intel + Apple Silicon), compatible macOS 10.13 et plus.
#
# Prérequis (une fois) : Python 3.13 de python.org (installateur « macOS 64-bit
# universal2 »). Le Python de Homebrew ne convient pas : il vise la version de
# macOS du poste (l'application ne tournerait que sur des macOS aussi récents).
#
# Usage, à la racine du dépôt :  bash build-macos.sh
# Résultat : releases/Quisuisje-<version>-macOS-universal2.zip
set -euo pipefail
cd "$(dirname "$0")"

PY="${PYTHON:-/Library/Frameworks/Python.framework/Versions/3.13/bin/python3}"
VERSION=$(sed -n 's/^VERSION = "\(.*\)"/\1/p' quisuisje.py)
NOM="Quisuisje-${VERSION}-macOS-universal2"

[[ "$(uname)" == "Darwin" ]] || { echo "Erreur : à lancer sur un Mac." >&2; exit 1; }
[[ -x "$PY" ]] || { echo "Erreur : $PY introuvable. Installez Python 3.13 depuis python.org (universal2)." >&2; exit 1; }
PLATEFORME=$("$PY" -c 'import sysconfig; print(sysconfig.get_platform())')
case "$PLATEFORME" in
  *universal2*) ;;
  *) echo "Erreur : $PY n'est pas universel ($PLATEFORME). Utilisez le Python de python.org." >&2; exit 1 ;;
esac
echo "==> Quisuisje $VERSION — Python $("$PY" -c 'import sys; print(sys.version.split()[0])') ($PLATEFORME)"

# Environnement de build isolé
if [[ ! -x .venv-build-macos/bin/python ]]; then
  "$PY" -m venv .venv-build-macos
fi
.venv-build-macos/bin/python -m pip install --quiet --upgrade pip
.venv-build-macos/bin/python -m pip install --quiet "pyinstaller==6.22.3"

rm -rf build dist Quisuisje.spec
echo "==> PyInstaller"
.venv-build-macos/bin/python -m PyInstaller \
  --clean --noconfirm --windowed \
  --name Quisuisje \
  --target-arch universal2 \
  --osx-bundle-identifier fr.klm.quisuisje \
  --icon assets/quisuisje.icns \
  --add-data "assets:assets" \
  quisuisje.py

APP=dist/Quisuisje.app
[[ -d "$APP" ]] || { echo "Erreur : $APP introuvable après PyInstaller." >&2; exit 1; }
PLIST="$APP/Contents/Info.plist"
plutil -replace CFBundleShortVersionString -string "$VERSION" "$PLIST"
plutil -replace CFBundleVersion -string "$VERSION" "$PLIST"
plutil -replace CFBundleDisplayName -string "Qui suis-je ?" "$PLIST"
# Signature ad hoc (après modification de Info.plist), nécessaire sur Apple Silicon.
codesign --force --deep --sign - "$APP"

echo "==> Vérifications"
lipo -archs "$APP/Contents/MacOS/Quisuisje"
"$APP/Contents/MacOS/Quisuisje" --texte | head -3

mkdir -p releases
rm -f "releases/${NOM}.zip"
ditto -c -k --keepParent "$APP" "releases/${NOM}.zip"
echo "==> Terminé : releases/${NOM}.zip ($(du -h "releases/${NOM}.zip" | cut -f1))"
