# Installation und Bedienung (macOS)

[English](CHROME_INTEGRATION.md) · [Startseite](../README.de.md)

## 1. Einmalige Installation

Das Repository dauerhaft ablegen, da Native Messaging seinen absoluten Pfad verwendet. Google Chrome und Python ab 3.9 installieren. Im Terminal in den Repository-Ordner wechseln:

```sh
./Install-Chrome-Integration.command
```

Falls nach dem Entpacken die Ausführungsberechtigung fehlt: `bash Install-Chrome-Integration.command`. Der Installer registriert `de.retroniks.openai_export` für die enthaltene Erweiterungs-ID und erstellt bei einer Neuinstallation `~/Downloads/OpenAI-Exports`. Weitere Aufrufe behalten die vorhandene Konfiguration. Anderen vorhandenen Zielordner bei beendetem Download einstellen:

```sh
./Install-Chrome-Integration.command --destination "/absoluter/pfad/zum/archiv"
```

Der Installer zeigt `EXPORT_DESTINATION`. Genau diesen Ordner später im Browser auswählen. Einstellungen liegen unter `~/Library/Application Support/Retroniks/OpenAI-Data-Export-Downloader/settings.json`; die Chrome-Hostregistrierung unter `~/Library/Application Support/Google/Chrome/NativeMessagingHosts`. Bei verschobenem Repository oder Python-Interpreter einen Registrierungskonflikt vor der Neuinstallation prüfen.

Unter `chrome://extensions` **Entwicklermodus** aktivieren und **Entpackte Erweiterung laden** wählen. Den Ordner `ChromeExtension` auswählen. Die Erweiterung ist lokal installiert, nicht im Chrome Web Store veröffentlicht. Nach Aktualisierungen die Erweiterung neu laden und den ChatGPT-Tab aktualisieren, sobald kein Download mehr läuft.

## 2. Export herunterladen

In ChatGPT unter Einstellungen → Datenkontrollen den eigenen Datenexport anfordern. Im regulären Chrome mit dem zugehörigen Konto angemeldet bleiben. Im ChatGPT-Tab das Erweiterungssymbol anklicken.

1. Gültigen Exportlink in das maskierte Feld einfügen.
2. **Download vorbereiten** anklicken.
3. **Export starten / fortsetzen** anklicken und den bei der Installation konfigurierten Zielordner wählen.
4. Tab geöffnet lassen, Mac wach halten und lokale Finalisierung abwarten.

Direkte signierte `estuary/content`-Links sowie unterstützte gleichoriginige ChatGPT-Export-/Download-Weiterleitungen werden verarbeitet. Externe E-Mail-Tracking-Links werden nicht unterstützt. In diesem Fall den direkten signierten ChatGPT-Link aus dem regulären Browser verwenden.

Ein temporärer Zufallsmarker bindet den Browserordner an den Native Host. Vor dem Download werden bestehende ZIPs, freier Speicher und Hardlink-Unterstützung geprüft. Etwa die doppelte Archivgröße plus Reserve einplanen; vorhandene Teile reduzieren den noch benötigten Speicher.

Die Oberfläche zeigt Bytes, Prozent, Rate und Restlaufzeit. `DOWNLOAD COMPLETE` bedeutet, dass die Übertragung abgeschlossen ist; danach folgt die lokale Integritätsprüfung.

## 3. Nach einem Abbruch fortsetzen

Den Ordner `.range-parts` und alle enthaltenen Dateien behalten. Die Erweiterung erneut öffnen, einen noch gültigen Link desselben Exports verwenden und denselben Zielordner auswählen. Intakte Blöcke werden anhand der gespeicherten SHA-256-Prüfsummen wiederverwendet. Beschädigte Blöcke gleicher Länge werden erneut angefordert und müssen dem ursprünglichen Hash entsprechen. Bei Identitätswechsel, fehlender Anmeldung oder abgelaufenem Link wird angehalten. Die Teile nicht manuell umbenennen oder zusammenfügen. Die lokale Finalisierung vollständig abschließen lassen.

## 4. Ergebnis prüfen

Nach erfolgreicher Finalisierung liegen die ZIP-Datei mit ihrem ursprünglichen Namen, eine `.zip.sha256` und ein Prüfbericht unter `Archive/Reports` neben dem Repository vor. Im Bericht auf `ZIP_CRC_TEST=PASS`, `SHA256_TEST=PASS`, `RESULT=PASS` und `EXIT=0` achten.

Im Archivordner kann die lokale Prüfung wiederholt werden:

```sh
unzip -t "export.zip"
shasum -a 256 -c "export.zip.sha256"
```

`export.zip` durch den echten Dateinamen ersetzen. **Vorhandenes Archiv prüfen** vergleicht bis zu drei 64-KiB-Stichproben mit dem Server und prüft die Lesbarkeit des ZIP-Verzeichnisses. Das ist keine erneute vollständige CRC- oder serverseitige Byteprüfung.

## 5. Integration entfernen

Erweiterung unter `chrome://extensions` entfernen. Nach Prüfung der Zuordnung die Datei `de.retroniks.openai_export.json` in Chromes NativeMessagingHosts-Ordner und den Wrapper sowie die Einstellungen im Application-Support-Ordner dieses Projekts entfernen. Exporte, Teile und Reports bleiben nach Wunsch erhalten.

[Fehlerbehebung](TROUBLESHOOTING.md#deutsch)
