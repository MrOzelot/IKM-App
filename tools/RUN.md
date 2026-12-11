# IKM-App automatisch aktualisieren

Ablauf für den geplanten Lauf (Claude). Artefakt der IKM-Datenbank: slug `3255c0ab-7984-4cc8-8ed7-c7ace0e4e594`.

1. `list_assets` auf dem Artefakt. Unter den `application/json`-Assets das kleine Index-JSON suchen
   (mit `read_asset` lesen; es hat `"app":"ikm"`, `at`, `png`, `pdfs`). Gibt es mehrere, das mit dem größten `at` nehmen.
2. `at` mit `tools/state.json` → `last_at` vergleichen. Ist es nicht größer: **nichts tun, fertig** (kein Commit).
3. PNG (`png`-ID) mit `read_asset` holen (wird als Datei gespeichert) →
   `python3 tools/decode_png.py <png-datei> /tmp/export.json`
4. Neue Originale: Pfade aus allen `pdfs[].paths` sammeln. Für jedes PDF, von dessen Pfaden mindestens einer noch nicht
   in den bisherigen Originalen steckt (die stehen verschlüsselt in `data.enc`; einfacher: prüfen, ob es mehr Pfade gibt
   als beim letzten Mal – im Zweifel alle neuen PDFs laden): PDF mit `read_asset` in Teilen (byte_offset, je 4 MiB) holen,
   Teile mit `cat` zusammenfügen, sha256 prüfen, dann
   `python3 tools/extract_pdf.py <pdf> /tmp/export.json <pdf-id> /tmp/imgs`
   PDFs, die schon beim letzten Lauf verarbeitet wurden, stehen in `tools/state.json` → `pdfs` und müssen nicht neu geladen werden.
5. Bauen (im Repo-Ordner): `IKM_PW='<Passwort>' python3 tools/build.py /tmp/export.json /tmp/imgs .`
   (Ordner /tmp/imgs darf leer sein; bisherige Originale bleiben erhalten.)
6. `tools/state.json` aktualisieren: `last_at` = neues `at`, `pdfs` = Liste aller verarbeiteten PDF-IDs.
7. In `sw.js` nichts ändern (nur bei Änderungen am App-Code die Versionsnummer erhöhen).
8. Commit „Inhalte aktualisiert (<Datum>)“ und push auf `main`.
