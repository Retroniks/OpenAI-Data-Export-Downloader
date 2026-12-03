# OpenAI Data Export Downloader

**Download your ChatGPT data export reliably — even when ordinary browser downloads fail.**

[Deutsch](README.de.md) · [Installation & usage](Documentation/CHROME_INTEGRATION.md) · [Troubleshooting](Documentation/TROUBLESHOOTING.md) · [Changelog](CHANGELOG.md)

**Version 0.7.3 · Live validated · macOS / Google Chrome**

Developed by Retroniks. Independent project, not affiliated with OpenAI.

## Why this exists

Large ChatGPT data exports can fail during transfer. An apparently downloaded ZIP may be incomplete, with a missing central directory or invalid CRC. Repeating the entire download wastes time and bandwidth.

This downloader uses your existing signed-in Chrome session to request small, individually checked HTTP ranges. If a transfer stops, the next attempt can reuse verified blocks of the same export. Once all blocks are present, a local helper assembles and verifies the ZIP before publishing the final file.

## Features

| Feature | What it does |
| --- | --- |
| Resumable transfer | 8 MiB blocks, up to eight attempts per block, persisted checkpoints. |
| Identity validation | Checks HTTP 206, Content-Range, strong ETag and expected byte count. |
| Local integrity | SHA-256 per block, complete ZIP CRC test and independent SHA-256 reread. |
| Archive protection | Checks destination, free space and existing files before transfer; never intentionally replaces an existing ZIP. |
| Chrome integration | Paste a valid export link into the extension. No developer console in the normal workflow. |
| Privacy | Your login stays in Chrome; the helper receives archive metadata, not your cookies or signed link. |

## Getting started

**Requirements:** macOS, Google Chrome, Python 3.9 or newer (`python3` on PATH), a valid personal ChatGPT export link, and a writable local directory on a filesystem that supports hard links. Allow approximately twice the export size in free space while downloading and assembling.

1. Clone this repository or extract its source ZIP to a permanent folder.
2. From the repository directory, run `./Install-Chrome-Integration.command`. The default archive folder is `~/Downloads/OpenAI-Exports`. To use another existing folder, pass `--destination "/absolute/path"`.
3. In `chrome://extensions`, enable Developer mode, select **Load unpacked**, and choose the `ChromeExtension` folder. Pin the extension if desired.
4. Open an ordinary signed-in ChatGPT tab, click the extension and paste your current export link.
5. Choose **Download vorbereiten** (Prepare download), then **Export starten / fortsetzen** (Start / resume). Select the configured archive folder.
6. Leave the tab open through the transfer and local verification. The final ZIP, `.sha256` file and a local verification report are created automatically.

The current extension interface is in German; the English guide explains each control. [Full instructions, resume and verification](Documentation/CHROME_INTEGRATION.md).

## Validation and release status

A predecessor successfully downloaded a **10.35 GB export**, with all 42,644 ZIP entries passing integrity checks. The Chrome extension has subsequently passed live authenticated range-sample comparison against that archive. Offline end-to-end tests exercise interrupted transfers, retries, identity changes, block reuse and repair, finalization and duplicate protection.

**Live download and interruption/resume: passed.** On 3 December 2026, version 0.7.3 completed a real 10.35 GB export using the Chrome extension and native helper. After a controlled tab closure, 75 previously downloaded 8 MiB blocks were reused. All 42,644 ZIP entries passed CRC checks; independent SHA-256 calculations of both the new archive and the earlier reference archive matched. The test used the same valid direct export link, not a newly generated export. A new export and a second-Mac installation are separate follow-up tests. The service must still provide authenticated range requests and a strong ETag. External mail tracking redirects are not supported.

## Documentation

- [Install, download, resume and verify](Documentation/CHROME_INTEGRATION.md) · [Deutsch](Documentation/CHROME_INTEGRATION.de.md)
- [Troubleshooting](Documentation/TROUBLESHOOTING.md)
- [Security and privacy](SECURITY.md)
- [Technical design and testing](Documentation/RANGE_DOWNLOAD.md)
- [Release acceptance](Documentation/RELEASE_CANDIDATE.md) · [Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md)

This tool works on an export you have already requested from ChatGPT. It does not create exports, recover deleted conversations or guarantee that the server generated a complete account history.

## License

Released under the [MIT License](LICENSE). Copyright (c) 2026 Retroniks. This is an independent project, not an official OpenAI product.
