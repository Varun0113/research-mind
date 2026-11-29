/**
 * PapersContext — Global state for uploaded papers, analysis cache, comparison cache, chat, and export — Phase 5.
 *
 * Manages list of uploaded papers, active paper selection, analysis cache, comparison cache,
 * chat conversation history per paper, and export download handling.
 *
 * Rule TS-01: No `any` types.
 * Rule TS-02: Functional components only.
 */

import axios from 'axios';
import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
} from 'react';

import {
  analyzeText,
  askQuestion,
  comparePapers,
  exportAnalysis,
  getAnalysis,
  getProcessingStatus,
  listPapers,
  renamePaper as apiRenamePaper,
  reanalyzePaper as apiReanalyzePaper,
  bulkDeletePapers as apiBulkDeletePapers,
  deleteAllPapers as apiDeleteAllPapers,
} from '../services/api';


import { AnalysisResult } from '../types/Analysis';
import { ChatMessage, ChatResponse } from '../types/Chat';
import { ComparisonResult } from '../types/Comparison';
import { ExportFormat } from '../types/Export';
import { PaperMeta, ProcessingStatus } from '../types/Paper';

// ─── Context Shape ────────────────────────────────────────────────────────────

interface PapersContextType {
  /** All uploaded papers known to the frontend. */
  papers: PaperMeta[];
  /** UUID of the currently selected/viewed paper; null if none. */
  activePaperId: string | null;
  /** Real-time processing status of currently processing paper. */
  activeProcessingStatus: ProcessingStatus | null;
  /** Add a newly uploaded paper to the list. */
  addPaper: (paper: PaperMeta) => void;
  /** Submit pasted text document for analysis. */
  submitText: (title: string | null, text: string) => Promise<PaperMeta | null>;
  /** Rename an existing paper title. */
  updatePaperTitle: (paperId: string, newTitle: string) => Promise<boolean>;
  /** Remove a paper from the list (e.g. after DELETE /api/papers/{id}). */
  removePaper: (paperId: string) => void;
  /** Bulk remove multiple papers from backend and state. */
  removeBulkPapers: (paperIds: string[]) => Promise<boolean>;
  /** Delete all papers from backend and state. */
  removeAllPapers: () => Promise<boolean>;
  /** Set the active paper for analysis/visualization/download pages. */
  setActivePaper: (paperId: string) => void;


  // Phase 3 Extensions
  /** In-memory cache of analysis results keyed by paperId. */
  analysisCache: Record<string, AnalysisResult>;
  /** Indicates whether an analysis request is in progress. */
  analysisLoading: boolean;
  /** Analysis status state. */
  analysisStatus: 'idle' | 'loading' | 'success' | 'error';
  /** Error message string if analysis failed, otherwise null. */
  analysisError: string | null;
  /** Currently active paper's AnalysisResult, if loaded. */
  activeAnalysis: AnalysisResult | null;
  /** Fetch analysis result for a given paperId (uses cache if present). */
  fetchAnalysis: (paperId: string) => Promise<AnalysisResult | null>;
  /** Force re-analyzing a paper from scratch, updating cache. */
  reanalyzePaper: (paperId: string) => Promise<AnalysisResult | null>;


  // Phase 4 Extensions
  /** In-memory cache of comparison results keyed by `id1_id2`. */
  comparisonCache: Record<string, ComparisonResult>;
  /** Tuple of selected paper IDs for comparison workspace [paper1, paper2]. */
  selectedComparisonPapers: [string | null, string | null];
  /** Set selected papers for comparison workspace. */
  setSelectedComparisonPapers: (papers: [string | null, string | null]) => void;
  /** Comparison loading state. */
  comparisonLoading: boolean;
  /** Comparison status state. */
  comparisonStatus: 'idle' | 'loading' | 'success' | 'error';
  /** Error message string if comparison failed, otherwise null. */
  comparisonError: string | null;
  /** Currently active comparison result, if available. */
  activeComparison: ComparisonResult | null;
  /** Run or fetch comparison between two papers (never recomputes if cached). */
  fetchComparison: (paperId1: string, paperId2: string) => Promise<ComparisonResult | null>;

