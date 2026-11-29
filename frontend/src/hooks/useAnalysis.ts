/**
 * Custom hook useAnalysis — Phase 3: Analytics Workspace.
 *
 * Provides access to analysis data for the currently active paper.
 * Rule TS-01: Strict typing, no any.
 * Rule TS-02: Functional component / hook.
 */

import { useEffect } from 'react';
import { usePapers } from '../store/PapersContext';
import { AnalysisResult } from '../types/Analysis';

interface UseAnalysisReturn {
  activePaperId: string | null;
  analysis: AnalysisResult | null;
  loading: boolean;
  error: string | null;
  refetch: () => Promise<AnalysisResult | null>;
}

export const useAnalysis = (paperId?: string): UseAnalysisReturn => {
  const {
    activePaperId,
    activeAnalysis,
    analysisCache,
    analysisLoading,
    analysisError,
    fetchAnalysis,
  } = usePapers();

  const targetId = paperId || activePaperId;

  useEffect(() => {
    if (targetId && !analysisCache[targetId]) {
      fetchAnalysis(targetId);
    }
  }, [targetId, analysisCache, fetchAnalysis]);

  const analysis = targetId ? analysisCache[targetId] || activeAnalysis : null;

  const refetch = async (): Promise<AnalysisResult | null> => {
    if (targetId) {
      return await fetchAnalysis(targetId);
    }
    return null;
  };

  return {
    activePaperId: targetId,
    analysis,
    loading: analysisLoading,
    error: analysisError,
    refetch,
  };
};

export default useAnalysis;
