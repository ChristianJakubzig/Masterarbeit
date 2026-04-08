"""
Konvertiert alle PDFs in data/downloads/ zu Bildern in data/images/.

Namensschema: {stem}_p{n:02d}.png
  z.B. ZBMED-20239205305-15_p01.png
       ZBMED-20239205305-15_p02.png

Bereits konvertierte PDFs werden übersprungen (Resume).
"""

import logging
import sys
from pathlib import Path

import fitz  # pymupdf

# --- Pfade ---------------------------------------------------------------
BASE_DIR = Path(__file__).parent.parent.parent
DOWNLOAD_DIR = BASE_DIR / "data" / "downloads"
IMAGE_DIR = BASE_DIR / "data" / "images"

# Auflösung: 150 DPI ist ein guter Kompromiss (lesbar, nicht zu groß)
DPI = 150
MAT = fitz.Matrix(DPI / 72, DPI / 72)

# --- Logging -------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


def convert_pdf(pdf_path: Path, image_dir: Path) -> int:
    """
    Konvertiert ein PDF in Einzelbilder.

    Returns:
        Anzahl erzeugter Seiten (0 wenn bereits vorhanden).
    """
    stem = pdf_path.stem
    # Prüfen ob bereits konvertiert (erste Seite vorhanden)
    first_page = image_dir / f"{stem}_p01.png"
    if first_page.exists():
        logger.info("Bereits vorhanden, übersprungen: %s", stem)
        return 0

    doc = fitz.open(pdf_path)
    pages_written = 0

    for i, page in enumerate(doc, start=1):
        out_path = image_dir / f"{stem}_p{i:02d}.png"
        pix = page.get_pixmap(matrix=MAT)
        pix.save(out_path)
        pages_written += 1

    doc.close()
    logger.info("Konvertiert: %s (%d Seite(n))", stem, pages_written)
    return pages_written


def main() -> None:
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted(DOWNLOAD_DIR.glob("*.pdf"))
    if not pdf_files:
        logger.error("Keine PDFs in %s gefunden.", DOWNLOAD_DIR)
        sys.exit(1)

    logger.info("PDFs gefunden: %d", len(pdf_files))

    total_pages = 0
    converted = 0
    skipped = 0

    for pdf_path in pdf_files:
        pages = convert_pdf(pdf_path, IMAGE_DIR)
        if pages > 0:
            converted += 1
            total_pages += pages
        else:
            skipped += 1

    print()
    print(f"Konvertiert:   {converted} PDFs ({total_pages} Seiten)")
    print(f"Übersprungen:  {skipped} PDFs (bereits vorhanden)")
    print(f"Bilder gesamt: {converted * 0 + total_pages + skipped} (inkl. vorhandene)")


if __name__ == "__main__":
    main()
