/**
 * Paper type definitions — Phase 2: PDF Processing.
 *
 * These interfaces match the Pydantic response models exactly.
 * Rule TS-01: No `any` types. All interfaces in src/types/.
 */

export interface DocumentProcessingStats {
  total_pages: number;
  processed_pages: number;
  successful_text_pages: number;
  empty_text_pages: number;
  image_heavy_pages: number;
  failed_pages: number;
  total_characters: number;
  total_words: number;
  total_sentences: number;
}

/** Metadata returned after a successful PDF upload or text submission. */
export interface PaperMeta {
  paper_id: string;
  filename: string;
  title: string;
  page_count: number;
  word_count: number;
  character_count: number;
  upload_time: string; // ISO 8601 datetime string
  status?: string;
  progress_percentage?: number;
  current_stage?: string;
  input_type?: 'pdf' | 'text';
  file_size_bytes?: number;
  document_stats?: DocumentProcessingStats;
}

/** Lightweight summary returned by GET /api/papers. */
export interface PaperSummary {
  paper_id: string;
  filename: string;
  title: string;
  page_count: number;
  word_count: number;
  upload_time: string;
  status?: string;
  progress_percentage?: number;
  current_stage?: string;
  input_type?: 'pdf' | 'text';
  file_size_bytes?: number;
  document_stats?: DocumentProcessingStats;
}

export interface ProcessingStatus {
  paper_id: string;
  status?: string;
  state: string;
  stage?: string;
  current_stage: string;
  progress?: number;
  progress_percentage: number;
  elapsed_time_seconds: number;
  estimated_remaining_seconds?: number | null;
  error_message?: string | null;
}

export interface PaperHistoryItem {
  event_type: string;
  description: string;
  timestamp: string;
}
