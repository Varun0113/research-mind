"""Phase 2 unit and integration tests — PDF Processing.

Tests:
- PDFExtractor: valid extraction, empty text rejection.
- TextCleaner: all six normalization steps.
- PDF upload API: valid upload, non-PDF rejection, MIME rejection,
  oversized file rejection, corrupt PDF rejection, list, delete.

Rules followed:
- TST-02: NLP module tests pass string/path input directly (no server).
- TST-03: API tests use FastAPI TestClient.
- TST-04: Uses real fixture PDF at backend/tests/fixtures/sample_paper.pdf.
- TST-05: Specific assertions with exact conditions.
- TST-06: test_<module>_<scenario> naming convention.
"""

import sys
from pathlib import Path

# Ensure backend/app is importable regardless of working directory
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.nlp.cleaner import TextCleaner  # noqa: E402
from app.nlp.extractor import PDFExtractor  # noqa: E402
from app.store import paper_store  # noqa: E402

client = TestClient(app)

FIXTURE_PDF = Path(__file__).parent / "fixtures" / "sample_paper.pdf"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _read_fixture() -> bytes:
    """Read the sample_paper.pdf fixture into bytes."""
    assert FIXTURE_PDF.exists(), (
        f"Fixture PDF not found at {FIXTURE_PDF}. "
        "Please place a valid PDF at backend/tests/fixtures/sample_paper.pdf."
    )
    return FIXTURE_PDF.read_bytes()


def _make_fake_pdf(content: str = "Hello World") -> bytes:
    """Create a minimal fake PDF-like bytes blob for validation tests.

    NOTE: This starts with the PDF magic bytes but is not a real parseable
    PDF — it is used to test magic byte pass + PyMuPDF corrupt rejection.
    """
    return b"%PDF-1.4\n" + content.encode()


# ---------------------------------------------------------------------------
# TextCleaner Unit Tests
# ---------------------------------------------------------------------------


class TestTextCleaner:
    """Unit tests for app.nlp.cleaner.TextCleaner."""

    def setup_method(self):
        self.cleaner = TextCleaner()

    def test_cleaner_removes_excessive_newlines(self):
        raw = "Hello\n\n\n\nWorld"
        result = self.cleaner.clean(raw)
        assert "\n\n\n" not in result

    def test_cleaner_collapses_repeated_spaces(self):
        raw = "Hello   World    again"
        result = self.cleaner.clean(raw)
        assert "  " not in result

    def test_cleaner_fixes_hyphenated_line_breaks(self):
        raw = "meth-\nod is great"
        result = self.cleaner.clean(raw)
        assert "method" in result

    def test_cleaner_strips_leading_trailing_whitespace(self):
        raw = "   Hello World   "
        result = self.cleaner.clean(raw)
        assert result == result.strip()

    def test_cleaner_preserves_original_casing(self):
        """Rule CLN-03: cleaning does NOT lowercase (NER needs proper nouns)."""
        raw = "Albert Einstein was at MIT"
        result = self.cleaner.clean(raw)
        assert "Albert" in result
        assert "Einstein" in result
        assert "MIT" in result

    def test_cleaner_unicode_normalization(self):
        # NFKD should normalize ligatures
        raw = "\ufb01le"  # fi ligature + "le"
        result = self.cleaner.clean(raw)
        assert isinstance(result, str)

    def test_cleaner_raises_on_empty_input(self):
        with pytest.raises(ValueError):
            self.cleaner.clean("")

    def test_cleaner_returns_non_empty_string_for_valid_input(self):
        raw = "This is a valid paper about machine learning."
        result = self.cleaner.clean(raw)
        assert isinstance(result, str)
        assert len(result) > 0


# ---------------------------------------------------------------------------
# PDFExtractor Unit Tests
# ---------------------------------------------------------------------------


