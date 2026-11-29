"""Tests for Extractive Sentence Integrity Validation.

Verifies strict rules:
- Reject fragments starting in the middle of sentences (e.g. 'capabilities are changing...', 'deepens, the scope...').
- Reject fragments with dangling unclosed brackets or starting with closing brackets (e.g. 'radar, and ground stations)...').
- Permit legitimate scientific terms (e.g., 'e.g.,', 'i.e.,', 'et al.', 'COVID-19', 'α-helix', 'mRNA').
- Check bracket balance parity.
- Contextual previous sentence continuity.
"""

import pytest

from app.nlp.sentence_validator import SentenceIntegrityValidator, sentence_validator


@pytest.fixture
def validator():
    return SentenceIntegrityValidator()


def test_valid_complete_sentences(validator):
    """Test standard complete research sentences are accepted."""
    sents = [
        "In physics and astronomy, AI's capabilities are changing the way scientists analyze and interpret large datasets.",
        "As AI models become more sophisticated and their integration with experimental data deepens, the scope of scientific discovery will expand beyond what is currently imaginable.",
        "Data assimilation allows AI to enhance diverse data sources (e.g., satellite, radar, and ground stations) to improve forecast accuracy.",
        "We propose a novel sparse attention mechanism that reduces quadratic memory complexity to linear.",
        "The model achieves an accuracy of 96.2% on the standard benchmark dataset.",
    ]
    for s in sents:
        is_valid, score, reason = validator.validate_sentence(s)
        assert is_valid is True, f"Expected valid for '{s}', got reason: {reason}"
        assert score >= 0.85


def test_scientific_lowercase_whitelist(validator):
    """Test legitimate scientific lowercase tokens are NOT falsely rejected."""
    sents = [
        "e.g., satellite and radar observations provide critical ground data.",
        "i.e., the parameter space is constrained by thermodynamic bounds.",
        "et al. demonstrated that deep neural networks outperform traditional heuristics.",
        "mRNA vaccine formulations require lipid nanoparticle encapsulation.",
        "α-synuclein aggregation is a hallmark pathology of Parkinson's disease.",
        "β-sheet secondary structures contribute to overall protein stability.",
        "COVID-19 genomic surveillance revealed widespread mutations.",
        "42% of participants demonstrated measurable antibody responses.",
    ]
    for s in sents:
        is_valid, score, reason = validator.validate_sentence(s)
        assert is_valid is True, f"Scientific lowercase term falsely rejected for '{s}': {reason}"


def test_reject_mid_sentence_fragments(validator):
    """Test exact bug trigger sentences from user prompt are rejected as fragments."""
    problem_fragments = [
        "capabilities are changing the way scientists analyze and interpret large datasets.",
        "deepens, the scope of scientific discovery will expand beyond what is currently imaginable.",
        "radar, and ground stations) to improve the accuracy of weather forecasts.",
        "and results show a marked improvement over prior baselines.",
        "because existing architectures suffer from severe bottleneck issues.",
        "which enables scalable training across distributed TPU clusters.",
        ", and furthermore the model generalizes effectively.",
        ") to enhance weather prediction accuracy.",
    ]
    for frag in problem_fragments:
        is_valid, score, reason = validator.validate_sentence(frag)
        assert is_valid is False, f"Expected rejection for fragment: '{frag}'"
        assert score < 0.70


def test_reject_unbalanced_brackets(validator):
    """Test sentences with unclosed brackets are rejected."""
    unbalanced = [
        "The system incorporates multi-modal sensor streams (including LiDAR and camera.",
        "We evaluated performance on standard benchmarks [ImageNet and CIFAR-100.",
        "Parameter values were set according to heuristics {alpha = 0.5.",
    ]
    for s in unbalanced:
        is_valid, score, reason = validator.validate_sentence(s)
        assert is_valid is False, f"Expected rejection for unbalanced brackets in '{s}'"


def test_reject_dangling_conjunctions(validator):
    """Test sentences starting with dangling conjunctions or continuation clauses are rejected."""
    dangling = [
        "And the proposed network achieves 92% precision.",
        "But further investigation is needed.",
        "Or rather, the parameter weights are initialized randomly.",
        "So that subsequent layers receive normalized activations.",
        "Yet despite these modifications, performance plateaued.",
    ]
    for s in dangling:
        is_valid, score, reason = validator.validate_sentence(s)
        assert is_valid is False, f"Expected rejection for dangling conjunction: '{s}'"


def test_continuity_with_previous_sentence(validator):
    """Test continuity check rejects fragments that clearly belong to the previous sentence."""
    prev = "In physics and astronomy, AI's"
    curr = "capabilities are changing the way scientists analyze and interpret large datasets."
    assert validator.is_continuation_of_previous(prev, curr) is True
