#!/usr/bin/env bash
# Builds both languages into ./_site (English at the root, Turkish under /tr/).
set -euo pipefail
cd "$(dirname "$0")"
QUARTO=${QUARTO:-quarto}
python3 scripts/medium_import.py "${MEDIUM_FEED:-}"
(cd en && "$QUARTO" render --quiet)
(cd tr && "$QUARTO" render --quiet)
rm -rf _site && cp -r en/_site _site && cp -r tr/_site _site/tr
touch _site/.nojekyll
echo "Site built in _site/"