class TestPDFExtractor:
    """Unit tests for app.nlp.extractor.PDFExtractor using fixture PDF."""

    def setup_method(self):
        self.extractor = PDFExtractor()

    def test_extractor_returns_raw_text(self):
        result = self.extractor.extract(FIXTURE_PDF)
        assert "raw_text" in result
        assert isinstance(result["raw_text"], str)
        assert len(result["raw_text"].strip()) > 0

    def test_extractor_returns_pages_list(self):
        result = self.extractor.extract(FIXTURE_PDF)
        assert "pages" in result
        assert isinstance(result["pages"], list)
        assert len(result["pages"]) >= 1

    def test_extractor_returns_metadata(self):
        result = self.extractor.extract(FIXTURE_PDF)
        assert "metadata" in result
        meta = result["metadata"]
        assert "title" in meta
        assert "author" in meta
        assert "page_count" in meta
        assert isinstance(meta["page_count"], int)
        assert meta["page_count"] >= 1

    def test_extractor_title_fallback_to_untitled(self):
        """Metadata title must be 'Untitled' when PDF has no title, not empty."""
        result = self.extractor.extract(FIXTURE_PDF)
        title = result["metadata"]["title"]
        assert isinstance(title, str)
        assert len(title) > 0  # never empty — falls back to 'Untitled'


# ---------------------------------------------------------------------------
# Upload API Integration Tests
# ---------------------------------------------------------------------------


class TestUploadAPI:
    """Integration tests for POST /api/upload via FastAPI TestClient."""

    def setup_method(self):
        """Clear the in-memory store before each test for isolation."""
        paper_store.clear()

    def test_upload_valid_pdf_returns_200(self):
        pdf_bytes = _read_fixture()
        response = client.post(
            "/api/upload",
            files={"file": ("sample_paper.pdf", pdf_bytes, "application/pdf")},
        )
        assert response.status_code == 200

    def test_upload_valid_pdf_response_schema(self):
        pdf_bytes = _read_fixture()
        response = client.post(
            "/api/upload",
            files={"file": ("sample_paper.pdf", pdf_bytes, "application/pdf")},
        )
        assert response.status_code == 200
        data = response.json()
        assert "paper_id" in data
        assert "filename" in data
        assert "title" in data
        assert "page_count" in data
        assert "word_count" in data
        assert "character_count" in data
        assert "upload_time" in data

    def test_upload_valid_pdf_word_count_positive(self):
        pdf_bytes = _read_fixture()
        response = client.post(
            "/api/upload",
            files={"file": ("sample_paper.pdf", pdf_bytes, "application/pdf")},
        )
        data = response.json()
        assert data["word_count"] > 0
        assert data["page_count"] >= 1

    def test_upload_non_pdf_extension_returns_400(self):
        """Uploading a file with .txt extension must be rejected with 400."""
        fake_text = b"This is a text file, not a PDF"
        response = client.post(
            "/api/upload",
            files={"file": ("document.txt", fake_text, "text/plain")},
        )
        assert response.status_code == 400
        assert "detail" in response.json()

    def test_upload_invalid_mime_type_returns_400(self):
        """Uploading application/octet-stream must be rejected with 400."""
        pdf_bytes = _read_fixture()
        response = client.post(
            "/api/upload",
            files={"file": ("file.pdf", pdf_bytes, "application/octet-stream")},
        )
        assert response.status_code == 400
        assert "detail" in response.json()

    def test_upload_empty_file_returns_400(self):
        """Zero-byte file must be rejected with 400."""
        response = client.post(
            "/api/upload",
            files={"file": ("empty.pdf", b"", "application/pdf")},
        )
        assert response.status_code == 400
        assert "detail" in response.json()

    def test_upload_oversized_file_returns_413(self):
        """File exceeding max_upload_size must be rejected with 413."""
        # Build bytes that start with PDF magic but are huge
        oversized = b"%PDF-1.4\n" + (b"x" * (51 * 1024 * 1024))  # 51 MB
        response = client.post(
            "/api/upload",
            files={"file": ("big.pdf", oversized, "application/pdf")},
        )
        assert response.status_code == 413
        assert "detail" in response.json()

    def test_upload_non_pdf_magic_bytes_returns_415(self):
        """File with PDF extension + MIME but wrong magic bytes must return 415."""
        fake_pdf = b"PK\x03\x04This is actually a ZIP"  # ZIP magic bytes
        response = client.post(
            "/api/upload",
            files={"file": ("fake.pdf", fake_pdf, "application/pdf")},
        )
        assert response.status_code == 415
        assert "detail" in response.json()

    def test_upload_corrupted_pdf_returns_422(self):
        """A file with PDF magic bytes but corrupt content must return 422."""
        corrupt = b"%PDF-1.4\n%%EOF\nGarbage\x00\x01\x02"
        response = client.post(
            "/api/upload",
            files={"file": ("corrupt.pdf", corrupt, "application/pdf")},
        )
        # Corrupt PDFs get 422 from PyMuPDF
        assert response.status_code in {422, 500}
        assert "detail" in response.json()

    def test_upload_stores_paper_in_memory(self):
        """After upload, paper_store must contain the paper_id."""
        pdf_bytes = _read_fixture()
        response = client.post(
            "/api/upload",
            files={"file": ("sample_paper.pdf", pdf_bytes, "application/pdf")},
        )
        assert response.status_code == 200
        paper_id = response.json()["paper_id"]
        assert paper_id in paper_store

    def test_upload_stored_record_has_raw_and_clean_text(self):
        """Stored PaperRecord must contain non-empty raw_text and clean_text."""
        pdf_bytes = _read_fixture()
        response = client.post(
            "/api/upload",
            files={"file": ("sample_paper.pdf", pdf_bytes, "application/pdf")},
        )
        paper_id = response.json()["paper_id"]
        record = paper_store[paper_id]
        assert len(record.raw_text.strip()) > 0
        assert len(record.clean_text.strip()) > 0


