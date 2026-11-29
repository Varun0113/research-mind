/**
 * Typed Axios API service — Phase 5: Chat, Export, and Visualizations.
 *
 * All backend communication goes through this module.
 * Rule TS-03: No component or hook uses fetch() or axios directly.
 * Phase 2 adds: uploadPaper, listPapers, deletePaper.
 * Phase 3 adds: getAnalysis.
 * Phase 4 adds: comparePapers.
 * Phase 5 adds: askQuestion, exportAnalysis, getVisualization.
 */

import axios, { AxiosProgressEvent } from 'axios';
import { AnalysisResult } from '../types/Analysis';
import { ChatMessage, ChatResponse } from '../types/Chat';
import { ComparisonResult } from '../types/Comparison';
import { ExportFormat } from '../types/Export';
import { PaperHistoryItem, PaperMeta, PaperSummary, ProcessingStatus } from '../types/Paper';
import { ChartPayload, ChartType } from '../types/Visualization';

// ─── Axios instance ───────────────────────────────────────────────────────────

const rawBaseUrl =
  import.meta.env.VITE_API_BASE_URL ||
  (import.meta.env.VITE_API_URL
    ? `${import.meta.env.VITE_API_URL.replace(/\/+$/, '')}/api`
    : 'http://localhost:8000/api');

const normalizedBaseUrl = rawBaseUrl.endsWith('/api')
  ? rawBaseUrl
  : `${rawBaseUrl.replace(/\/+$/, '')}/api`;

const api = axios.create({
  baseURL: normalizedBaseUrl,
  timeout: 60000,
});

// ─── Health Check (Phase 1) ───────────────────────────────────────────────────

/** Check backend health status. */
export const checkHealth = async (): Promise<{ status: string }> => {
  const response = await api.get<{ status: string }>('/health');
  return response.data;
};

// ─── Upload & Documents (Phase 2 & Enhancements) ──────────────────────────────

/**
 * Upload a single PDF file to POST /api/upload.
 */
export const uploadPaper = async (
  file: File,
  onProgress?: (percentage: number) => void,
): Promise<PaperMeta> => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await api.post<PaperMeta>('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (event: AxiosProgressEvent) => {
      if (onProgress && event.total) {
        const pct = Math.round((event.loaded / event.total) * 100);
        onProgress(pct);
      }
    },
  });

  return response.data;
};

/**
 * Submit pasted text document to POST /api/analyze-text.
 */
export const analyzeText = async (
  title: string | null,
  text: string
): Promise<PaperMeta> => {
  const response = await api.post<PaperMeta>('/analyze-text', { title, text });
  return response.data;
};

/**
 * Poll background status from GET /api/status/{paperId}.
 */
export const getProcessingStatus = async (paperId: string): Promise<ProcessingStatus> => {
  const response = await api.get<ProcessingStatus>(`/status/${paperId}`);
  return response.data;
};

/**
 * Poll analysis processing status from GET /api/analysis/status/{paperId}.
 */
export const getAnalysisStatus = async (paperId: string): Promise<ProcessingStatus> => {
  const response = await api.get<ProcessingStatus>(`/analysis/status/${paperId}`);
  return response.data;
};


/**
 * Rename paper title via PATCH /api/papers/{paperId}.
 */
export const renamePaper = async (paperId: string, title: string): Promise<PaperMeta> => {
  const response = await api.patch<PaperMeta>(`/papers/${paperId}`, { title });
  return response.data;
};

/**
 * Download original PDF/text file via GET /api/papers/{paperId}/download.
 */
export const downloadOriginalPdf = async (paperId: string, fallbackFilename: string): Promise<void> => {
  const response = await api.get<Blob>(`/papers/${paperId}/download`, {
    responseType: 'blob',
  });
  const url = window.URL.createObjectURL(response.data);
  const a = document.createElement('a');
  a.href = url;
  a.download = fallbackFilename;
  document.body.appendChild(a);
  a.click();
  window.URL.revokeObjectURL(url);
  document.body.removeChild(a);
};

