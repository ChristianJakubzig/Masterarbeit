"""
Schreibt ein Heft-Dict als JSON-Datei in data/output/.
"""

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def export_heft(heft: dict, output_dir: Path) -> Path:
    """
    Speichert *heft* als JSON.

    Args:
        heft:       Heft-Dict (Format: siehe grouper.py).
        output_dir: Zielverzeichnis (wird angelegt falls nötig).

    Returns:
        Pfad zur geschriebenen JSON-Datei.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    stem = Path(heft["pdf_filename"]).stem  # ohne .pdf
    out_path = output_dir / f"{stem}.json"

    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(heft, fh, ensure_ascii=False, indent=2)

    logger.info("JSON geschrieben: %s", out_path.name)
    return out_path
