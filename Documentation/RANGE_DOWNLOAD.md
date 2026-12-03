# Technical design / Technischer Aufbau

The supported product path uses `ChromeExtension/` and `Source/chrome_native_host.py`. `Source/normal_browser_download.py` provides shared local assembly and the legacy console launcher. The separate Playwright experiments and the original R4 script are historical development references.

## Transfer and finalization

1. Resolve a supported signed URL within the regular authenticated Chrome origin.
2. Probe with one byte, require HTTP 206, valid Content-Range, strong ETag and correct length.
3. Bind the selected destination via a temporary marker; check space, conflicts and hard-link support.
4. Save 8 MiB blocks with SHA-256 filenames and an identity manifest. Retry transient errors; reject changed identities.
5. Reuse matching persisted blocks or repair same-length damaged blocks if the expected digest matches.
6. Assemble in order into a temporary file. Check block lengths and hashes, total size, every ZIP entry's CRC and an independent full SHA-256 reread.
7. Publish the verified ZIP without overwriting an existing file, create the checksum sidecar, and clean verified parts. Keep unknown residual files for inspection.

The native host validates message shapes and limits, reads from the configured directory and uses a local lock during finalization. The current workflow is single-download operation. Do not run multiple downloads into the same archive directory concurrently.

## Tests

See [Tests/README.md](../Tests/README.md). Offline integration substitutes HTTP and browser filesystem adapters while using the real JavaScript download code and native message framing/assembly. On 3 December 2026, version 0.7.3 completed a real 10.35 GB export using the Chrome extension and native helper. After a controlled tab closure, 75 previously downloaded 8 MiB blocks were reused. All 42,644 ZIP entries passed CRC checks; independent SHA-256 calculations of both the new archive and the earlier reference archive matched. The test used the same valid direct export link, not a newly generated export.

## Deutsch

Die reguläre Chrome-Erweiterung übernimmt die authentifizierten Range-Requests. Native Messaging übergibt Metadaten an den lokalen Python-Helfer. Ein Identitätsmanifest und SHA-256 je Block sichern die Wiederaufnahme. ZIP-/CRC-Prüfung, erneutes vollständiges Hashen und Veröffentlichung folgen lokal. Entwicklungsfixtures simulieren Netzwerk- und Browser-Schnittstellen. Am 3. Dezember 2026 hat Version 0.7.3 einen echten 10,35-GB-Export mit Chrome-Erweiterung und lokalem Helfer vollständig übertragen. Nach kontrolliertem Schließen des Tabs wurden 75 bereits geladene 8-MiB-Blöcke wiederverwendet. Alle 42.644 ZIP-Einträge bestanden die CRC-Prüfung; die unabhängig berechneten SHA-256-Prüfsummen des neuen Archivs und des Referenzarchivs waren identisch. Getestet wurde derselbe gültige direkte Exportlink, kein neu erzeugter Export.
