import React from 'react';

interface SimilarityHeatmapProps {
  paper1Title: string;
  paper2Title: string;
  jaccard: number;
  cosine: number;
  topicAlignment: number;
}

export const SimilarityHeatmap: React.FC<SimilarityHeatmapProps> = ({
  paper1Title,
  paper2Title,
  jaccard,
  cosine,
  topicAlignment,
}) => {
  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      <div className="flex items-center justify-between border-b border-outline-variant pb-3">
        <div>
          <h3 className="text-ui-label-md font-headline font-semibold text-on-surface">Similarity Metrics Overview</h3>
          <p className="text-[11px] text-on-surface-variant font-mono truncate max-w-xs">
            {paper1Title} {paper2Title !== 'N/A' ? `vs ${paper2Title}` : ''}
          </p>
        </div>
        <span className="text-[10px] font-mono text-primary bg-primary/10 px-2 py-0.5 rounded border border-primary/20">
          Side-by-Side
        </span>
      </div>

      <div className="space-y-3">
        <div className="space-y-1">
          <div className="flex justify-between text-xs font-mono">
            <span className="text-on-surface-variant">Keyword Jaccard Similarity</span>
            <span className="text-primary font-bold">{(jaccard * 100).toFixed(1)}%</span>
          </div>
          <div className="w-full h-2 bg-surface-variant rounded-full overflow-hidden border border-outline-variant/30">
            <div
              className="h-full bg-gradient-to-r from-secondary to-primary rounded-full transition-all duration-500"
              style={{ width: `${Math.min(100, jaccard * 100)}%` }}
            />
          </div>
        </div>

        <div className="space-y-1">
          <div className="flex justify-between text-xs font-mono">
            <span className="text-on-surface-variant">TF-IDF Cosine Similarity</span>
            <span className="text-primary font-bold">{(cosine * 100).toFixed(1)}%</span>
          </div>
          <div className="w-full h-2 bg-surface-variant rounded-full overflow-hidden border border-outline-variant/30">
            <div
              className="h-full bg-gradient-to-r from-primary-active to-primary-hover rounded-full transition-all duration-500"
              style={{ width: `${Math.min(100, cosine * 100)}%` }}
            />
          </div>
        </div>

        <div className="space-y-1">
          <div className="flex justify-between text-xs font-mono">
            <span className="text-on-surface-variant">LDA Topic Alignment</span>
            <span className="text-success font-bold">{(topicAlignment * 100).toFixed(1)}%</span>
          </div>
          <div className="w-full h-2 bg-surface-variant rounded-full overflow-hidden border border-outline-variant/30">
            <div
              className="h-full bg-gradient-to-r from-secondary-container to-success rounded-full transition-all duration-500"
              style={{ width: `${Math.min(100, topicAlignment * 100)}%` }}
            />
          </div>
        </div>
      </div>
    </div>
  );
};

export default SimilarityHeatmap;