  // Phase 5 Extensions: Chat State
  /** Chat history messages keyed by paperId. */
  chatHistory: Record<string, ChatMessage[]>;
  /** Chat loading state. */
  chatLoading: boolean;
  /** Chat error state. */
  chatError: string | null;
  /** Send a question to the assistant for a paper context. */
  sendChatMessage: (paperId: string, query: string) => Promise<ChatResponse | null>;
  /** Clear conversation history for a paper. */
  clearChatHistory: (paperId: string) => void;

  // Phase 5 Extensions: Export State
  /** Export loading state. */
  exportLoading: boolean;
  /** Export stage progress text (e.g. "Preparing report...", "Generating PDF...", "Downloading..."). */
  exportStage: string | null;
  /** Export error state. */
  exportError: string | null;
  /** Trigger file download for a paper. */
  downloadExport: (paperId: string, format: ExportFormat, includeComparison?: boolean) => Promise<void>;
}

// ─── Default context value ───────────────────────────────────────────────────

const PapersContext = createContext<PapersContextType>({
  papers: [],
  activePaperId: null,
  activeProcessingStatus: null,
  addPaper: () => undefined,
  submitText: async () => null,
  updatePaperTitle: async () => false,
  removePaper: () => undefined,
  removeBulkPapers: async () => false,
  removeAllPapers: async () => false,
  setActivePaper: () => undefined,

  analysisCache: {},
  analysisLoading: false,
  analysisStatus: 'idle',
  analysisError: null,
  activeAnalysis: null,
  fetchAnalysis: async () => null,
  reanalyzePaper: async () => null,
  comparisonCache: {},

  selectedComparisonPapers: [null, null],
  setSelectedComparisonPapers: () => undefined,
  comparisonLoading: false,
  comparisonStatus: 'idle',
  comparisonError: null,
  activeComparison: null,
  fetchComparison: async () => null,
  chatHistory: {},
  chatLoading: false,
  chatError: null,
  sendChatMessage: async () => null,
  clearChatHistory: () => undefined,
  exportLoading: false,
  exportStage: null,
  exportError: null,
  downloadExport: async () => undefined,
});


// ─── LocalStorage key ────────────────────────────────────────────────────────

const STORAGE_KEY = 'researchmind_papers';

function loadFromStorage(): PaperMeta[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    return JSON.parse(raw) as PaperMeta[];
  } catch {
    return [];
  }
}

function saveToStorage(papers: PaperMeta[]): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(papers));
  } catch {
    // Silent fallback if storage is unavailable
  }
}

// ─── Provider ────────────────────────────────────────────────────────────────

interface PapersProviderProps {
  children: React.ReactNode;
}

