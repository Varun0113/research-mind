"""Advanced unit tests for TextCleaner non-content text filtering — Phase 6.

Validates that running headers, footers, ISBNs, DOIs, publisher metadata, author lists,
and non-content sentences are correctly identified and filtered out.
"""

import pytest

from app.nlp.cleaner import TextCleaner


@pytest.fixture
def cleaner() -> TextCleaner:
    """Return TextCleaner instance."""
    return TextCleaner()


class TestCleanerAdvanced:
    """Test suite for non-content text and metadata filtering."""

    def test_identifies_isbn_metadata_line(self, cleaner: TextCleaner) -> None:
        assert (
            cleaner.is_metadata_line(
                "INNOVATIVE APPROACHES IN TECHNOLOGY Bhumi Publishing ISBN 978-93-95847-58-2"
            )
            is True
        )

    def test_identifies_doi_line(self, cleaner: TextCleaner) -> None:
        assert cleaner.is_metadata_line("doi: 10.1016/j.jss.2021.110982") is True

    def test_identifies_copyright_line(self, cleaner: TextCleaner) -> None:
        assert (
            cleaner.is_metadata_line(
                "Copyright © 2024 Elsevier Inc. All rights reserved."
            )
            is True
        )

    def test_identifies_page_number_line(self, cleaner: TextCleaner) -> None:
        assert cleaner.is_metadata_line("Page 14 of 45") is True
        assert cleaner.is_metadata_line("123") is True

    def test_is_content_sentence_validates_prose(self, cleaner: TextCleaner) -> None:
        prose = "We propose a novel convolutional neural network architecture for medical image segmentation."
        assert cleaner.is_content_sentence(prose) is True

    def test_is_content_sentence_rejects_publisher_garbage(
        self, cleaner: TextCleaner
    ) -> None:
        garbage = "INNOVATIVE APPROACHES IN TECHNOLOGY Kavita T. Rangari Bhumi Publishing ISBN 978-93-95847"
        assert cleaner.is_content_sentence(garbage) is False

    def test_is_content_sentence_rejects_short_fragments(
        self, cleaner: TextCleaner
    ) -> None:
        assert cleaner.is_content_sentence("Short text.") is False

    def test_is_content_sentence_rejects_high_digit_ratio(
        self, cleaner: TextCleaner
    ) -> None:
        digits_line = (
            "12 34 56 78 90 12 34 56 78 90 123 456 789 012 345 678 901 234 567 890"
        )
        assert cleaner.is_content_sentence(digits_line) is False
