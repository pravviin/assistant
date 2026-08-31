"""
Writes plain text content out to a PDF file, fully offline.
"""

import os
import logging
from datetime import datetime

try:
    from fpdf import FPDF
except ImportError:
    FPDF = None

from config import OUTPUT_DIR


def write_pdf(text: str, filename: str = None) -> str:
    """Write `text` to a PDF file inside OUTPUT_DIR. Returns the file path."""
    if FPDF is None:
        return "[Error: fpdf2 is not installed. Run: pip install fpdf2]"

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if not filename:
        filename = f"document_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    if not filename.endswith(".pdf"):
        filename += ".pdf"

    path = os.path.join(OUTPUT_DIR, filename)

    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", size=12)
        for line in text.split("\n"):
            # Reset x to the left margin before each line -- multi_cell()
            # can leave the cursor near the page edge after a call, which
            # then starves the next call of horizontal space.
            pdf.set_x(pdf.l_margin)
            if line.strip() == "":
                # fpdf2 errors on a truly empty string; use a blank gap instead.
                pdf.ln(4)
            else:
                pdf.multi_cell(0, 8, line)
        pdf.output(path)
        logging.info(f"Wrote PDF: {path}")
        return path
    except Exception as e:
        logging.error(f"PDF write failed: {e}")
        return f"[Error writing PDF: {e}]"
