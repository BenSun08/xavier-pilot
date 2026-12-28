# Synthetic observations for demo/importer

These are invented reports for the example revision. The pending report includes only the first observation.

- order · macOS · PASS · Given CSV lines id, B, A, the returned IDs were B then A. See the order test in [the source excerpt](demo/test_importer.py).
- startup · Windows · FAIL · The packaged executable closed before its main window stayed open. This observation alone cannot identify the cause.

- order · macOS · FAIL · A later replay returned A then B for input B then A.
- startup · Windows · FAIL · On a second launch the packaged window again closed immediately.