/**
 * Fetch paper process history log from GET /api/papers/{paperId}/history.
 */
export const getPaperHistory = async (paperId: string): Promise<PaperHistoryItem[]> => {
  const response = await api.get<PaperHistoryItem[]>(`/papers/${paperId}/history`);
  return response.data;
};

/**
 * Retrieve the list of all uploaded papers from GET /api/papers.
 */
export const listPapers = async (): Promise<PaperSummary[]> => {
  const response = await api.get<PaperSummary[]>('/papers');
  return response.data;
};

/**
 * Delete a paper from the backend store and disk.
 */
export const deletePaper = async (paperId: string): Promise<void> => {
  await api.delete(`/papers/${paperId}`);
};

/**
 * Bulk delete multiple papers in a single request via DELETE /api/papers.
 */
export const bulkDeletePapers = async (
  paperIds: string[]
): Promise<{ deleted_ids: string[]; failed_ids: string[]; message: string }> => {
  const response = await api.delete<{ deleted_ids: string[]; failed_ids: string[]; message: string }>(
    '/papers',
    { data: { paper_ids: paperIds } }
  );
  return response.data;
};

/**
 * Delete all uploaded papers and clear all caches via DELETE /api/papers/all.
 */
export const deleteAllPapers = async (): Promise<{
  deleted_ids: string[];
  failed_ids: string[];
  message: string;
}> => {
  const response = await api.delete<{
    deleted_ids: string[];
    failed_ids: string[];
    message: string;
  }>('/papers/all');
  return response.data;
};


// ─── Analytics (Phase 3) ──────────────────────────────────────────────────────

/**
 * Retrieve complete NLP analysis for a given paper ID from GET /api/analysis/{paperId}.
 */
export const getAnalysis = async (paperId: string): Promise<AnalysisResult> => {
  const response = await api.get<AnalysisResult>(`/analysis/${paperId}`);
  return response.data;
};

/**
 * Force re-analyzing a paper from its stored record via POST /api/analysis/{paperId}/reanalyze.
 */
export const reanalyzePaper = async (paperId: string): Promise<AnalysisResult> => {
  const response = await api.post<AnalysisResult>(`/analysis/${paperId}/reanalyze`);
  return response.data;
};


// ─── Comparison (Phase 4) ─────────────────────────────────────────────────────

/**
 * Execute paper comparison between paperId1 and paperId2 via POST /api/compare.
 */
export const comparePapers = async (
  paperId1: string,
  paperId2: string
): Promise<ComparisonResult> => {
  const response = await api.post<ComparisonResult>('/compare', {
    paper_id_1: paperId1,
    paper_id_2: paperId2,
  });
  return response.data;
};

// ─── Chat (Phase 5) ───────────────────────────────────────────────────────────

/**
 * Send a question to the paper assistant via POST /api/chat.
 */
export const askQuestion = async (
  paperId: string,
  query: string,
  history: ChatMessage[] = []
): Promise<ChatResponse> => {
  const response = await api.post<ChatResponse>('/chat', {
    paper_id: paperId,
    query,
    history,
  });
  return response.data;
};

// ─── Export (Phase 5) ─────────────────────────────────────────────────────────

/**
 * Download analysis report file blob via GET /api/export/{paperId}?format=...
 */
export const exportAnalysis = async (
  paperId: string,
  format: ExportFormat = 'pdf',
  includeComparison = false
): Promise<Blob> => {
  const response = await api.get<Blob>(`/export/${paperId}`, {
    params: { format, include_comparison: includeComparison },
    responseType: 'blob',
  });
  return response.data;
};

// ─── Visualization (Phase 5) ──────────────────────────────────────────────────

/**
 * Retrieve chart-ready JSON data via GET /api/visualize/{paperId}?chart=...
 */
export const getVisualization = async <T = unknown>(
  paperId: string,
  chart: ChartType = 'word_freq'
): Promise<ChartPayload<T>> => {
  const response = await api.get<ChartPayload<T>>(`/visualize/${paperId}`, {
    params: { chart },
  });
  return response.data;
};

export default api;

