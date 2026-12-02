# Tests / Testsuite

Run from the repository root with Python 3.9+ and Node.js (with Web Crypto support). These tests use synthetic ZIPs and temporary directories. Do not supply a real export link.

```sh
python3 -B Tests/test_destination_config.py
python3 -B Tests/test_chrome_integration.py
python3 -B Tests/test_normal_browser_download.py
python3 -B Tests/test_chrome_archive_probe.py
python3 -B Tests/test_download_preflight.py
node Tests/test_chrome_integration.js
node Tests/test_export_link.js
node Tests/test_chrome_archive_probe.js
node Tests/test_normal_browser_download.js
node Tests/test_chrome_ui.js
node Tests/test_download_preflight.js
node Tests/test_chrome_download_e2e.js
```

Use `EXPORT_TEST_PYTHON` to select the interpreter for the Node end-to-end fixture if required. The fixture runs the actual native host in a child process with a temporary archive destination and simulated macOS tagging. It is not a real Chrome installation or network test.

Additional historical Playwright and console-probe tests cover earlier experimental paths; they may require the separate Playwright environment.

DE: Synthetische ZIPs, temporäre Ordner und simulierte HTTP-/Browser-Schnittstellen. Live-Abnahme separat gemäß [Freigabedokumentation](../Documentation/RELEASE_CANDIDATE.md).
