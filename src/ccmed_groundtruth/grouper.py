"""
Gruppiert Records nach ImageLink (= ein PDF = ein Heft).

Logging-Verhalten:
  - Records ohne ImageLink → WARNING mit Quelldatei und Titel
  - Abweichende Heft-Level-Felder innerhalb einer Gruppe → WARNING mit Details
"""

import logging
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

# Felder, die für alle Artikel eines Hefts gleich sein sollten
_HEFT_FIELDS: list[str] = [
    "Zeitschriftentitel",
    "Zeitschriftensignatur",
    "ISSN",
    "HBZ_Id",
    "ZDB_Id",
]

# Felder, die pro Artikel gespeichert werden
_ARTICLE_FIELDS: list[str] = [
    "Titel",
    "Verfasser",
    "Jahr_Band_Seiten",
    "Katkey",
    "Sprache",
    "Bibliothek",
    "Satztyp",
    "Dokumenttyp",
]


def _filename_from_url(url: str) -> str:
    """Extrahiert den Dateinamen (ohne .pdf) aus einer URL."""
    path = urlparse(url).path
    name = path.rstrip("/").rsplit("/", 1)[-1]
    if name.lower().endswith(".pdf"):
        name = name[:-4]
    return name


def group_by_imagelink(records: list[dict]) -> list[dict]:
    """
    Gruppiert Records nach ImageLink.
    Rückgabe: Liste von Heft-Dicts mit 'articles'-Liste.
    """
    # Sammeln: ImageLink → Records
    grouped: dict[str, list[dict]] = {}
    skipped = 0

    for rec in records:
        link = rec.get("ImageLink")
        if not link:
            logger.warning(
                "Record ohne ImageLink übersprungen — Titel: %r, Quelle: %s",
                rec.get("Titel"),
                rec.get("_source_file"),
            )
            skipped += 1
            continue
        grouped.setdefault(link, []).append(rec)

    if skipped:
        logger.warning("Insgesamt %d Records ohne ImageLink übersprungen.", skipped)

    hefte: list[dict] = []

    for url, recs in grouped.items():
        stem = _filename_from_url(url)
        pdf_filename = stem + ".pdf"
        pdf_path = f"data/downloads/{pdf_filename}"

        # Heft-Level-Felder: erster Wert gewinnt, Abweichungen werden geloggt
        heft_meta: dict[str, str | None] = {}
        for field in _HEFT_FIELDS:
            first_value = recs[0].get(field)
            heft_meta[field] = first_value
            for i, rec in enumerate(recs[1:], start=2):
                val = rec.get(field)
                if val != first_value:
                    logger.warning(
                        "Heft %s — Feld '%s' weicht ab in Record %d/%d: "
                        "Referenzwert=%r, abweichender Wert=%r, Quelle=%s",
                        stem,
                        field,
                        i,
                        len(recs),
                        first_value,
                        val,
                        rec.get("_source_file"),
                    )

        articles: list[dict] = []
        for rec in recs:
            article: dict = {}
            for field in _ARTICLE_FIELDS:
                article[field] = rec.get(field)
            articles.append(article)

        hefte.append(
            {
                "pdf_filename": pdf_filename,
                "pdf_path": pdf_path,
                "pdf_url": url,
                **heft_meta,
                "articles": articles,
            }
        )

    logger.info(
        "Gruppierung abgeschlossen: %d Hefte, %d Records ohne ImageLink.",
        len(hefte),
        skipped,
    )
    return hefte
