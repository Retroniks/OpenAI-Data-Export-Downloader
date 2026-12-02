# Security and privacy

The downloader is intended for your own data exports. It runs in an ordinary signed-in Chrome tab and does not request or export browser cookies. The extension has `activeTab`, `scripting` and `nativeMessaging` permissions. The native host is restricted to the registered extension ID and receives structured archive metadata, not the signed URL. Data transfer is between the browser and ChatGPT; local files remain under your control.

The destination is configured outside Git; a random marker binds the browser's selected directory to the local host. The helper validates archive names and request structure. ZIP contents are verified but not extracted. CRC and SHA-256 detect local corruption; a self-generated checksum is not an independently authenticated server checksum.

Treat archives and partial files as sensitive personal data. Protect your Mac, archive volume and backups. Signed URLs, logs with personal file names, browser profiles, and exports should not be committed or shared. The project is experimental, not independently security audited. Use private contact or GitHub private vulnerability reporting if available; redact sensitive details before reporting issues.

## Deutsch

Der Downloader ist für eigene Exporte bestimmt. Anmeldung und Cookies bleiben in Chrome. Die Erweiterung verwendet `activeTab`, `scripting` und `nativeMessaging`. Der registrierte Native Host erhält strukturierte Archivmetadaten statt signierter Links. Die Zielkonfiguration liegt außerhalb von Git; ein Zufallsmarker bindet Browserordner und Host. Archive werden geprüft, nicht entpackt. Die lokal erzeugte SHA-256-Prüfsumme ist keine unabhängig authentifizierte Serverprüfsumme.

ZIPs, Teildateien, Reports und Browserprofile als vertrauliche Daten behandeln. Sicherheitsprobleme privat melden und sensible Details bereinigen. Eine unabhängige Sicherheitsprüfung steht aus.
