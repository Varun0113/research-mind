/**
 * TypeScript type definitions for Visualization Engine & Charts — Phase 5.
 * Rule TS-01: Zero `any` types.
 */

export type ChartType = 'word_freq' | 'keywords' | 'pos' | 'topics' | 'radar' | 'stats';

export interface WordFreqData {
  word: string;
  count: number;
}

export interface KeywordChartData {
  keyword: string;
  score: number;
}

export interface POSData {
  pos: string;
  count: number;
  percentage: number;
}

export interface TopicData {
  topic_id: number;
  topic_name: string;
  keywords: string[];
  weight: number;
}

export interface RadarData {
  metric: string;
  score: number;
  fullMark: number;
}

export interface StatsOverviewData {
  paper_id: string;
  title: string;
  page_count: number;
  word_count: number;
  sentence_count: number;
  unique_words: number;
  vocabulary_density: number;
  avg_word_length: number;
  processing_time_ms: number;
}

export interface ChartPayload<T = unknown> {
  paper_id: string;
  chart_type: ChartType;
  data: T;
}
