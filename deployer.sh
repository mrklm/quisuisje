#!/bin/bash
# Installe Quisuisje à distance sur un Mac ou un Linux, par SSH (connexion par clé).
# Usage : bash deployer.sh <alias-ssh> [surnom affiché, par défaut l'alias]
set -euo pipefail
HOTE="$1"
SURNOM="${2:-$1}"
SRC="$(cd "$(dirname "$0")" && pwd)"
TMP=$(ssh -o BatchMode=yes "$HOTE" 'mktemp -d /tmp/quisuisje.XXXXXX')
tar -C "$SRC" -cf - quisuisje.py installer-linux.sh installer-mac.sh assets \
  | ssh -o BatchMode=yes "$HOTE" "tar -C '$TMP' -xf -"
ssh -o BatchMode=yes "$HOTE" "cd '$TMP' && if [ \"\$(uname)\" = Darwin ]; then bash installer-mac.sh '$SURNOM'; else bash installer-linux.sh '$SURNOM'; fi; rm -rf '$TMP'"
