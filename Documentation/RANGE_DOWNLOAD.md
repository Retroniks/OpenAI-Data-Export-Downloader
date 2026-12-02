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

See [Tests/README.md](../Tests/README.md). Offline integration substitutes HTTP and browser filesystem adapters while using the real JavaScript download code and native message framing/assembly. Live sample tests and the original full R4 transfer are separate evidence; the current full extension transfer is not yet a live acceptance result.

## Deutsch

Die reguläre Chrome-Erweiterung übernimmt die authentifizierten Range-Requests. Native Messaging übergibt Metadaten an den lokalen Python-Helfer. Ein Identitätsmanifest und SHA-256 je Block sichern die Wiederaufnahme. ZIP-/CRC-Prüfung, erneutes vollständiges Hashen und Veröffentlichung folgen lokal. Entwicklungsfixtures simulieren Netzwerk- und Browser-Schnittstellen; der vollständige Live-Download des aktuellen Builds steht noch aus.
