# Troubleshooting / Fehlerbehebung

[Deutsch](#deutsch) · [Installation](CHROME_INTEGRATION.md)

| Symptom | Action |
| --- | --- |
| ZIP lacks end-of-central-directory | The ordinary transfer may be incomplete. Use the range downloader with a valid link. |
| HTTP 307, 401, 403, 404 or HTML | Check the account, link validity and normal Chrome sign-in. Complete any normal interactive verification. |
| HTTP 200 instead of 206, missing strong ETag | Server did not supply the required range/identity response. Stop and retain existing parts. |
| Unsupported redirect | Use the direct signed ChatGPT export URL. External tracking routes are not supported. |
| Native host unavailable | Run the installer; check Python path, Chrome extension ID and registration. Reload the extension. |
| Registration conflict | The installer preserves different existing files. Inspect the project's host manifest/wrapper; back them up before deliberately replacing them after a repo or interpreter move. |
| WRONG_DESTINATION | Select exactly the configured directory printed by the installer. |
| FILESYSTEM_HARDLINK_UNAVAILABLE | Use an existing local directory on a hard-link-capable filesystem (e.g. APFS). |
| INSUFFICIENT_FREE_SPACE | Free space or configure a larger volume; budget about twice the archive size. |
| DESTINATION_EXISTS | Preserve the existing ZIP/sidecar. Use the existing-archive sample check or a new export. |
| Identity changed | Keep old parts separate; do not merge different exports. |
| Native finalization failed | Preserve the parts and any verified final file. Inspect the local report before retrying. |

Never include signed links, cookies, personal archive content, or unredacted logs in public issues.

## Deutsch

| Fehler | Maßnahme |
| --- | --- |
| ZIP-Endverzeichnis fehlt | Gewöhnlicher Download vermutlich unvollständig. Range-Downloader verwenden. |
| HTTP 307/401/403/404 oder HTML | Anmeldung, Konto und Gültigkeit des Links prüfen. Reguläre interaktive Verifizierung abschließen. |
| HTTP 200 statt 206 / kein starker ETag | Server liefert keine gültige Range-/Identitätsantwort. Teile aufbewahren. |
| Weiterleitung nicht unterstützt | Direkten signierten ChatGPT-Link verwenden. |
| Native Host nicht erreichbar | Installer, Python-Pfad, Erweiterungs-ID und Registrierung kontrollieren; Erweiterung neu laden. |
| Registrierungskonflikt | Bestehende Dateien werden geschützt. Nach Umzug von Repo/Python Manifest und Wrapper prüfen, sichern und nur gezielt ersetzen. |
| WRONG_DESTINATION | Exakt den konfigurierten Ordner wählen. |
| FILESYSTEM_HARDLINK_UNAVAILABLE | Lokalen Ordner auf Dateisystem mit Hardlinks verwenden, z. B. APFS. |
| INSUFFICIENT_FREE_SPACE | Speicher freigeben oder größeres Volume konfigurieren. |
| DESTINATION_EXISTS | ZIP/Prüfsumme erhalten; vorhandenes Archiv prüfen oder neuen Export verwenden. |
| Identitätswechsel | Alte Teile separat behalten; verschiedene Exporte nicht mischen. |
| Finalisierung fehlgeschlagen | Teile und vorhandenes geprüftes ZIP behalten. Report vor einem erneuten Versuch auswerten. |

Signierte Links, Cookies, private Archivinhalte und unbereinigte Reports gehören nicht in öffentliche Issues.
