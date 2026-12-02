# Installation and usage (macOS)

[Deutsch](CHROME_INTEGRATION.de.md) · [Home](../README.md)

## 1. Install once

Keep the repository in a permanent location: the native messaging registration references its absolute path. Install Google Chrome and Python 3.9+ first. In Terminal, change to the repository directory and run:

```sh
./Install-Chrome-Integration.command
```

If the script is not executable after ZIP extraction, use `bash Install-Chrome-Integration.command` instead. The installer registers `de.retroniks.openai_export` for the supplied extension ID and creates `~/Downloads/OpenAI-Exports` on a new installation. Subsequent runs retain the existing destination. To select a different existing directory (while no transfer is active):

```sh
./Install-Chrome-Integration.command --destination "/absolute/path/to/archives"
```

The installer prints `EXPORT_DESTINATION`. Select exactly that directory in Chrome. The configuration is stored in `~/Library/Application Support/Retroniks/OpenAI-Data-Export-Downloader/settings.json`. The Chrome host registration is under `~/Library/Application Support/Google/Chrome/NativeMessagingHosts`. If the repo or interpreter moves, resolve the registration conflict before reinstalling; see [troubleshooting](TROUBLESHOOTING.md).

Open `chrome://extensions`, enable **Developer mode**, click **Load unpacked** and select `ChromeExtension`. This is a local, unpacked extension, not a Chrome Web Store release. After code updates click **Reload** in the extension manager and refresh the ChatGPT tab when no transfer is active.

## 2. Download an export

Request your own data export in ChatGPT via Settings → Data Controls → Export Data. Use the resulting valid link. Stay signed in to the matching account in your ordinary Chrome session. Click the extension icon in a `https://chatgpt.com` tab.

| German interface | Meaning |
| --- | --- |
| Exportlink | Paste your signed link. The field is masked. |
| Download vorbereiten | Prepare and validate the link. |
| Export starten / fortsetzen | Select the configured directory and start or resume. |
| Vorhandenes Archiv prüfen | Read-only remote sample check of an existing local ZIP. |

Direct signed `estuary/content` URLs and supported same-origin ChatGPT export/download redirects are accepted. External email tracking links are not supported; obtain the direct signed ChatGPT URL from your normal browser. The service can change or expire links. Do not share links or use another account's link.

Choose the configured folder. A temporary random marker confirms that the browser and native host see the same directory. The host checks for existing final files, sufficient space and hard-link support. Budget roughly twice the full export size plus a small reserve; already saved parts reduce the remaining space estimate.

Keep the ChatGPT tab open and the Mac awake. The progress panel reports transferred bytes, percent, rate and ETA. A `DOWNLOAD COMPLETE` message means transfer finished; the local verification still needs to finish.

## 3. Interrupt and resume

Keep the `.range-parts` directory and its files. Reopen the ordinary signed-in ChatGPT tab, use a still-valid link for the same export, and select the same configured directory. The downloader validates the persisted identity and SHA-256 of each block, reuses intact blocks and retries a corrupted same-length block if the original hash can be restored. An identity mismatch, missing credentials or an expired link stops the transfer safely. Do not rename or manually combine part files. Never interrupt local finalization deliberately.

## 4. Verify the result

A successful finalization produces the original ZIP filename, a `.zip.sha256` sidecar, and a report in `Archive/Reports` next to the repository directory. Check for `ZIP_CRC_TEST=PASS`, `SHA256_TEST=PASS`, `RESULT=PASS` and `EXIT=0`. In the archive directory you can repeat the local checks with:

```sh
unzip -t "export.zip"
shasum -a 256 -c "export.zip.sha256"
```

Replace `export.zip` with the actual filename. The existing-archive action compares up to three 64 KiB samples with the server and checks ZIP directory readability. It does not retest all CRCs or prove that every remote byte matches.

## 5. Remove the integration

Remove the extension in `chrome://extensions`. After checking that the host manifest belongs to this project, remove `de.retroniks.openai_export.json` from Chrome's NativeMessagingHosts directory and the project's native-host wrapper/settings from its Application Support directory. Keep archive ZIPs, partial blocks and reports as desired. The installer does not remove existing browser data or archives.
