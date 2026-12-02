#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -B Source/install_chrome_integration.py "$@"
printf '\nChrome: chrome://extensions → Entwicklermodus → Entpackte Erweiterung laden\nOrdner: %s/ChromeExtension\n' "$PWD"
/usr/bin/open -a 'Google Chrome' 'chrome://extensions/'
