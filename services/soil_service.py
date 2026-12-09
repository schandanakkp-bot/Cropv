"""Soil Report Assistant Service.

Extracts soil test values (pH, N, P, K) ONLY when readable text is available
in uploaded TXT or text-based PDF reports.
Never assumes missing values. Distinguishes extracted vs manually entered values.
"""

from __future__ import annotations

import os
import re
from pypdf import PdfReader


def extract_soil_values_from_file(file_path: str) -> dict:
    """Attempt safe text extraction from .txt or text-based .pdf soil cards."""
    ext = os.path.splitext(file_path)[1].lower()
    raw_text = ""
    ocr_note = ""

    if ext == ".txt":
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                raw_text = f.read()
        except Exception:
            raw_text = ""
    elif ext == ".pdf":
        try:
            reader = PdfReader(file_path)
            raw_text = "\n".join((page.extract_text() or "") for page in reader.pages)
            if not raw_text.strip():
                ocr_note = "Scanned PDF detected without embedded text; please review your report and enter soil values manually."
        except Exception:
            ocr_note = "Could not extract text from PDF; please enter values manually."
    else:
        ocr_note = "Image OCR is not enabled on this local setup; view your uploaded report and enter soil values manually below."

    extracted = {}
    if raw_text.strip():
        patterns = {
            "soil_ph": r"(?:pH|soil\s*ph)\s*[:=\-]?\s*(\d+(?:\.\d+)?)",
            "nitrogen": r"(?:nitrogen|\bN\b)\s*[:=\-]?\s*(\d+(?:\.\d+)?)",
            "phosphorus": r"(?:phosphorus|\bP\b)\s*[:=\-]?\s*(\d+(?:\.\d+)?)",
            "potassium": r"(?:potassium|\bK\b)\s*[:=\-]?\s*(\d+(?:\.\d+)?)",
        }
        for key, pat in patterns.items():
            m = re.search(pat, raw_text, flags=re.IGNORECASE)
            if m:
                try:
                    extracted[key] = round(float(m.group(1)), 2)
                except ValueError:
                    pass

        if not extracted and not ocr_note:
            ocr_note = "Uploaded text did not match standard pH/N/P/K labels; please verify and enter values manually."

    return {
        "extracted_values": extracted,
        "has_extracted": len(extracted) > 0,
        "ocr_note": ocr_note,
    }
