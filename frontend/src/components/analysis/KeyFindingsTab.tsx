import React from 'react';
import { FindingItem } from '../../types/Analysis';

interface KeyFindingsTabProps {
  findings?: FindingItem[];
}

const CATEGORY_COLORS: Record<string, string> = {
  'Key Finding': 'bg-primary/10 text-primary border-primary/20',
  'Problem Statement': 'bg-error/10 text-error border-error/20',
  'Research Objective': 'bg-secondary/15 text-primary border-secondary/30',
  'Proposed Solution': 'bg-success/10 text-success border-success/20',
};

function getCategoryColor(category: string): string {
  return CATEGORY_COLORS[category] ?? 'bg-primary/10 text-primary border-primary/20';
}

export const KeyFindingsTab: React.FC<KeyFindingsTabProps> = ({ findings }) => {
  const items = findings ?? [];

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-outline-variant pb-3 gap-3">
        <div className="flex items-center space-x-3">
          <div className="w-9 h-9 rounded bg-primary-container border border-primary/30 flex items-center justify-center text-primary shrink-0">
            <span className="material-symbols-outlined text-[20px]">insights</span>
          </div>
          <div>
            <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">Key Research Findings</h3>
            <p className="text-ui-label-sm font-ui text-on-surface-variant">
              Extracted research insights, problem statements, and solutions
            </p>
          </div>
        </div>
        <span className="px-2.5 py-0.5 text-[11px] font-mono font-semibold bg-primary/10 text-primary border border-primary/20 rounded">
          {items.length} finding{items.length !== 1 ? 's' : ''}
        </span>
      </div>

      {/* Findings List */}
      <div className="space-y-3">
        {items.length === 0 ? (
          <div className="py-10 text-center text-on-surface-variant text-ui-label-sm">
            No explicit key findings detected in document.
          </div>
        ) : (
          <div className="space-y-2.5">
            {items.map((item, idx) => {
              const catColor = getCategoryColor(item.category);
              return (
                <div
                  key={item.finding_id || idx}
                  className="bg-surface-container-low border border-outline-variant rounded p-3.5 space-y-2 hover:border-outline transition-colors"
                >
                  <div className="flex items-center justify-between flex-wrap gap-2">
                    <div className="flex items-center space-x-2">
                      <span className="w-5 h-5 rounded bg-surface-container-high text-on-surface-variant text-[10px] font-mono font-bold flex items-center justify-center">
                        {idx + 1}
                      </span>
                      <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-semibold uppercase tracking-wider border ${catColor}`}>
                        {item.category}
                      </span>
                    </div>

                    <div className="flex items-center space-x-2 text-[10px] text-on-surface-variant font-mono">
                      {item.source_section && (
                        <span className="bg-surface-container px-2 py-0.5 rounded border border-outline-variant">
                          {item.source_section}
                        </span>
                      )}
                      {item.source_page && (
                        <span className="bg-surface-container px-2 py-0.5 rounded border border-outline-variant">
                          Page {item.source_page}
                        </span>
                      )}
                    </div>
                  </div>

                  <p className="font-serif text-content-body text-on-surface text-[14px] leading-relaxed pl-7">
                    "{item.sentence_text}"
                  </p>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default KeyFindingsTab;
