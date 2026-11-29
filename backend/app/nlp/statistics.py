"""Statistics Generator module — Phase 3.

Computes text metrics including word count, unique words, average sentence length,
reading time in minutes, and lexical diversity.
"""

from typing import List

from app.models.analysis import StatisticsResult


class TextStatistics:
    """Text Statistics Generator."""

    @staticmethod
    def generate_statistics(
        raw_text: str,
        clean_tokens: List[str],
        sentences: List[str],
        token_count: int,
        paragraph_count: int,
    ) -> StatisticsResult:
        """Calculate comprehensive text metrics.

        Args:
            raw_text: Original or cleaned raw text string.
            clean_tokens: List of processed clean tokens.
            sentences: List of extracted sentence strings.
            token_count: Total token count.
            paragraph_count: Paragraph count.

        Returns:
            StatisticsResult Pydantic model instance.
        """
        words = [w for w in raw_text.split() if w.strip()]
        word_count = len(words)
        unique_words = len(set([w.lower().strip(".,!?:;\"'()") for w in words]))

        sentence_count = len(sentences) or 1
        avg_sentence_length = round(word_count / sentence_count, 2)

        # Average reading speed ~200 words per minute
        reading_time_minutes = round(word_count / 200.0, 2)

        lexical_diversity = (
            round(unique_words / word_count, 4) if word_count > 0 else 0.0
        )

        return StatisticsResult(
            word_count=word_count,
            unique_words=unique_words,
            sentence_count=sentence_count,
            token_count=token_count,
            paragraph_count=paragraph_count,
            avg_sentence_length=avg_sentence_length,
            reading_time_minutes=reading_time_minutes,
            lexical_diversity=lexical_diversity,
        )
