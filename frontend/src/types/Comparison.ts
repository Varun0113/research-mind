/**
 * Strict TypeScript Type Definitions for Phase 4 — Comparison Workspace & Similarity Engine.
 *
 * Rule TS-01: Zero `any` types.
 * Rule TS-02: Functional components / interfaces.
 */

export interface SimilarityScores {
  jaccard: number;
  cosine: number;
  semantic: number | null;
  is_semantic_used: boolean;
  overall: number;
  keyword_similarity?: number;
  topic_similarity?: number;
  entity_similarity?: number;
  pos_similarity?: number;
  vocabulary_overlap?: number;
  abstract_similarity?: number | null;
}

export interface KeywordComparison {
  shared_keywords: string[];
  unique_to_paper_1: string[];
  unique_to_paper_2: string[];
  overlap_percentage: number;
}

export interface EntityOverlapItem {
  label: string;
  shared_entities: string[];
  paper_1_count: number;
  paper_2_count: number;
  overlap_percentage: number;
}

export interface TopicAlignmentItem {
  topic_1_id: number;
  topic_1_keywords: string[];
  topic_2_id: number;
  topic_2_keywords: string[];
  alignment_score: number;
}

export interface POSComparisonItem {
  pos_tag: string;
  paper_1_count: number;
  paper_2_count: number;
  diff: number;
}

export interface StatisticsComparison {
  paper_1_word_count: number;
  paper_2_word_count: number;
  paper_1_sentence_count: number;
  paper_2_sentence_count: number;
  word_count_diff: number;
  sentence_count_diff: number;
}

export interface SectionComparisonItem {
  section_name: string;
  present_in_paper_1: boolean;
  present_in_paper_2: boolean;
}

export interface SummaryComparison {
  paper_1_summary: string;
  paper_2_summary: string;
}

export interface ComparisonResult {
  paper_1_id: string;
  paper_2_id: string;
  paper_1_title: string;
  paper_2_title: string;
  similarity_scores: SimilarityScores;
  keyword_comparison: KeywordComparison;
  entity_overlap: EntityOverlapItem[];
  topic_alignment: TopicAlignmentItem[];
  pos_comparison: POSComparisonItem[];
  statistics_comparison: StatisticsComparison;
  section_comparison: SectionComparisonItem[];
  summary_comparison: SummaryComparison;
  overall_score: number;
  shared_organizations?: string[];
  shared_authors?: string[];
  shared_locations?: string[];
  shared_technical_terms?: string[];
  shared_topics?: string[];
  unique_entities_paper_1?: string[];
  unique_entities_paper_2?: string[];
}

export interface ComparisonRequest {
  paper_id_1: string;
  paper_id_2: string;
}

