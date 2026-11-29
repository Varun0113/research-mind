import React from 'react';
import { PaperOverview } from '../../types/Analysis';

interface PaperOverviewCardProps {
  overview?: PaperOverview;
  paperTitle?: string;
}

export const PaperOverviewCard: React.FC<PaperOverviewCardProps> = ({
  overview,
  paperTitle,
}) => {
  if (!overview) return null;

  const {
    main_topic,
    why_this_paper = [],
    main_objective = [],
    key_contributions = [],
    main_findings = [],
    conclusion = [],
  } = overview;

  return (
    <div className="bg-surface-container border border-outline-variant/80 rounded-xl p-6 space-y-6 shadow-sm">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between border-b border-outline-variant pb-4 gap-4">
        <div className="space-y-1">
          <div className="flex items-center gap-2 flex-wrap">
            <div className="w-8 h-8 rounded bg-primary/10 border border-primary/25 flex items-center justify-center text-primary">
              <span className="material-symbols-outlined text-[20px]">auto_stories</span>
            </div>
            <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface text-lg">
              Executive Paper Overview & Research Motive
            </h3>
            <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-mono font-medium tracking-wide bg-emerald-500/10 text-emerald-400 border border-emerald-500/25">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
              100% Extractive Intelligence
            </span>
          </div>
          {paperTitle && (
            <p className="text-ui-label-sm font-ui text-on-surface-variant line-clamp-1 max-w-2xl pl-10">
              {paperTitle}
            </p>
          )}
        </div>

        {/* Domain & Topic Badges */}
        <div className="flex flex-wrap items-center gap-2">
          {main_topic?.research_domain && (
            <span className="inline-flex items-center px-2.5 py-1 rounded-md text-xs font-mono font-medium bg-primary-container/40 text-primary border border-primary/30">
              <span className="material-symbols-outlined text-[14px] mr-1">category</span>
              {main_topic.research_domain}
            </span>
          )}
          {main_topic?.secondary_topics?.map((topic, i) => (
            <span
              key={i}
              className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-mono bg-surface-container-low text-on-surface-variant border border-outline-variant"
            >
              #{topic}
            </span>
          ))}
        </div>
      </div>

      {/* Grid: 2 Columns for Motive & Objective */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Why This Paper? (Motive / Research Problem) */}
        <div className="p-4 rounded-lg bg-surface-container-low border border-outline-variant/60 space-y-3">
          <div className="flex items-center gap-2 text-primary font-semibold text-sm">
            <span className="material-symbols-outlined text-[18px]">help_outline</span>
            <h4>Why This Paper? (Research Problem & Motive)</h4>
          </div>
          {why_this_paper.length > 0 ? (
            <div className="space-y-2.5">
              {why_this_paper.map((item, idx) => (
                <div key={idx} className="space-y-1.5 border-l-2 border-primary/40 pl-3 py-0.5">
                  <p className="text-sm font-serif text-on-surface leading-relaxed">
                    "{item.text}"
                  </p>
                  <div className="flex items-center gap-2 text-[10px] font-mono text-on-surface-variant">
                    <span className="px-1.5 py-0.5 rounded bg-primary/10 text-primary font-semibold">
                      {item.source_section}
                    </span>
                    <span>Page {item.source_page}</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-xs text-on-surface-variant italic">
              Extracted from introduction and research gap statements.
            </p>
          )}
        </div>

        {/* Main Objective */}
        <div className="p-4 rounded-lg bg-surface-container-low border border-outline-variant/60 space-y-3">
          <div className="flex items-center gap-2 text-secondary font-semibold text-sm">
            <span className="material-symbols-outlined text-[18px]">flag</span>
            <h4>Main Objective & Primary Aim</h4>
          </div>
          {main_objective.length > 0 ? (
            <div className="space-y-2.5">
              {main_objective.map((item, idx) => (
                <div key={idx} className="space-y-1.5 border-l-2 border-secondary/40 pl-3 py-0.5">
                  <p className="text-sm font-serif text-on-surface leading-relaxed">
                    "{item.text}"
                  </p>
                  <div className="flex items-center gap-2 text-[10px] font-mono text-on-surface-variant">
                    <span className="px-1.5 py-0.5 rounded bg-secondary/15 text-secondary font-semibold">
                      {item.source_section}
                    </span>
                    <span>Page {item.source_page}</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-xs text-on-surface-variant italic">
              Extracted from primary hypothesis and objective statements.
            </p>
          )}
        </div>
      </div>

      {/* Key Contributions */}
      {key_contributions.length > 0 && (
        <div className="p-4 rounded-lg bg-surface-container-low border border-outline-variant/60 space-y-3">
          <div className="flex items-center gap-2 text-amber-400 font-semibold text-sm">
            <span className="material-symbols-outlined text-[18px]">verified</span>
            <h4>Core Technical Contributions</h4>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {key_contributions.map((item, idx) => (
              <div
                key={idx}
                className="p-3 rounded bg-surface-container border border-outline-variant/40 space-y-1.5"
              >
                <p className="text-sm font-serif text-on-surface leading-relaxed">
                  "{item.text}"
                </p>
                <div className="flex items-center gap-2 text-[10px] font-mono text-on-surface-variant">
                  <span className="px-1.5 py-0.5 rounded bg-amber-500/10 text-amber-300 font-semibold">
                    {item.source_section}
                  </span>
                  <span>Page {item.source_page}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Main Findings & Results */}
      {main_findings.length > 0 && (
        <div className="p-4 rounded-lg bg-surface-container-low border border-outline-variant/60 space-y-3">
          <div className="flex items-center gap-2 text-cyan-400 font-semibold text-sm">
            <span className="material-symbols-outlined text-[18px]">trending_up</span>
            <h4>Empirical Findings & Quantitative Results</h4>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {main_findings.map((item, idx) => (
              <div
                key={idx}
                className="p-3 rounded bg-surface-container border border-outline-variant/40 space-y-1.5"
              >
                <p className="text-sm font-serif text-on-surface leading-relaxed">
                  "{item.text}"
                </p>
                <div className="flex items-center gap-2 text-[10px] font-mono text-on-surface-variant">
                  <span className="px-1.5 py-0.5 rounded bg-cyan-500/10 text-cyan-300 font-semibold">
                    {item.source_section}
                  </span>
                  <span>Page {item.source_page}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Conclusion & Takeaways */}
      {conclusion.length > 0 && (
        <div className="p-4 rounded-lg bg-surface-container-low border border-outline-variant/60 space-y-3">
          <div className="flex items-center gap-2 text-violet-400 font-semibold text-sm">
            <span className="material-symbols-outlined text-[18px]">task_alt</span>
            <h4>Conclusion & Key Takeaways</h4>
          </div>
          <div className="space-y-2">
            {conclusion.map((item, idx) => (
              <div key={idx} className="space-y-1.5 border-l-2 border-violet-400/40 pl-3 py-0.5">
                <p className="text-sm font-serif text-on-surface leading-relaxed">
                  "{item.text}"
                </p>
                <div className="flex items-center gap-2 text-[10px] font-mono text-on-surface-variant">
                  <span className="px-1.5 py-0.5 rounded bg-violet-500/10 text-violet-300 font-semibold">
                    {item.source_section}
                  </span>
                  <span>Page {item.source_page}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
