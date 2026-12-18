#!/bin/bash
# Installe Quisuisje pour l'utilisateur courant (Linux).
# Usage : bash installer-linux.sh [surnom affiché]
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.local/share/quisuisje"
mkdir -p "$DEST" "$HOME/.local/share/applications"
cp "$SRC/quisuisje.py" "$SRC/assets/quisuisje.png" "$SRC/assets/quisuisje-fenetre.gif" "$DEST/"
if [ -n "${1:-}" ]; then printf '%s\n' "$1" > "$DEST/surnom.txt"; fi
cat > "$HOME/.local/share/applications/quisuisje.desktop" <<FIN
[Desktop Entry]
Type=Application
Name=Qui suis-je ?
Comment=Nom de cet ordinateur et adresse IP
Exec=/usr/bin/python3 $DEST/quisuisje.py
Icon=$DEST/quisuisje.png
Terminal=false
Categories=Utility;
StartupWMClass=Quisuisje
FIN
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
python3 -c 'import tkinter' 2>/dev/null || echo "Attention : Tkinter manque (Debian/Ubuntu : sudo apt install python3-tk ; Fedora : sudo dnf install python3-tkinter)."
echo "Quisuisje installé dans $DEST"