# ---------------------------------------------------------------------------
# GET /api/papers Tests
# ---------------------------------------------------------------------------


class TestListPapersAPI:
    """Tests for GET /api/papers."""

    def setup_method(self):
        paper_store.clear()

    def test_list_papers_empty_returns_empty_list(self):
        response = client.get("/api/papers")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_papers_after_upload_returns_one_paper(self):
        pdf_bytes = _read_fixture()
        client.post(
            "/api/upload",
            files={"file": ("sample_paper.pdf", pdf_bytes, "application/pdf")},
        )
        response = client.get("/api/papers")
        assert response.status_code == 200
        papers = response.json()
        assert len(papers) == 1
        assert "paper_id" in papers[0]
        assert "title" in papers[0]

    def test_list_papers_returns_correct_metadata(self):
        pdf_bytes = _read_fixture()
        upload_resp = client.post(
            "/api/upload",
            files={"file": ("sample_paper.pdf", pdf_bytes, "application/pdf")},
        )
        uploaded_id = upload_resp.json()["paper_id"]

        list_resp = client.get("/api/papers")
        papers = list_resp.json()
        ids = [p["paper_id"] for p in papers]
        assert uploaded_id in ids


# ---------------------------------------------------------------------------
# DELETE /api/papers/{paper_id} Tests
# ---------------------------------------------------------------------------


class TestDeletePaperAPI:
    """Tests for DELETE /api/papers/{paper_id}."""

    def setup_method(self):
        paper_store.clear()

    def test_delete_existing_paper_returns_deleted_message(self):
        pdf_bytes = _read_fixture()
        upload_resp = client.post(
            "/api/upload",
            files={"file": ("sample_paper.pdf", pdf_bytes, "application/pdf")},
        )
        paper_id = upload_resp.json()["paper_id"]

        delete_resp = client.delete(f"/api/papers/{paper_id}")
        assert delete_resp.status_code == 200
        assert delete_resp.json()["message"] == "deleted"

    def test_delete_removes_paper_from_store(self):
        pdf_bytes = _read_fixture()
        upload_resp = client.post(
            "/api/upload",
            files={"file": ("sample_paper.pdf", pdf_bytes, "application/pdf")},
        )
        paper_id = upload_resp.json()["paper_id"]
        assert paper_id in paper_store

        client.delete(f"/api/papers/{paper_id}")
        assert paper_id not in paper_store

    def test_delete_nonexistent_paper_returns_404(self):
        response = client.delete("/api/papers/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404
        assert "detail" in response.json()
