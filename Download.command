#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
REPORTDIR="$(cd .. && pwd -P)/Archive/Reports"
mkdir -p "$REPORTDIR"
REPORT="$REPORTDIR/OPENAI_EXPORT_DOWNLOAD_$(date +%Y%m%d-%H%M%S)_$$_REPORT.txt"
trap '/usr/bin/open "$REPORTDIR" >/dev/null 2>&1 || true' EXIT
printf '\033]0;OpenAI Data Export Downloader\007'
( set -o noclobber; : > "$REPORT" )
tag_report() {
  python3 - "$REPORT" "$1" <<'PYTAG'
import plistlib, subprocess, sys
p,c=sys.argv[1:]; n={'Purple':3,'Red':6,'Green':2}[c]; key='com.apple.metadata:_kMDItemUserTags'
b=plistlib.dumps([f'{c}\n{n}'],fmt=plistlib.FMT_BINARY)
subprocess.run(['/usr/bin/xattr','-wx',key,b.hex(),p],check=True)
assert plistlib.loads(bytes.fromhex(subprocess.check_output(['/usr/bin/xattr','-px',key,p],text=True)))==[f'{c}\n{n}']
PYTAG
}
tag_report Purple
set +e
python3 -u Source/normal_browser_download.py < /dev/tty 2>&1 | tee -a "$REPORT"
status=$?
set -e
if [[ "$status" == 0 ]]; then tag_report Green; else tag_report Red; fi
printf 'EXIT=%s\n' "$status" | tee -a "$REPORT"
exit "$status"
