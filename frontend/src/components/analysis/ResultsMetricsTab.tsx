import React from 'react';
import { ResultMetric } from '../../types/Analysis';

interface ResultsMetricsTabProps {
  metrics?: ResultMetric[];
}

export const ResultsMetricsTab: React.FC<ResultsMetricsTabProps> = ({ metrics }) => {
  const items = metrics ?? [];

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-outline-variant pb-3 gap-3">
        <div className="flex items-center space-x-3">
          <div className="w-9 h-9 rounded bg-primary-container border border-primary/30 flex items-center justify-center text-primary shrink-0">
            <span className="material-symbols-outlined text-[20px]">leaderboard</span>
          </div>
          <div>
            <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">Experimental Results &amp; Metrics</h3>
            <p className="text-ui-label-sm font-ui text-on-surface-variant">
              Quantitative performance evaluation benchmarks extracted from document
            </p>
          </div>
        </div>
        <span className="px-2.5 py-0.5 text-[11px] font-mono font-semibold bg-primary/10 text-primary border border-primary/20 rounded">
          {items.length} metric{items.length !== 1 ? 's' : ''}
        </span>
      </div>

      {/* Metrics Content */}
      <div>
        {items.length === 0 ? (
          <div className="py-10 text-center text-on-surface-variant text-ui-label-sm">
            No quantitative metrics detected in document results sections.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
            {items.map((item, idx) => (
              <div
                key={idx}
                className="bg-surface-container-low border border-outline-variant rounded p-3.5 space-y-2 hover:border-outline transition-colors"
              >
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-mono font-semibold uppercase tracking-wider text-primary bg-primary/10 px-2 py-0.5 rounded border border-primary/20">
                    {item.metric_name}
                  </span>
                  <span className="text-[10px] font-mono text-on-surface-variant">
                    Page {item.source_page} • {item.source_section}
                  </span>
                </div>

                <div className="text-ui-label-lg font-bold text-on-surface font-mono">
                  {item.metric_value}
                </div>

                <p className="text-content-body font-serif text-on-surface-variant text-[13px] leading-relaxed italic line-clamp-3">
                  "{item.sentence_text}"
                </p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ResultsMetricsTab;
