"""
Liest PICA-ähnliche .txt-Dateien ein und gibt eine Liste von Record-Dicts zurück.

Dateiformat:
  - Eine Zeile pro Feld: <feldcode>:<wert>
  - Feldcodes können Suffix haben: z.B. 0100.001, 0100.002
  - Records werden durch eine Zeile "9999:" getrennt

Rückgabeformat pro Record:
  {
    "Bibliothek": str,
    "Satztyp": str,
    "Dokumenttyp": str,
    "Sprache": str,
    "Zeitschriftensignatur": str,
    "Verfasser": [str, ...],
    "Titel": str,
    "Jahr_Band_Seiten": str,
    "Zeitschriftentitel": str,
    "Katkey": str,
    "ISSN": str,
    "HBZ_Id": str,
    "ZDB_Id": str,
    "ImageLink": str,
    "_source_file": str,   # für Debugging
  }
  Fehlende Felder sind None oder [].
"""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Feldcodes → interne Namen
# Felder MIT .xxx-Suffix: Prefix (vor dem Punkt) entscheidet
# Felder OHNE Suffix: exakter Match
_SINGLE_FIELDS: dict[str, str] = {
    "0013": "Bibliothek",
    "0027": "Satztyp",
    "0036": "Dokumenttyp",
    "0015": "Sprache",
    "0014": "Zeitschriftensignatur",
    "0331": "Titel",
    "0596": "Jahr_Band_Seiten",
    "0590": "Zeitschriftentitel",
    "3598": "Katkey",
    "0599": "ISSN",
    "2589": "HBZ_Id",
    "2599": "ZDB_Id",
    "3500": "ImageLink",
}

_LIST_FIELDS: dict[str, str] = {
    "0100": "Verfasser",
}


def _parse_raw_record(lines: list[str]) -> dict[str, list[str]]:
    """Wandelt rohe Zeilen eines Records in {feldcode_prefix: [werte]} um."""
    raw: dict[str, list[str]] = {}
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if ":" not in line:
            logger.debug("Zeile ohne ':' übersprungen: %r", line)
            continue
        code, _, value = line.partition(":")
        # Prefix ist der Teil vor dem ersten Punkt (z.B. "0100" aus "0100.001")
        prefix = code.split(".")[0]
        raw.setdefault(prefix, []).append(value)
    return raw


def _map_record(raw: dict[str, list[str]], source_file: str) -> dict:
    record: dict = {"_source_file": source_file}

    for code, name in _SINGLE_FIELDS.items():
        values = raw.get(code, [])
        record[name] = values[0] if values else None

    for code, name in _LIST_FIELDS.items():
        record[name] = raw.get(code, [])

    return record


def parse_file(path: Path) -> list[dict]:
    """Parst eine .txt-Datei und gibt alle Records zurück."""
    records: list[dict] = []
    current_lines: list[str] = []

    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            stripped = line.strip()
            if stripped == "9999:":
                if current_lines:
                    raw = _parse_raw_record(current_lines)
                    records.append(_map_record(raw, str(path)))
                    current_lines = []
            else:
                current_lines.append(stripped)

    # letzter Record falls keine abschließende 9999:-Zeile
    if current_lines:
        raw = _parse_raw_record(current_lines)
        records.append(_map_record(raw, str(path)))
        logger.debug("Letzter Record in %s hatte keine abschließende 9999:-Zeile.", path.name)

    logger.info("%s: %d Records geparst.", path.name, len(records))
    return records
