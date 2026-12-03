# Validation history / Testhistorie

- 2026-12-02: the original browser range prototype transferred a 10.35 GB export. Independent ZIP validation passed for 42,644 entries.
- Normal browser live sample comparisons and full local SHA-256 verification passed on that existing export.
- The Chrome extension and native messaging passed a live sample comparison, including the refined UI.
- The offline end-to-end fixture passed interruption, retry, ETag rejection, block repair, byte-exact finalization and duplicate protection.
- Release 0.7.2 candidate package passed local checks. The next candidate adds configurable destinations and clearer documentation.

- On 3 December 2026, version 0.7.3 completed a real 10.35 GB export using the Chrome extension and native helper. After a controlled tab closure, 75 previously downloaded 8 MiB blocks were reused. All 42,644 ZIP entries passed CRC checks; independent SHA-256 calculations of both the new archive and the earlier reference archive matched. The test used the same valid direct export link, not a newly generated export.

DE: Am 3. Dezember 2026 hat Version 0.7.3 einen echten 10,35-GB-Export mit Chrome-Erweiterung und lokalem Helfer vollständig übertragen. Nach kontrolliertem Schließen des Tabs wurden 75 bereits geladene 8-MiB-Blöcke wiederverwendet. Alle 42.644 ZIP-Einträge bestanden die CRC-Prüfung; die unabhängig berechneten SHA-256-Prüfsummen des neuen Archivs und des Referenzarchivs waren identisch. Getestet wurde derselbe gültige direkte Exportlink, kein neu erzeugter Export. Persönliche Dateinamen, Prüfsummen und Rohreports werden hier bewusst nicht aufgenommen.
