/**
 * TypeScript type definitions for Chat Workspace — Phase 5 & Paper-Grounded RAG.
 * Rule TS-01: Zero `any` types.
 */

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  intent?: string;
  timestamp?: string;
  relevantContext?: string[];
  source_pages?: number[];
  source_sections?: string[];
  evidence_snippets?: string[];
  is_grounded?: boolean;
}

export interface ChatRequest {
  paper_id: string;
  query: string;
  history?: ChatMessage[];
}

export interface ChatResponse {
  paper_id: string;
  query: string;
  answer: string;
  intent: string;
  relevant_context: string[];
  source_pages?: number[];
  source_sections?: string[];
  evidence_snippets?: string[];
  is_grounded?: boolean;
}