export const PapersProvider: React.FC<PapersProviderProps> = ({ children }) => {
  const [papers, setPapers] = useState<PaperMeta[]>(loadFromStorage);
  const [activePaperId, setActivePaperId] = useState<string | null>(null);
  const [activeProcessingStatus, setActiveProcessingStatus] = useState<ProcessingStatus | null>(null);

  // Analysis State
  const [analysisCache, setAnalysisCache] = useState<Record<string, AnalysisResult>>({});
  const [analysisLoading, setAnalysisLoading] = useState<boolean>(false);
  const [analysisStatus, setAnalysisStatus] = useState<
    'idle' | 'loading' | 'success' | 'error'
  >('idle');
  const [analysisError, setAnalysisError] = useState<string | null>(null);

  // Comparison State (Phase 4)
  const [comparisonCache, setComparisonCache] = useState<Record<string, ComparisonResult>>({});
  const [selectedComparisonPapers, setSelectedComparisonPapers] = useState<
    [string | null, string | null]
  >([null, null]);
  const [comparisonLoading, setComparisonLoading] = useState<boolean>(false);
  const [comparisonStatus, setComparisonStatus] = useState<
    'idle' | 'loading' | 'success' | 'error'
  >('idle');
  const [comparisonError, setComparisonError] = useState<string | null>(null);

  // Chat State (Phase 5)
  const [chatHistory, setChatHistory] = useState<Record<string, ChatMessage[]>>({});
  const [chatLoading, setChatLoading] = useState<boolean>(false);
  const [chatError, setChatError] = useState<string | null>(null);

  // Export State (Phase 5)
  const [exportLoading, setExportLoading] = useState<boolean>(false);
  const [exportStage, setExportStage] = useState<string | null>(null);
  const [exportError, setExportError] = useState<string | null>(null);


  // Fetch all papers on mount to sync backend and localStorage state
  useEffect(() => {
    listPapers()
      .then((serverPapers) => {
        if (serverPapers && serverPapers.length > 0) {
          setPapers((prev) => {
            const merged: PaperMeta[] = serverPapers.map((sp) => {
              const existing = prev.find((p) => p.paper_id === sp.paper_id);
              return {
                paper_id: sp.paper_id,
                filename: sp.filename,
                title: sp.title,
                page_count: sp.page_count,
                word_count: sp.word_count,
                character_count: existing?.character_count ?? sp.word_count * 5,
                upload_time: sp.upload_time,
                status: sp.status,
                progress_percentage: sp.progress_percentage,
                current_stage: sp.current_stage,
                input_type: sp.input_type,
                file_size_bytes: sp.file_size_bytes,
              };
            });
            saveToStorage(merged);
            return merged;
          });
        }
      })
      .catch(() => {
        // Backend offline or unreachable
      });
  }, []);


  // Sync to localStorage whenever papers list changes
  useEffect(() => {
    saveToStorage(papers);
  }, [papers]);

  // Auto-fetch analysis for completed papers to populate analysisCache for live statistics
  useEffect(() => {
    papers.forEach((p) => {
      if (
        p.paper_id &&
        !analysisCache[p.paper_id] &&
        (!p.status || p.status === 'Completed' || p.status === 'COMPLETED')
      ) {
        getAnalysis(p.paper_id)
          .then((res) => {
            if (res && res.title) {
              setAnalysisCache((prev) => ({ ...prev, [p.paper_id]: res }));
            }
          })
          .catch(() => {});
      }
    });
  }, [papers, analysisCache]);


  // Background status polling loop for any papers in 'Processing' state
  useEffect(() => {
    const processingPapers = papers.filter(
      (p) =>
        p.status === 'Processing' ||
        p.status === 'PROCESSING' ||
        p.status === 'Queued' ||
        p.status === 'QUEUED'
    );

    if (processingPapers.length === 0) {
      setActiveProcessingStatus(null);
      return;
    }

    const interval = setInterval(async () => {
      for (const p of processingPapers) {
        try {
          const st = await getProcessingStatus(p.paper_id);
          setActiveProcessingStatus(st);

          const isDone =
            st.state === 'Completed' ||
            st.state === 'Failed' ||
            st.status === 'COMPLETED' ||
            st.status === 'FAILED';

          setPapers((prev) =>
            prev.map((item) =>
              item.paper_id === p.paper_id
                ? {
                    ...item,
                    status: st.state || (st.status === 'COMPLETED' ? 'Completed' : 'Processing'),
                    progress_percentage: st.progress_percentage ?? st.progress ?? 100,
                    current_stage: st.current_stage || st.stage || 'Processing',
                  }
                : item
            )
          );

          if (isDone && activePaperId === p.paper_id) {
            fetchAnalysis(p.paper_id);
          }
        } catch {
          // Silent catch for polling error
        }
      }
    }, 2000);

    return () => clearInterval(interval);
  }, [papers, activePaperId]);

  const addPaper = useCallback((paper: PaperMeta) => {
    setPapers((prev) => {
      if (prev.some((p) => p.paper_id === paper.paper_id)) return prev;
      return [...prev, paper];
    });
  }, []);

  const submitText = useCallback(async (title: string | null, text: string): Promise<PaperMeta | null> => {
    try {
      const meta = await analyzeText(title, text);
      addPaper(meta);
      return meta;
    } catch {
      return null;
    }
  }, [addPaper]);

  const updatePaperTitle = useCallback(async (paperId: string, newTitle: string): Promise<boolean> => {
    try {
      const updated = await apiRenamePaper(paperId, newTitle);
      setPapers((prev) =>
        prev.map((p) => (p.paper_id === paperId ? { ...p, title: updated.title } : p))
      );
      setAnalysisCache((prev) => {
        if (prev[paperId]) {
          return {
            ...prev,
            [paperId]: { ...prev[paperId], title: updated.title },
          };
        }
        return prev;
      });
      return true;
    } catch {
      return false;
    }
  }, []);

  const removePaper = useCallback((paperId: string) => {
    setPapers((prev) => prev.filter((p) => p.paper_id !== paperId));
    setActivePaperId((prev) => (prev === paperId ? null : prev));
    setAnalysisCache((prev) => {
      const copy = { ...prev };
      delete copy[paperId];
      return copy;
    });
    setChatHistory((prev) => {
      const copy = { ...prev };
      delete copy[paperId];
      return copy;
    });
  }, []);

  const removeBulkPapers = useCallback(async (paperIds: string[]): Promise<boolean> => {
    try {
      const res = await apiBulkDeletePapers(paperIds);
      const deletedSet = new Set(res.deleted_ids);

      setPapers((prev) => prev.filter((p) => !deletedSet.has(p.paper_id)));
      setActivePaperId((prev) => (prev && deletedSet.has(prev) ? null : prev));
      setAnalysisCache((prev) => {
        const copy = { ...prev };
        res.deleted_ids.forEach((id) => delete copy[id]);
        return copy;
      });
      setComparisonCache((prev) => {
        const copy = { ...prev };
        Object.keys(copy).forEach((key) => {
          if (res.deleted_ids.some((id) => key.includes(id))) {
            delete copy[key];
          }
        });
        return copy;
      });
      setChatHistory((prev) => {
        const copy = { ...prev };
        res.deleted_ids.forEach((id) => delete copy[id]);
        return copy;
      });
      return true;
    } catch {
      return false;
    }
  }, []);

  const removeAllPapers = useCallback(async (): Promise<boolean> => {
    try {
      await apiDeleteAllPapers();
      setPapers([]);
      setActivePaperId(null);
      setAnalysisCache({});
      setComparisonCache({});
      setChatHistory({});
      return true;
    } catch {
      return false;
    }
  }, []);


  const fetchAnalysis = useCallback(
    async (paperId: string): Promise<AnalysisResult | null> => {
      if (analysisCache[paperId]) {
        setAnalysisStatus('success');
        setAnalysisError(null);
        return analysisCache[paperId];
      }

      // Check if paper is still processing — do not call GET /api/analysis/{paperId} if processing
      const targetPaper = papers.find((p) => p.paper_id === paperId);
      if (
        targetPaper &&
        (targetPaper.status === 'Processing' ||
          targetPaper.status === 'PROCESSING' ||
          targetPaper.status === 'Queued' ||
          targetPaper.status === 'QUEUED')
      ) {
        setAnalysisLoading(true);
        setAnalysisStatus('loading');
        setAnalysisError(null);
        return null;
      }

      setAnalysisLoading(true);
      setAnalysisStatus('loading');
      setAnalysisError(null);

      try {
        const result = await getAnalysis(paperId);
        if (result && 'status' in (result as any) && (result as any).status === 'PROCESSING') {
          return null;
        }

        setAnalysisCache((prev) => ({ ...prev, [paperId]: result }));
        setAnalysisStatus('success');
        setAnalysisLoading(false);
        return result;
      } catch (err: unknown) {
        let msg = 'Unable to load analysis.';
        if (axios.isAxiosError(err)) {
          if (!err.response) {
            msg = 'Backend API is unavailable. Please verify the ResearchMind backend is running.';
          } else if (err.response.status === 404) {
            msg = 'Paper not found on server. It may have been deleted or the session was restarted.';
          } else if (err.response.status === 422) {
            msg = 'Analysis failed for this paper. The document may be corrupted or contain unsupported formatting.';
          } else if (err.message && err.message.includes('timeout')) {
            msg = 'Large research paper is taking additional processing time. Check progress bar above.';
          }
        } else if (err instanceof Error) {
          msg = err.message.includes('timeout')
            ? 'Large research paper is taking additional processing time. Check progress bar above.'
            : 'Unable to load analysis. The document may still be processing or corrupt.';
        }
        setAnalysisError(msg);
        setAnalysisStatus('error');
        setAnalysisLoading(false);
        return null;
      }
    },
    [analysisCache, papers]
  );


  const fetchComparison = useCallback(
    async (paperId1: string, paperId2: string): Promise<ComparisonResult | null> => {
      const cacheKey1 = `${paperId1}_${paperId2}`;
      const cacheKey2 = `${paperId2}_${paperId1}`;

      if (comparisonCache[cacheKey1]) {
        setComparisonStatus('success');
        setComparisonError(null);
        return comparisonCache[cacheKey1];
      }
      if (comparisonCache[cacheKey2]) {
        setComparisonStatus('success');
        setComparisonError(null);
        return comparisonCache[cacheKey2];
      }

      setComparisonLoading(true);
      setComparisonStatus('loading');
      setComparisonError(null);

      try {
        const result = await comparePapers(paperId1, paperId2);
        setComparisonCache((prev) => ({
          ...prev,
          [cacheKey1]: result,
          [cacheKey2]: result,
        }));
        setComparisonStatus('success');
        setComparisonLoading(false);
        return result;
      } catch (err: unknown) {
        const msg =
          err instanceof Error ? err.message : 'Failed to execute paper comparison.';
        setComparisonError(msg);
        setComparisonStatus('error');
        setComparisonLoading(false);
        return null;
      }
    },
    [comparisonCache]
  );

  const sendChatMessage = useCallback(
    async (paperId: string, query: string): Promise<ChatResponse | null> => {
      if (!paperId || !query.trim()) return null;

      const userMsg: ChatMessage = {
        role: 'user',
        content: query,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };

      setChatHistory((prev) => ({
        ...prev,
        [paperId]: [...(prev[paperId] || []), userMsg],
      }));

      setChatLoading(true);
      setChatError(null);

      try {
        const currentHist = chatHistory[paperId] || [];
        const response = await askQuestion(paperId, query, currentHist);

        const assistantMsg: ChatMessage = {
          role: 'assistant',
          content: response.answer,
          intent: response.intent,
          relevantContext: response.relevant_context,
          source_pages: response.source_pages,
          source_sections: response.source_sections,
          evidence_snippets: response.evidence_snippets,
          is_grounded: response.is_grounded,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        };

        setChatHistory((prev) => ({
          ...prev,
          [paperId]: [...(prev[paperId] || []), assistantMsg],
        }));

        setChatLoading(false);
        return response;
      } catch (err: unknown) {
        const msg =
          err instanceof Error ? err.message : 'Failed to retrieve answer from assistant.';
        setChatError(msg);
        setChatLoading(false);
        return null;
      }
    },
    [chatHistory]
  );

  const clearChatHistory = useCallback((paperId: string) => {
    setChatHistory((prev) => ({
      ...prev,
      [paperId]: [],
    }));
  }, []);

  const downloadExport = useCallback(
    async (paperId: string, format: ExportFormat, includeComparison = false): Promise<void> => {
      setExportLoading(true);
      setExportError(null);
      setExportStage('Preparing report...');

      try {
        if (!analysisCache[paperId]) {
          setExportStage('Generating paper analysis...');
          await fetchAnalysis(paperId);
        }

        setExportStage(`Generating ${format.toUpperCase()} report...`);
        const blob = await exportAnalysis(paperId, format, includeComparison);

        setExportStage('Downloading...');
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        const safeExt = format === 'docx' ? 'docx' : format === 'json' ? 'json' : format === 'csv' ? 'csv' : 'pdf';
        a.download = `researchmind_report_${paperId.slice(0, 8)}.${safeExt}`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      } catch (err: unknown) {
        let msg = 'Failed to download report.';
        if (axios.isAxiosError(err)) {
          const resData = err.response?.data;
          if (resData instanceof Blob) {
            try {
              const text = await resData.text();
              const parsed = JSON.parse(text);
              msg = parsed.detail || msg;
            } catch {
              msg = err.message || msg;
            }
          } else if (typeof resData === 'object' && resData !== null && 'detail' in resData) {
            msg = String((resData as { detail: unknown }).detail);
          } else {
            msg = err.message || msg;
          }
        } else if (err instanceof Error) {
          msg = err.message;
        }
        setExportError(msg);
      } finally {

        setExportLoading(false);
        setExportStage(null);
      }
    },
    [analysisCache, fetchAnalysis]
  );

  const setActivePaper = useCallback(
    (paperId: string) => {
      setActivePaperId(paperId);
      if (paperId) {
        fetchAnalysis(paperId);
      }
    },
    [fetchAnalysis]
  );

  const activeAnalysis = activePaperId ? analysisCache[activePaperId] || null : null;

  const reanalyzePaper = useCallback(
    async (paperId: string): Promise<AnalysisResult | null> => {
      setAnalysisLoading(true);
      setAnalysisStatus('loading');
      setAnalysisError(null);

      try {
        const result = await apiReanalyzePaper(paperId);
        setAnalysisCache((prev) => ({ ...prev, [paperId]: result }));
        setAnalysisStatus('success');
        setAnalysisLoading(false);
        return result;
      } catch (err: unknown) {
        const msg =
          err instanceof Error ? err.message : 'Failed to re-analyze paper.';
        setAnalysisError(msg);
        setAnalysisStatus('error');
        setAnalysisLoading(false);
        return null;
      }
    },
    []
  );

  const activeCompKey =
    selectedComparisonPapers[0] && selectedComparisonPapers[1]
      ? `${selectedComparisonPapers[0]}_${selectedComparisonPapers[1]}`
      : null;
  const activeComparison = activeCompKey ? comparisonCache[activeCompKey] || null : null;

  return (
    <PapersContext.Provider
      value={{
        papers,
        activePaperId,
        activeProcessingStatus,
        addPaper,
        submitText,
        updatePaperTitle,
        removePaper,
        removeBulkPapers,
        removeAllPapers,
        setActivePaper,

        analysisCache,
        analysisLoading,
        analysisStatus,
        analysisError,
        activeAnalysis,
        fetchAnalysis,
        reanalyzePaper,
        comparisonCache,
        selectedComparisonPapers,
        setSelectedComparisonPapers,
        comparisonLoading,
        comparisonStatus,
        comparisonError,
        activeComparison,
        fetchComparison,
        chatHistory,
        chatLoading,
        chatError,
        sendChatMessage,
        clearChatHistory,
        exportLoading,
        exportStage,
        exportError,
        downloadExport,
      }}
    >
      {children}
    </PapersContext.Provider>
  );

};

export const usePapers = (): PapersContextType => {
  const ctx = useContext(PapersContext);
  return ctx;
};

export default PapersContext;

