import React, { useState } from 'react';
import { ConclusionAnalysis } from '../../types/Analysis';

interface ConclusionSectionBlockProps {
  icon: string;
  title: string;
  content: string;
  accentClass?: string;
}

const ConclusionSectionBlock: React.FC<ConclusionSectionBlockProps> = ({
  icon,
  title,
  content,
  accentClass = 'border-outline-variant',
}) => {
  const [expanded, setExpanded] = useState<boolean>(false);
  const isLong = content.length > 350;

  return (
    <div
      className={`bg-surface-container-low border rounded p-4 space-y-2 hover:border-outline transition-colors ${accentClass}`}
    >
      <div className="flex items-center space-x-2">
        <span className="material-symbols-outlined text-[18px] text-primary">{icon}</span>
        <h4 className="text-ui-label-sm font-mono font-semibold uppercase tracking-wider text-on-surface">
          {title}
        </h4>
      </div>
      <p
        className={`font-serif text-content-body text-on-surface text-[14px] leading-relaxed ${
          !expanded && isLong ? 'line-clamp-4' : ''
        }`}
      >
        {content}
      </p>
      {isLong && (
        <button
          onClick={() => setExpanded(!expanded)}
          className="text-[11px] font-ui text-primary hover:underline font-medium transition-colors cursor-pointer"
        >
          {expanded ? '▲ Show less' : '▼ Read more'}
        </button>
      )}
    </div>
  );
};

interface TakeawayCardProps {
  rank: number;
  text: string;
}

const TakeawayCard: React.FC<TakeawayCardProps> = ({ rank, text }) => (
  <div className="flex items-start space-x-3 p-3 rounded bg-surface-container-low border border-outline-variant hover:border-primary/40 transition-colors">
    <span className="shrink-0 w-6 h-6 rounded bg-primary/10 border border-primary/20 text-primary text-xs font-mono font-bold flex items-center justify-center mt-0.5">
      {rank}
    </span>
    <p className="font-serif text-content-body text-on-surface text-[14px] leading-relaxed">{text}</p>
  </div>
);

interface ConclusionTabProps {
  conclusionAnalysis?: ConclusionAnalysis;
}

export const ConclusionTab: React.FC<ConclusionTabProps> = ({
  conclusionAnalysis,
}) => {
  const hasData = conclusionAnalysis?.has_conclusion;
  const takeaways = conclusionAnalysis?.main_takeaways ?? [];
  const keywords = conclusionAnalysis?.keywords_from_conclusion ?? [];
  const processingMs = conclusionAnalysis?.processing_time_ms ?? 0;

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-5">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-outline-variant pb-3 gap-3">
        <div className="flex items-center space-x-3">
          <div className="w-9 h-9 rounded bg-primary-container border border-primary/30 flex items-center justify-center text-primary shrink-0">
            <span className="material-symbols-outlined text-[20px]">fact_check</span>
          </div>
          <div>
            <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">
              Conclusion &amp; Key Takeaways
            </h3>
            <p className="text-ui-label-sm font-ui text-on-surface-variant">
              Research conclusions, future work, limitations, and key insights
            </p>
          </div>
        </div>

        {hasData && (
          <div className="flex items-center space-x-2 shrink-0">
            <span className="px-2.5 py-0.5 text-[11px] font-mono font-semibold bg-primary/10 text-primary border border-primary/20 rounded">
              {takeaways.length} takeaway{takeaways.length !== 1 ? 's' : ''}
            </span>
            {processingMs > 0 && (
              <span className="text-[10px] text-on-surface-variant font-mono">{processingMs} ms</span>
            )}
          </div>
        )}
      </div>

      {/* Content */}
      <div>
        {!hasData ? (
          /* Empty state */
          <div className="flex flex-col items-center justify-center py-12 space-y-2.5 text-center">
            <span className="material-symbols-outlined text-outline text-[32px]">menu_book</span>
            <p className="text-ui-label-md font-semibold text-on-surface">
              No conclusion-related content detected.
            </p>
            <p className="text-ui-label-sm font-ui text-on-surface-variant max-w-md">
              This document does not appear to contain explicitly labelled conclusion or future work sections.
            </p>
          </div>
        ) : (
          <div className="space-y-5">
            {/* Section Blocks Row */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-3.5">
              {conclusionAnalysis?.conclusion && (
                <ConclusionSectionBlock
                  icon="check_circle"
                  title="Conclusion"
                  content={conclusionAnalysis.conclusion}
                  accentClass="border-primary/30"
                />
              )}

              {conclusionAnalysis?.future_scope && (
                <ConclusionSectionBlock
                  icon="trending_up"
                  title="Future Work / Scope"
                  content={conclusionAnalysis.future_scope}
                  accentClass="border-secondary/30"
                />
              )}

              {conclusionAnalysis?.limitations && (
                <ConclusionSectionBlock
                  icon="warning"
                  title="Limitations"
                  content={conclusionAnalysis.limitations}
                  accentClass="border-error/30"
                />
              )}

              {conclusionAnalysis?.research_contribution && (
                <ConclusionSectionBlock
                  icon="lightbulb"
                  title="Research Contribution"
                  content={conclusionAnalysis.research_contribution}
                  accentClass="border-secondary/30"
                />
              )}
            </div>

            {/* Top 10 Key Takeaways */}
            {takeaways.length > 0 && (
              <div>
                <div className="flex items-center gap-2 mb-2.5">
                  <h4 className="text-ui-label-sm font-mono font-semibold uppercase tracking-wider text-on-surface-variant">
                    Top {takeaways.length} Key Takeaways
                  </h4>
                  <span className="text-[11px] text-on-surface-variant italic">
                    (ranked by relevance)
                  </span>
                </div>
                <div className="space-y-2">
                  {takeaways.map((tk, idx) => (
                    <TakeawayCard key={idx} rank={idx + 1} text={tk} />
                  ))}
                </div>
              </div>
            )}

            {/* Conclusion Keywords */}
            {keywords.length > 0 && (
              <div>
                <h4 className="text-ui-label-sm font-mono font-semibold uppercase tracking-wider text-on-surface-variant mb-2">
                  Top Keywords from Conclusion
                </h4>
                <div className="flex flex-wrap gap-1.5">
                  {keywords.map((kw, idx) => (
                    <span
                      key={idx}
                      className="inline-flex items-center px-2.5 py-1 rounded text-xs font-mono bg-primary/10 text-primary border border-primary/20"
                    >
                      {kw}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default ConclusionTab;
