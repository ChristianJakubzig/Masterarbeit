"""
Einstiegspunkt: verarbeitet alle .txt-Dateien in data/raw/.

Ablauf:
  1. Alle *.txt in data/raw/ einlesen und parsen
  2. Records nach ImageLink gruppieren (ein PDF = ein Heft)
  3. Pro Heft: PDF herunterladen + JSON exportieren
  4. Abschluss-Statistik ausgeben
"""

import argparse
import logging
import sys
from pathlib import Path

from ccmed_groundtruth.downloader import download_pdf
from ccmed_groundtruth.exporter import export_heft
from ccmed_groundtruth.grouper import group_by_imagelink
from ccmed_groundtruth.parser import parse_file

# --- Blockliste (kaputte oder ungeeignete URLs) --------------------------
BLOCKED_URLS: set[str] = {
    # 31-seitiges Heft, kein Inhaltsverzeichnis
    "http://www.zbmed.de/ccmedimages/2023/ZBMED-202310125306-11.pdf",
}

# --- Pfade ---------------------------------------------------------------
BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "data" / "raw"
DOWNLOAD_DIR = BASE_DIR / "data" / "downloads"
OUTPUT_DIR = BASE_DIR / "data" / "output"
FAIL_LOG = BASE_DIR / "failed_downloads.log"

# --- Logging -------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None, help="Maximale Anzahl erfolgreich heruntergeladener PDFs (inkl. bereits vorhandener).")
    args = parser.parse_args()

    # 1. Alle txt-Dateien einsammeln
    txt_files = sorted(RAW_DIR.glob("*.txt"))
    if not txt_files:
        logger.error("Keine .txt-Dateien in %s gefunden.", RAW_DIR)
        sys.exit(1)

    logger.info("Gefundene Eingabedateien: %d", len(txt_files))

    # 2. Parsen
    all_records: list[dict] = []
    for txt_file in txt_files:
        records = parse_file(txt_file)
        all_records.extend(records)

    logger.info("Records gesamt: %d", len(all_records))

    # 3. Gruppieren
    hefte = group_by_imagelink(all_records)
    logger.info("Hefte gesamt: %d", len(hefte))

    # 4. Herunterladen + Exportieren
    downloaded = 0
    failed = 0

    for heft in hefte:
        if heft["pdf_url"] in BLOCKED_URLS:
            logger.info("Blockiert, übersprungen: %s", heft["pdf_filename"])
            continue

        if args.limit is not None and downloaded >= args.limit:
            logger.info("Limit von %d erreicht, stoppe.", args.limit)
            break

        pdf_path = BASE_DIR / heft["pdf_path"]
        success = download_pdf(heft["pdf_url"], pdf_path, FAIL_LOG)

        if success:
            downloaded += 1
        else:
            failed += 1

        # JSON immer exportieren, auch wenn Download fehlschlug
        export_heft(heft, OUTPUT_DIR)

    # 5. Abschluss-Statistik
    print()
    print(f"Verarbeitete Hefte:                {len(hefte)}")
    print(f"Davon erfolgreich heruntergeladen:  {downloaded}")
    print(f"Fehlgeschlagen:                    {failed} (siehe failed_downloads.log)")


if __name__ == "__main__":
    main()
