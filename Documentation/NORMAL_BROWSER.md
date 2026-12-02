# Normal browser validation / Reguläre Browsersitzung

Uses the signed-in, ordinary Chrome session with explicit user interaction. Three bounded ranges are compared to an already verified local ZIP; SHA-256 is checked with visible progress. Does not download another full archive or automate human verification.

Verwendet den regulären angemeldeten Chrome-Tab mit ausdrücklicher Nutzerinteraktion. Drei begrenzte Range-Stichproben werden mit einem vorhandenen geprüften ZIP verglichen; SHA-256 wird mit Live-Anzeige geprüft. Kein erneuter Komplettdownload. Menschliche Verifizierung bleibt manuell.

Run `python3 Source/normal_browser_probe.py ARCHIVE SHA256`. The link must be the direct signed export URL. Keep the link and generated browser script private. This validates samples, not every remote byte. Full resumable normal-browser download is a subsequent development step.

## 0.3.3 / Result handoff
The runner reads a valid export URL from the clipboard or accepts a hidden terminal paste. After the user starts the probe in normal Chrome, the result is copied automatically where permitted. The terminal waits for the matching nonce; unrelated clipboard contents are ignored. Enter while waiting regenerates the same script. If browser clipboard permission fails, use the result button or select and copy the displayed JSON.

Der Runner übernimmt die passende URL aus der Zwischenablage oder per verdeckter Eingabe. Nach Start der Browserprobe wartet das Terminal automatisch auf das Ergebnis mit passender Prüf-ID. Enter stellt das Skript erneut bereit. Bei fehlender Clipboard-Berechtigung Ergebnis kopieren.
