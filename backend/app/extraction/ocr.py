"""Tesseract OCR fallback for scanned PDFs and salary slip images."""

import io
import shutil
from pathlib import Path
from typing import Tuple

from PIL import Image


def is_tesseract_available() -> bool:
    return shutil.which("tesseract") is not None


def extract_text_with_ocr(file_path: Path) -> Tuple[str, bool, str]:
    """Attempt OCR extraction on a PDF or image file.

    Returns (extracted_text, ocr_used, warning_message).
    """
    ext = file_path.suffix.lower()
    if not is_tesseract_available():
        return (
            "",
            False,
            "Tesseract OCR binary is not installed in the host PATH; scanned-image OCR was skipped.",
        )

    import pytesseract

    try:
        if ext in {".png", ".jpg", ".jpeg"}:
            img = Image.open(file_path)
            text = pytesseract.image_to_string(img, lang="eng")
            return text.strip(), True, ""

        if ext == ".pdf":
            import pypdfium2 as pdfium

            pdf = pdfium.PdfDocument(str(file_path))
            chunks = []
            max_pages = min(len(pdf), 6)
            for idx in range(max_pages):
                page = pdf[idx]
                bitmap = page.render(scale=2.0)
                pil_img = bitmap.to_pil()
                chunks.append(pytesseract.image_to_string(pil_img, lang="eng"))
            return "\n".join(chunks).strip(), True, ""
    except Exception as exc:  # pragma: no cover - defensive runtime safeguard
        return "", False, f"OCR fallback failed: {exc}"

    return "", False, "Unsupported file format for OCR."
