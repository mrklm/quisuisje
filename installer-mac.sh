#!/bin/bash
# Installe Quisuisje.app dans /Applications (macOS, compte administrateur).
# Usage : bash installer-mac.sh [surnom affiché]
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
APP=/Applications/Quisuisje.app
VERSION=$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$SRC/quisuisje.py")
rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
cp "$SRC/quisuisje.py" "$SRC/assets/quisuisje-fenetre.gif" "$SRC/assets/quisuisje.png" "$SRC/assets/quisuisje.icns" "$APP/Contents/Resources/"
if [ -n "${1:-}" ]; then printf '%s\n' "$1" > "$APP/Contents/Resources/surnom.txt"; fi
cat > "$APP/Contents/MacOS/quisuisje" <<'FIN'
#!/bin/bash
# Choisit un Python avec Tkinter : python.org ou Homebrew d'abord, sinon celui d'Apple.
ICI="$(cd "$(dirname "$0")/../Resources" && pwd)"
for PY in /usr/local/bin/python3 /Library/Frameworks/Python.framework/Versions/Current/bin/python3 /opt/homebrew/bin/python3 /usr/bin/python3; do
  if [ -x "$PY" ] && "$PY" -c 'import tkinter' 2>/dev/null; then
    export TK_SILENCE_DEPRECATION=1
    exec "$PY" "$ICI/quisuisje.py"
  fi
done
osascript -e 'display alert "Qui suis-je ?" message "Python avec Tkinter est introuvable sur ce Mac."'
FIN
chmod 755 "$APP/Contents/MacOS/quisuisje"
cat > "$APP/Contents/Info.plist" <<FIN
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>Quisuisje</string>
  <key>CFBundleDisplayName</key><string>Qui suis-je ?</string>
  <key>CFBundleIdentifier</key><string>fr.klm.quisuisje</string>
  <key>CFBundleVersion</key><string>$VERSION</string>
  <key>CFBundleShortVersionString</key><string>$VERSION</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleExecutable</key><string>quisuisje</string>
  <key>CFBundleIconFile</key><string>quisuisje</string>
  <key>NSHighResolutionCapable</key><true/>
</dict></plist>
FIN
xattr -cr "$APP" 2>/dev/null || true
touch "$APP"
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$APP" 2>/dev/null || true
echo "Quisuisje $VERSION installé : $APP"
