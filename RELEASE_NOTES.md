# Version 0.7.3 — release notes

A local macOS downloader for personal ChatGPT data exports that can resume interrupted downloads using individually verified HTTP ranges.

## Highlights

- 8 MiB blocks, automatic retries and persistent checkpoints.
- Regular signed-in Chrome session and local native helper.
- Configurable destination, disk-capacity and duplicate checks.
- ZIP CRC verification and full SHA-256 checksum after assembly.
- English and German installation and troubleshooting documentation.

## Live validation

On 3 December 2026, version 0.7.3 completed a real 10.35 GB export using the Chrome extension and native helper. After a controlled tab closure, 75 previously downloaded 8 MiB blocks were reused. All 42,644 ZIP entries passed CRC checks; independent SHA-256 calculations of both the new archive and the earlier reference archive matched. The test used the same valid direct export link, not a newly generated export.

Fourteen offline regression suites also passed before the live test. The tested implementation is unchanged in this documentation-only release preparation.

## Requirements and limitations

macOS, Google Chrome, Python 3.9 or newer, a current personal export link, a hard-link-capable destination and sufficient disk space (approximately twice the archive size during assembly). The extension requires authenticated HTTP range responses and a strong ETag. External email tracking redirects remain unsupported. A second-Mac clean installation, new email-link variants and independent security review remain open. This is an independent Retroniks project, not an official OpenAI product.

See [installation and usage](Documentation/CHROME_INTEGRATION.md) and [German instructions](Documentation/CHROME_INTEGRATION.de.md).

## Deutsch

Am 3. Dezember 2026 hat Version 0.7.3 einen echten 10,35-GB-Export mit Chrome-Erweiterung und lokalem Helfer vollständig übertragen. Nach kontrolliertem Schließen des Tabs wurden 75 bereits geladene 8-MiB-Blöcke wiederverwendet. Alle 42.644 ZIP-Einträge bestanden die CRC-Prüfung; die unabhängig berechneten SHA-256-Prüfsummen des neuen Archivs und des Referenzarchivs waren identisch. Getestet wurde derselbe gültige direkte Exportlink, kein neu erzeugter Export.

Die technische Live-Abnahme ist bestanden. Getestet wurde eine vorhandene Installation unter macOS. Weitere Plattformen, andere E-Mail-Linkvarianten und eine unabhängige Sicherheitsprüfung bleiben offen.

## License / Lizenz

[MIT License](LICENSE) — free and open source. / Freie Open-Source-Software unter MIT-Lizenz.
