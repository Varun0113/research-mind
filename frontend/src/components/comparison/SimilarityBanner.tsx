import React from 'react';
import { SimilarityScores } from '../../types/Comparison';

interface SimilarityBannerProps {
  scores: SimilarityScores;
  paper1Title: string;
  paper2Title: string;
}

export const SimilarityBanner: React.FC<SimilarityBannerProps> = ({
  scores,
  paper1Title,
  paper2Title,
}) => {
  const formatPct = (val: number) => (val * 100).toFixed(1) + '%';

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-5">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-outline-variant pb-4">
        <div>
          <span className="text-[10px] font-mono font-semibold uppercase tracking-wider text-primary bg-primary/10 px-2 py-0.5 rounded border border-primary/20">
            NLP Comparison Engine
          </span>
          <h3 className="text-headline-sm font-headline font-semibold text-on-surface mt-1.5">
            Document Similarity Analysis
          </h3>
          <p className="text-ui-label-sm font-ui text-on-surface-variant mt-0.5 truncate max-w-2xl">
            {paper1Title} <span className="text-primary font-bold">vs</span> {paper2Title}
          </p>
        </div>

        {/* Overall Score Badge */}
        <div className="flex items-center space-x-3 px-4 py-2.5 rounded bg-surface-container-high border border-primary/40">
          <div className="text-right">
            <div className="text-[10px] uppercase font-mono tracking-wider text-on-surface-variant">
              Overall Score
            </div>
            <div className="text-headline-md font-mono font-bold text-primary">
              {formatPct(scores.overall)}
            </div>
          </div>
        </div>
      </div>

      {/* Score Grid Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3.5">
        {/* 1. Keyword Jaccard */}
        <div className="bg-surface-container-low border border-outline-variant rounded p-3.5 space-y-2">
          <div className="flex items-center justify-between text-ui-label-sm font-ui text-on-surface-variant">
            <span>Keyword Jaccard</span>
            <span className="font-mono text-primary text-[10px]">|A∩B| / |A∪B|</span>
          </div>
          <div className="text-headline-sm font-bold font-mono text-on-surface">
            {formatPct(scores.jaccard)}
          </div>
          <div className="w-full bg-surface-variant h-1 rounded-full overflow-hidden">
            <div
              className="bg-primary h-full rounded-full transition-all duration-500"
              style={{ width: `${Math.min(100, scores.jaccard * 100)}%` }}
            />
          </div>
        </div>

        {/* 2. TF-IDF Cosine */}
        <div className="bg-surface-container-low border border-outline-variant rounded p-3.5 space-y-2">
          <div className="flex items-center justify-between text-ui-label-sm font-ui text-on-surface-variant">
            <span>TF-IDF Cosine</span>
            <span className="font-mono text-secondary text-[10px]">Vector Space</span>
          </div>
          <div className="text-headline-sm font-bold font-mono text-on-surface">
            {formatPct(scores.cosine)}
          </div>
          <div className="w-full bg-surface-variant h-1 rounded-full overflow-hidden">
            <div
              className="bg-secondary h-full rounded-full transition-all duration-500"
              style={{ width: `${Math.min(100, scores.cosine * 100)}%` }}
            />
          </div>
        </div>

        {/* 3. Semantic Similarity */}
        <div className="bg-surface-container-low border border-outline-variant rounded p-3.5 space-y-2">
          <div className="flex items-center justify-between text-ui-label-sm font-ui text-on-surface-variant">
            <span>Semantic Embedding</span>
            {scores.is_semantic_used ? (
              <span className="text-[10px] text-primary bg-primary/10 px-1.5 py-0.5 rounded border border-primary/20 font-mono">
                SentenceTransformers
              </span>
            ) : (
              <span className="text-[10px] text-secondary bg-secondary/15 px-1.5 py-0.5 rounded border border-secondary/25 font-mono">
                Cosine Fallback
              </span>
            )}
          </div>
          <div className="text-headline-sm font-bold font-mono text-on-surface">
            {scores.semantic !== null ? formatPct(scores.semantic) : 'N/A'}
          </div>
          <div className="w-full bg-surface-variant h-1 rounded-full overflow-hidden">
            <div
              className="bg-primary-hover h-full rounded-full transition-all duration-500"
              style={{
                width: `${Math.min(100, (scores.semantic || scores.cosine) * 100)}%`,
              }}
            />
          </div>
        </div>
      </div>
    </div>
  );
};

export default SimilarityBanner;
