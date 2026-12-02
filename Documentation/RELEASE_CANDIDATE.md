# Release acceptance / Freigabe

Current candidate: **0.7.3**. The project is not yet fully live accepted. Earlier evidence is summarized in [BASELINE.md](BASELINE.md).

## Outstanding live acceptance

1. Request a fresh personal ChatGPT export; use its current link in the installed extension.
2. Select the configured directory and begin downloading. Record whether the actual email route works or a direct URL is needed.
3. Interrupt transfer after several blocks are saved, then resume using the same export and directory. Confirm reuse of saved blocks. Do not interrupt local finalization.
4. Check the report for `ZIP_CRC_TEST=PASS`, `SHA256_TEST=PASS`, `RESULT=PASS`, `EXIT=0`. Verify the ZIP and sidecar, and repeat the local checksum check.
5. Confirm the preflight on the configured destination, actual Chrome install/update, and absence of unexpected residual files.

DE: Neuen echten Export mit der aktuellen Erweiterung herunterladen, kontrolliert unterbrechen, fortsetzen und ZIP sowie Prüfsumme abnehmen. Die vorherigen Offline- und Live-Stichprobentests ersetzen diesen Test nicht.

Public source packaging and visibility are separate from product acceptance. Do not label this version as a stable release before the live gate passes.
