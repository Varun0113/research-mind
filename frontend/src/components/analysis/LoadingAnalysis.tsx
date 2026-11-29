import React from 'react';
import { ProcessingStatus } from '../../types/Paper';

interface LoadingAnalysisProps {
  status?: ProcessingStatus | null;
}

export const LoadingAnalysis: React.FC<LoadingAnalysisProps> = ({ status }) => {
  const currentStage = status?.current_stage || 'Processing NLP Analysis...';
  const progressPct = status?.progress_percentage || 45;

  return (
    <div className="space-y-5 p-4">
      {/* Real-time Stage Progress Loader Banner */}
      <div className="rounded bg-surface-container border border-primary/40 p-5 space-y-3.5">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-6 h-6 border-2 border-primary/30 border-t-primary rounded-full animate-spin shrink-0" />
            <div>
              <h4 className="text-ui-label-md font-headline font-semibold text-on-surface">
                {currentStage}
              </h4>
              <p className="text-ui-label-sm font-ui text-on-surface-variant">
                Executing PyMuPDF extraction, spaCy NER classification, and TF-IDF sentence ranking...
              </p>
            </div>
          </div>
          <span className="text-ui-label-md font-mono font-bold text-primary">
            {progressPct}%
          </span>
        </div>

        <div className="w-full h-1.5 bg-surface-variant rounded-full overflow-hidden">
          <div
            className="h-full bg-primary transition-all duration-300"
            style={{ width: `${progressPct}%` }}
          />
        </div>

        {status && (
          <div className="flex items-center justify-between text-[11px] font-mono text-on-surface-variant pt-0.5">
            <span>Elapsed: {status.elapsed_time_seconds}s</span>
            {status.estimated_remaining_seconds ? (
              <span>Est. Remaining: ~{status.estimated_remaining_seconds}s</span>
            ) : null}
          </div>
        )}
      </div>

      {/* Stats Cards Skeleton */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        {[1, 2, 3, 4].map((i) => (
          <div
            key={i}
            className="h-20 bg-surface-container border border-outline-variant rounded animate-shimmer"
          />
        ))}
      </div>

      {/* Main Grid Skeleton */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="h-64 bg-surface-container border border-outline-variant rounded animate-shimmer" />
        <div className="h-64 bg-surface-container border border-outline-variant rounded animate-shimmer" />
      </div>

      <div className="h-44 bg-surface-container border border-outline-variant rounded animate-shimmer" />
    </div>
  );
};

export default LoadingAnalysis;
