# OpenAI Data Export Downloader

**ChatGPT-Datenexporte zuverlässig herunterladen — auch wenn der gewöhnliche Browserdownload abbricht.**

[English](README.md) · [Installation & Bedienung](Documentation/CHROME_INTEGRATION.de.md) · [Fehlerbehebung](Documentation/TROUBLESHOOTING.md#deutsch) · [Änderungen](CHANGELOG.md)

**Version 0.7.3 · Live-getestet · macOS / Google Chrome**

Entwickelt von Retroniks. Unabhängiges Projekt ohne Verbindung zu OpenAI.

## Warum dieses Tool existiert

Bei großen ChatGPT-Datenexporten kann die Übertragung vorzeitig enden. Eine scheinbar fertige ZIP-Datei lässt sich dann wegen eines fehlenden ZIP-Endverzeichnisses oder fehlerhafter CRC-Prüfsummen nicht öffnen. Wiederholte vollständige Downloads kosten Zeit und Bandbreite.

Der Downloader nutzt die vorhandene angemeldete Chrome-Sitzung und fordert kleine, einzeln geprüfte HTTP-Datenbereiche an. Nach einem Abbruch lassen sich bestätigte Blöcke desselben Exports wiederverwenden. Ein lokaler Helfer setzt das Archiv zusammen und prüft es vor der endgültigen Freigabe.

## Funktionen

| Funktion | Nutzen |
| --- | --- |
| Wiederaufnahme | 8-MiB-Blöcke, bis zu acht Versuche pro Block, persistente Zwischenstände. |
| Identitätsprüfung | HTTP 206, Content-Range, starker ETag und erwartete Blocklänge. |
| Integrität | SHA-256 pro Block, vollständige ZIP-/CRC-Prüfung und erneutes Lesen für SHA-256. |
| Archivschutz | Zielordner, Speicherplatz und Dateikonflikte werden vor dem Transfer geprüft. |
| Chrome-Integration | Exportlink in die Erweiterung einfügen, ohne Entwicklerkonsole im regulären Ablauf. |
| Datenschutz | Anmeldung bleibt in Chrome. Der lokale Helfer erhält Archivmetadaten statt Cookies oder signiertem Link. |

## Schnellstart

**Voraussetzungen:** macOS, Google Chrome, Python ab 3.9 (`python3` im PATH), gültiger eigener ChatGPT-Exportlink und ein beschreibbarer Zielordner auf einem Dateisystem mit Hardlinks. Vorübergehend etwa die doppelte Archivgröße an freiem Speicher vorsehen.

1. Repository klonen oder Quellcode-ZIP in einen dauerhaften Ordner entpacken.
2. Im Repository `./Install-Chrome-Integration.command` starten. Standardziel: `~/Downloads/OpenAI-Exports`. Für einen anderen vorhandenen Ordner `--destination "/absoluter/pfad"` angeben.
3. Unter `chrome://extensions` Entwicklermodus aktivieren, **Entpackte Erweiterung laden** wählen und den Ordner `ChromeExtension` auswählen.
4. Im regulären angemeldeten ChatGPT-Tab das Erweiterungssymbol anklicken und den aktuellen Exportlink einfügen.
5. **Download vorbereiten**, dann **Export starten / fortsetzen** wählen. Den konfigurierten Zielordner auswählen.
6. Tab bis zum Abschluss der lokalen Prüfung geöffnet lassen. ZIP, `.sha256` und lokaler Prüfbericht werden automatisch erstellt.

[Ausführliche Anleitung einschließlich Wiederaufnahme und Prüfung](Documentation/CHROME_INTEGRATION.de.md).

## Test- und Freigabestand

Der Vorgänger hat einen **10,35-GB-Export** erfolgreich übertragen und alle 42.644 ZIP-Einträge fehlerfrei geprüft. Die Chrome-Erweiterung hat anschließend echte authentifizierte Range-Stichproben mit diesem Archiv verglichen. Offline-End-to-End-Tests prüfen Abbruch, Retry, Identitätswechsel, Wiederaufnahme, Blockreparatur, Finalisierung und Dublettenschutz.

**Live-Download und Wiederaufnahme: bestanden.** Am 3. Dezember 2026 hat Version 0.7.3 einen echten 10,35-GB-Export mit Chrome-Erweiterung und lokalem Helfer vollständig übertragen. Nach kontrolliertem Schließen des Tabs wurden 75 bereits geladene 8-MiB-Blöcke wiederverwendet. Alle 42.644 ZIP-Einträge bestanden die CRC-Prüfung; die unabhängig berechneten SHA-256-Prüfsummen des neuen Archivs und des Referenzarchivs waren identisch. Getestet wurde derselbe gültige direkte Exportlink, kein neu erzeugter Export. Ein neu erzeugter Export und eine zweite Mac-Installation bleiben separate Folgetests. Der Server muss authentifizierte Range-Requests und einen starken ETag unterstützen. Externe E-Mail-Tracking-Weiterleitungen werden nicht unterstützt.

## Dokumentation

- [Installation, Bedienung und Wiederaufnahme](Documentation/CHROME_INTEGRATION.de.md) · [English](Documentation/CHROME_INTEGRATION.md)
- [Fehlerbehebung](Documentation/TROUBLESHOOTING.md#deutsch)
- [Datenschutz und Sicherheit](SECURITY.md#deutsch)
- [Technik und Tests](Documentation/RANGE_DOWNLOAD.md)
- [Freigabe](Documentation/RELEASE_CANDIDATE.md) · [Roadmap](ROADMAP.md) · [Änderungen](CHANGELOG.md)

Das Tool lädt bereits angeforderte Exporte herunter. Es erzeugt keine Exporte, stellt keine gelöschten Chats wieder her und garantiert nicht, dass OpenAI alle Kontoinhalte in den Export aufgenommen hat.

## Lizenz

Veröffentlicht unter der [MIT-Lizenz](LICENSE). Copyright (c) 2026 Retroniks. Eigenständiges Projekt, kein offizielles OpenAI-Produkt.
