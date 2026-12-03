# Release acceptance / Freigabe

Version **0.7.3** — technical live acceptance passed on 3 December 2026.

On 3 December 2026, version 0.7.3 completed a real 10.35 GB export using the Chrome extension and native helper. After a controlled tab closure, 75 previously downloaded 8 MiB blocks were reused. All 42,644 ZIP entries passed CRC checks; independent SHA-256 calculations of both the new archive and the earlier reference archive matched. The test used the same valid direct export link, not a newly generated export.

Am 3. Dezember 2026 hat Version 0.7.3 einen echten 10,35-GB-Export mit Chrome-Erweiterung und lokalem Helfer vollständig übertragen. Nach kontrolliertem Schließen des Tabs wurden 75 bereits geladene 8-MiB-Blöcke wiederverwendet. Alle 42.644 ZIP-Einträge bestanden die CRC-Prüfung; die unabhängig berechneten SHA-256-Prüfsummen des neuen Archivs und des Referenzarchivs waren identisch. Getestet wurde derselbe gültige direkte Exportlink, kein neu erzeugter Export.

## Evidence / Nachweise

| Check | Result |
| --- | --- |
| Full transfer through the installed extension | PASS |
| Controlled interruption and resume | PASS |
| ZIP CRC (42,644 entries) | PASS |
| Independent SHA-256 comparison | PASS |
| 14 offline regression suites | PASS |

The block-reuse count was observed in the live UI. The CRC and SHA-256 results were recorded in the native finalization and independent acceptance reports. Personal archive names, checksums and raw reports are intentionally excluded.

## Remaining coverage / Weitere Prüfungen

A newly generated export, additional email-link variants, a second-Mac installation and independent security review remain separate follow-up items. MIT licensing is approved; public distribution is a separate release operation. / MIT-Lizenzierung ist freigegeben; Veröffentlichung erfolgt separat. See [release notes](../RELEASE_NOTES.md).
