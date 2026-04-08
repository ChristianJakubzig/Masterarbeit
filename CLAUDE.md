Erstelle ein Python-Projekt mit uv für einen Datensatz-Aufbereitungs-Workflow.

## Projektstruktur anlegen mit uv

uv init ccmed-groundtruth
cd ccmed-groundtruth

Danach folgende Struktur aufbauen:

ccmed-groundtruth/
├── data/
│   ├── raw/          # hier kommen die txt-Eingabedateien rein
│   ├── downloads/    # heruntergeladene PDFs
│   └── output/       # fertige JSON-Dateien pro Heft
├── src/
│   └── ccmed_groundtruth/
│       ├── __init__.py
│       ├── parser.py      # txt-Dateien einlesen und parsen
│       ├── grouper.py     # Records nach ImageLink gruppieren
│       ├── downloader.py  # PDFs herunterladen mit Resume-Funktion
│       └── exporter.py    # JSON-Output schreiben
├── main.py                # Einstiegspunkt, alle txt-Dateien in data/raw/ verarbeiten
├── failed_downloads.log   # wird automatisch befüllt
└── pyproject.toml

## Abhängigkeiten (via uv add)
- requests

## Feldmapping beim Parsen

PICA-ähnliches Format, Records durch Zeile "9999:" getrennt.
Felder haben numerische Codes, mehrere Werte durch .001, .002 nummeriert.

- 0013 → Bibliothek
- 0027 → Satztyp
- 0036 → Dokumenttyp
- 0015.xxx → Sprache
- 0014.xxx → Zeitschriftensignatur
- 0100.xxx → Verfasser (alle .xxx sammeln → Liste)
- 0331.xxx → Titel
- 0596.xxx → Jahr_Band_Seiten
- 0590.xxx → Zeitschriftentitel
- 3598.xxx → Katkey
- 0599.xxx → ISSN
- 2589.xxx → HBZ_Id
- 2599 → ZDB_Id
- 3500 → ImageLink (PDF-URL)

## Verhalten von main.py

1. Alle *.txt-Dateien in data/raw/ einlesen
2. Alle Records aus allen Dateien parsen
3. Nach ImageLink gruppieren (ein PDF = ein Heft)
4. Für jedes Heft:
   - PDF herunterladen, Dateiname aus URL übernehmen
   - Speichern in data/downloads/<dateiname>.pdf
   - Bereits vorhandene PDFs überspringen (Resume)
   - Bei Fehler: in failed_downloads.log schreiben (URL + Grund), weitermachen
5. JSON speichern in data/output/<dateiname>.json

## JSON-Format pro Heft

{
  "pdf_filename": "ZBMED-BN20246285306-4.pdf",
  "pdf_path": "data/downloads/ZBMED-BN20246285306-4.pdf",
  "pdf_url": "http://...",
  "Zeitschriftentitel": "...",
  "Zeitschriftensignatur": "...",
  "ISSN": "...",
  "HBZ_Id": "...",
  "ZDB_Id": "...",
  "articles": [
    {
      "Titel": "...",
      "Verfasser": ["Nachname, Vorname", ...],
      "Jahr_Band_Seiten": "...",
      "Katkey": "...",
      "Sprache": "...",
      "Bibliothek": "...",
      "Satztyp": "...",
      "Dokumenttyp": "..."
    }
  ]
}

## Abschluss-Ausgabe von main.py

Verarbeitete Hefte: X
Davon erfolgreich heruntergeladen: Y
Fehlgeschlagen: Z (siehe failed_downloads.log)

## Technisches
- Timeout pro Download: 30 Sekunden
- User-Agent Header setzen
- Ordner automatisch anlegen falls nicht vorhanden
- Type hints verwenden
- Jedes Modul einzeln testbar halten