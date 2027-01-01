
from pathlib import Path

import pymupdf
import pymupdf4llm


class PDFExtractor:

    def extract_text(self, pdf_path: str | Path) -> list[dict[str, int | str]]:
        """
        Extract structured Markdown from a PDF while preserving
        1-based page numbers.
        """
        if pdf_path is None:
            raise ValueError("PDF path cannot be None.")

        pdf_file = Path(pdf_path)

        if not pdf_file.exists() or not pdf_file.is_file():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        if pdf_file.suffix.lower() != ".pdf":
            raise ValueError("Only PDF files are supported.")

        extracted_pages = []

        try:
            pages = pymupdf4llm.to_markdown(
                str(pdf_file),
                page_chunks=True
            )

            for page in pages:
                text = page.get("text", "").strip()

                if not text:
                    continue

                page_number = page.get("metadata", {}).get(
                    "page_number",
                    len(extracted_pages) + 1
                )

                extracted_pages.append({
                    "page_number": page_number,
                    "text": text
                })

        except (pymupdf.FileDataError, ValueError) as exc:
            raise ValueError(
                f"PDF extraction failed: {pdf_path}"
            ) from exc

        if not extracted_pages:
            raise ValueError("No extractable text found in the PDF.")

        return extracted_pages