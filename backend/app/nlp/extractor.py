"""PyMuPDF PDF text, structure, and metadata extractor — Full 667+ Page Document Coverage.

Module responsibility: Extract raw text, page-level structures, visual counts,
and metadata from a PDF file using PyMuPDF (fitz). This is the ONLY module that imports fitz.
"""

import logging
from pathlib import Path
import re
from typing import Any, Dict, List

import fitz  # PyMuPDF

logger = logging.getLogger(__name__)


class PDFExtractor:
    """Extracts page-aware text, structural blocks, visual metadata from PDF files."""

    def extract(self, pdf_path: Path) -> Dict[str, Any]:
        """Extract raw text and page-by-page metadata from a PDF file.

        Args:
            pdf_path: Absolute path to the PDF file on disk.

        Returns:
            A dict with keys:
                - ``raw_text`` (str): Full concatenated text from all pages.
                - ``pages`` (list[dict]): Per-page records with page_number, raw_text,
                  image_count, drawing_count, and block structures.
                - ``metadata`` (dict): Document metadata with keys:
                  ``title``, ``author``, ``page_count``, ``creation_date``.
                - ``processing_stats`` (dict): Document coverage metrics:
                  ``total_pages``, ``processed_pages``, ``successful_text_pages``,
                  ``empty_text_pages``, ``image_heavy_pages``, ``failed_pages``,
                  ``total_characters``, ``total_words``.

        Raises:
            fitz.FileDataError: If the file is corrupt or password-protected.
            ValueError: If the PDF contains no extractable text (image-only).
        """
        logger.info("Opening PDF for full extraction: %s", pdf_path)

        try:
            doc = fitz.open(str(pdf_path))
        except fitz.FileDataError as exc:
            logger.error("PyMuPDF failed to open %s: %s", pdf_path, exc)
            raise

        total_pages = len(doc)
        pages_data: List[Dict[str, Any]] = []
        page_texts: List[str] = []
        successful_text_pages = 0
        empty_text_pages = 0
        image_heavy_pages = 0
        failed_pages = 0

        for page_idx, page in enumerate(doc):
            page_num = page_idx + 1
            try:
                # 1. Extract structural text blocks (b = (x0, y0, x1, y1, text, block_no, block_type))
                raw_blocks = page.get_text("blocks") or []
                text_blocks = [b for b in raw_blocks if len(b) >= 7 and b[6] == 0 and b[4].strip()]
                
                images = page.get_images(full=True)
                drawings = page.get_drawings()
                img_count = len(images) if images else 0
                drawing_count = len(drawings) if drawings else 0

                if img_count > 0 or drawing_count > 2:
                    image_heavy_pages += 1

                # 2. Multi-column reading order detection & sorting
                page_width = page.rect.width
                page_height = page.rect.height
                
                # Check for two-column layout
                # If there are blocks on the left half (x0 < page_width * 0.45) and right half (x0 >= page_width * 0.45)
                left_blocks = [b for b in text_blocks if b[0] < page_width * 0.45 and b[2] <= page_width * 0.55]
                right_blocks = [b for b in text_blocks if b[0] >= page_width * 0.45]
                full_width_blocks = [b for b in text_blocks if b[0] < page_width * 0.45 and b[2] > page_width * 0.55]

                is_multi_column = (
                    len(left_blocks) >= 3
                    and len(right_blocks) >= 3
                    and (len(left_blocks) + len(right_blocks)) > len(full_width_blocks)
                )

                if is_multi_column:
                    # Sort Column 1 top-to-bottom, then Column 2 top-to-bottom
                    left_blocks.sort(key=lambda b: (b[1], b[0]))
                    right_blocks.sort(key=lambda b: (b[1], b[0]))
                    # Full-width blocks (like titles or wide figures) placed by y0
                    ordered_blocks: List[Any] = []
                    # Simple merge by vertical flow
                    all_blocks_sorted = sorted(text_blocks, key=lambda b: (0 if b[0] < page_width * 0.48 else 1, b[1]))
                    ordered_blocks = all_blocks_sorted
                else:
                    # Single column: sort by vertical position (y0, x0)
                    ordered_blocks = sorted(text_blocks, key=lambda b: (b[1], b[0]))

                # 3. Filter header and footer artifacts by geometry
                # Top 7% and bottom 7% of page are potential header/footer zones
                body_block_dicts = []
                body_texts = []
                for b in ordered_blocks:
                    b_x0, b_y0, b_x1, b_y1, b_text = b[0], b[1], b[2], b[3], b[4].strip()
                    if not b_text:
                        continue

                    is_header = b_y1 < page_height * 0.075 and len(b_text.split()) < 15
                    is_footer = b_y0 > page_height * 0.925 and (len(b_text.split()) < 10 or b_text.isdigit())

                    block_dict = {
                        "bbox": (round(b_x0, 1), round(b_y0, 1), round(b_x1, 1), round(b_y1, 1)),
                        "text": b_text,
                        "is_header": is_header,
                        "is_footer": is_footer,
                        "is_caption": bool(re.match(r"(?i)^(?:fig|figure|table)\s+\d+[:.]", b_text)),
                    }
                    body_block_dicts.append(block_dict)
                    
                    if not is_header and not is_footer:
                        body_texts.append(b_text)

                page_text = "\n".join(body_texts) if body_texts else (page.get_text("text") or "")

                if len(page_text.strip()) > 30:
                    successful_text_pages += 1
                else:
                    empty_text_pages += 1

                page_texts.append(page_text)
                pages_data.append(
                    {
                        "page_number": page_num,
                        "raw_text": page_text,
                        "char_count": len(page_text),
                        "word_count": len(page_text.split()),
                        "image_count": img_count,
                        "drawing_count": drawing_count,
                        "blocks": body_block_dicts,
                    }
                )
            except Exception as p_exc:
                logger.warning("Error extracting page %d: %s", page_num, p_exc)
                failed_pages += 1
                pages_data.append(
                    {
                        "page_number": page_num,
                        "raw_text": "",
                        "char_count": 0,
                        "word_count": 0,
                        "image_count": 0,
                        "drawing_count": 0,
                        "blocks": [],
                    }
                )

        raw_text = "\n\n".join(p for p in page_texts if p.strip())

        if not raw_text.strip():
            doc.close()
            raise ValueError(
                "PDF contains no extractable text. "
                "The file may be an image-only (scanned) PDF."
            )

        raw_metadata = doc.metadata or {}
        title: str = (raw_metadata.get("title") or "").strip() or "Untitled"
        author: str = (raw_metadata.get("author") or "").strip() or "Unknown"
        creation_date: str = (raw_metadata.get("creationDate") or "").strip()

        # If title is generic, try first line from page 1
        if title.lower() in ("untitled", "(anonymous)", "", "none") and pages_data:
            first_lines = [l.strip() for l in pages_data[0]["raw_text"].split("\n") if len(l.strip()) > 5]
            if first_lines:
                candidate_title = first_lines[0]
                if len(candidate_title) < 120 and not candidate_title.lower().startswith(("http", "doi", "issn", "isbn")):
                    title = candidate_title

        doc.close()

        metadata: Dict[str, Any] = {
            "title": title,
            "author": author,
            "page_count": total_pages,
            "creation_date": creation_date,
        }

        processing_stats: Dict[str, Any] = {
            "total_pages": total_pages,
            "processed_pages": len(pages_data),
            "successful_text_pages": successful_text_pages,
            "empty_text_pages": empty_text_pages,
            "image_heavy_pages": image_heavy_pages,
            "failed_pages": failed_pages,
            "total_characters": len(raw_text),
            "total_words": len(raw_text.split()),
            "total_sentences": 0,
        }

        logger.info(
            "Extracted %d/%d pages (%d text, %d image-heavy) from '%s'",
            len(pages_data),
            total_pages,
            successful_text_pages,
            image_heavy_pages,
            title,
        )

        return {
            "raw_text": raw_text,
            "pages": page_texts,
            "pages_data": pages_data,
            "metadata": metadata,
            "processing_stats": processing_stats,
        }
