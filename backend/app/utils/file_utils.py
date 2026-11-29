"""Safe file utilities for PDF storage — Phase 2: PDF Processing.

Module responsibility: Provide safe, path-traversal-proof file operations
for saving and deleting uploaded PDFs. All paths are constructed using
paper_id only — never from user-supplied filenames (Rule PDF-02).
"""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def save_upload(paper_id: str, file_bytes: bytes, upload_dir: Path) -> Path:
    """Write uploaded PDF bytes to disk using the paper_id as the filename.

    The destination path is constructed solely from ``paper_id`` to prevent
    path traversal attacks. The user-supplied filename is never used in the
    path (Rule PDF-02).

    Args:
        paper_id: UUID string identifying this paper.
        file_bytes: Raw bytes of the uploaded PDF.
        upload_dir: Directory in which to save the file (from settings).

    Returns:
        The resolved Path of the saved file.

    Raises:
        OSError: If the file cannot be written (disk full, permissions, etc.).
    """
    dest: Path = upload_dir / f"{paper_id}.pdf"
    dest.write_bytes(file_bytes)
    logger.info("Saved PDF: %s (%d bytes)", dest, len(file_bytes))
    return dest


def delete_upload(paper_id: str, upload_dir: Path) -> bool:
    """Delete a previously saved PDF from disk.

    Args:
        paper_id: UUID string identifying the paper to remove.
        upload_dir: Directory containing uploaded PDFs.

    Returns:
        True if the file was found and deleted; False if it did not exist.
    """
    dest: Path = upload_dir / f"{paper_id}.pdf"
    if dest.exists():
        dest.unlink()
        logger.info("Deleted PDF: %s", dest)
        return True
    logger.warning("Delete called but file not found: %s", dest)
    return False


def get_upload_path(paper_id: str, upload_dir: Path) -> Path:
    """Return the expected filesystem path for a given paper_id.

    Args:
        paper_id: UUID string identifying the paper.
        upload_dir: Directory containing uploaded PDFs.

    Returns:
        The expected Path (may or may not exist on disk).
    """
    return upload_dir / f"{paper_id}.pdf"
