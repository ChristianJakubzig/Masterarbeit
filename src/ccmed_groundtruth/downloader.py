"""
Lädt PDFs herunter.

Verhalten:
  - Bereits vorhandene Dateien werden übersprungen (Resume).
  - Bei Fehler: Eintrag in failed_downloads.log, Ausnahme wird NICHT weitergegeben.
  - Rückgabe: True = erfolgreich (oder schon vorhanden), False = Fehler.
"""

import logging
from pathlib import Path

import requests

logger = logging.getLogger(__name__)

_TIMEOUT = 30  # Sekunden
_USER_AGENT = "ccmed-groundtruth/1.0 (Masterarbeit; +https://github.com/example)"
_CHUNK_SIZE = 1024 * 64  # 64 KB


def download_pdf(
    url: str,
    pdf_path: Path,
    log_file: Path,
) -> bool:
    """
    Lädt die PDF von *url* nach *pdf_path* herunter.

    Args:
        url:      Direkte PDF-URL.
        pdf_path: Zielpfad (wird angelegt falls nötig).
        log_file: Pfad zur failed_downloads.log.

    Returns:
        True  → Datei vorhanden (neu heruntergeladen oder bereits da).
        False → Download fehlgeschlagen (Fehler in log_file protokolliert).
    """
    if pdf_path.exists():
        logger.info("Bereits vorhanden, übersprungen: %s", pdf_path.name)
        return True

    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        response = requests.get(
            url,
            timeout=_TIMEOUT,
            headers={"User-Agent": _USER_AGENT},
            stream=True,
        )
        response.raise_for_status()

        with open(pdf_path, "wb") as fh:
            for chunk in response.iter_content(chunk_size=_CHUNK_SIZE):
                fh.write(chunk)

        logger.info("Heruntergeladen: %s", pdf_path.name)
        return True

    except Exception as exc:
        reason = f"{type(exc).__name__}: {exc}"
        logger.error("Download fehlgeschlagen: %s — %s", url, reason)
        _log_failure(log_file, url, reason)
        # Unvollständige Datei entfernen
        if pdf_path.exists():
            pdf_path.unlink()
        return False


def _log_failure(log_file: Path, url: str, reason: str) -> None:
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with open(log_file, "a", encoding="utf-8") as fh:
        fh.write(f"{url}\t{reason}\n")
