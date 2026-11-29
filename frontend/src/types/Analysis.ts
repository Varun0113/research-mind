/**
 * Analysis Type Definitions — ResearchMind NLP Studio.
 *
 * Phase 6 & Master Intelligence Enhancement:
 * - DocumentProcessingStats, EntityItem, ExtractedDiagram, SectionNode, FindingItem, ResultMetric schemas.
 * - Source traceability fields (source_page, source_section, extraction_reason) on RankedSentence.
 *
 * Rule TS-01: No `any` types. Strict typing.
 */

import { DocumentProcessingStats } from './Paper';

export interface KeywordItem {
  keyword: string;
  score: number;
}

export interface TopicItem {
  topic_id: number;
  keywords: string[];
  weight: number;
}

export interface WordFreqItem {
  word: string;
  count: number;
}

export interface StatisticsResult {
  word_count: number;
  unique_words: number;
  sentence_count: number;
  token_count: number;
  paragraph_count: number;
  avg_sentence_length: number;
  reading_time_minutes: number;
  lexical_diversity: number;
}

export interface AnalysisMetadata {
  paper_id: string;
  title: string;
  page_count: number;
  processing_time_ms: number;
  upload_timestamp: string;
}

// ─── Validated Normalized Entity Item ──────────────────────────────────────

export interface EntityItem {
  name: string;
  label: string;
  count: number;
  confidence: number;
  pages: number[];
  sections: string[];
}

// ─── Sentence Traceability & Extractive Summary ─────────────────────────────

/** A single sentence selected for the extractive summary with ranking & traceability metadata. */
export interface RankedSentence {
  /** 0-based original sentence position in the document. */
  sentence_index: number;
  /** TF-IDF rank (1 = highest relevance). */
  sentence_rank: number;
  /** Aggregated TF-IDF sentence weight. */
  summary_score: number;
  /** The extracted sentence text. */
  text: string;
  /** Exact source page number (1-indexed). */
  source_page: number;
  /** Source section category name. */
  source_section: string;
  /** Traceability reason/justification tag. */
  extraction_reason?: string;
  /** Research role category (e.g., RESULT, METHODOLOGY, OBJECTIVE). */
  category?: string;
  /** Sentence integrity confidence score (0.0 to 1.0). */
  sentence_integrity_score?: number;
  /** Status flag e.g., SUMMARY_OVER_FILTERED. */
  status_flag?: string;
}

// ─── Extractive Paper Overview Intelligence ────────────────────────────────

export interface OverviewSourceItem {
  text: string;
  source_section: string;
  source_page: number;
  category: string;
}

export interface PrimaryTopicInfo {
  primary_topic: string;
  secondary_topics: string[];
  research_domain: string;
}

export interface PaperOverview {
  main_topic: PrimaryTopicInfo;
  why_this_paper: OverviewSourceItem[];
  main_objective: OverviewSourceItem[];
  key_contributions: OverviewSourceItem[];
  main_findings: OverviewSourceItem[];
  conclusion: OverviewSourceItem[];
}

/** Rich extractive summary with sentence-level scoring and ranking metadata. */
export interface ExtractedSummary {
  /** Full joined summary text. All sentences taken from original document. */
  summary_text: string;
  /** Individual selected sentences with rank metadata. */
  selected_sentences: RankedSentence[];
  /** Number of summary sentences. */
  sentence_count: number;
  /** Summarizer processing time in ms. */
  processing_time_ms: number;
  /** Algorithm used (e.g., 'tfidf-diversity'). */
  algorithm: string;
  /** Summary depth mode ('short', 'detailed', 'comprehensive', 'auto'). */
  summary_mode?: string;
  /** Document sections represented in summary. */
  sections_covered?: string[];
  /** Page range strings represented in summary. */
  page_ranges_covered?: string[];
}

// ─── Visual Diagram Extraction Types ───────────────────────────────────────

/** Extracted visual figure/diagram artifact from PDF. */
export interface ExtractedDiagram {
  diagram_id: string;
  paper_id: string;
  page_number: number;
  caption: string;
  diagram_type: string;
  confidence: number;
  image_url: string;
  image_path: string;
  width: number;
  height: number;
  extraction_method?: string;
}

// ─── Paper Structure & Document Tree Types ─────────────────────────────────

/** Hierarchical section tree node in paper document structure. */
export interface SectionNode {
  section_id: string;
  title: string;
  section_category: string;
  level: number;
  page_number: number;
  word_count: number;
  content_excerpt: string;
  children: SectionNode[];
}

// ─── Key Findings & Results Metrics Types ──────────────────────────────────

/** Extracted key research finding or problem/solution statement. */
export interface FindingItem {
  finding_id: string;
  sentence_text: string;
  category: string;
  source_page: number;
  source_section: string;
  importance_score: number;
}

/** Quantitative experimental result or performance metric. */
export interface ResultMetric {
  metric_name: string;
  metric_value: string;
  sentence_text: string;
  source_page: number;
  source_section: string;
}

// ─── Architecture & Conclusion Types ───────────────────────────────────────

export interface ArchitectureSection {
  title: string;
  section: string;
  page_number: number;
  paragraph: string;
  confidence: number;
}

export interface ArchitectureAnalysis {
  sections: ArchitectureSection[];
  has_architecture: boolean;
  diagram_descriptions: string[];
  processing_time_ms: number;
}

export interface ConclusionSection {
  section_key: string;
  content: string;
  word_count: number;
}

export interface ConclusionAnalysis {
  conclusion: string;
  future_scope: string;
  limitations: string;
  research_contribution: string;
  main_takeaways: string[];
  top_key_points: string[];
  keywords_from_conclusion: string[];
  has_conclusion: boolean;
  detected_sections: ConclusionSection[];
  processing_time_ms: number;
}

// ─── Core Analysis Result ───────────────────────────────────────────────────

export interface AnalysisResult {
  paper_id: string;
  title: string;
  page_count: number;
  word_count: number;
  sentence_count: number;
  token_count: number;
  summary: string;
  keywords: KeywordItem[];
  entities: Record<string, string[]>;
  pos_distribution: Record<string, number>;
  topics: TopicItem[];
  top_words: WordFreqItem[];
  statistics: StatisticsResult;
  sections: Record<string, string>;
  metadata: AnalysisMetadata;
  processing_time_ms: number;
  // Master Intelligence fields
  document_stats?: DocumentProcessingStats;
  rich_entities?: EntityItem[];
  extracted_summary?: ExtractedSummary;
  architecture_analysis?: ArchitectureAnalysis;
  conclusion_analysis?: ConclusionAnalysis;
  diagrams?: ExtractedDiagram[];
  document_structure?: SectionNode[];
  findings?: FindingItem[];
  results_and_metrics?: ResultMetric[];
  summary_config?: Record<string, unknown>;
  paper_overview?: PaperOverview;
}
