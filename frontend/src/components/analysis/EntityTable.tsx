import React, { useState } from 'react';
import { EntityItem } from '../../types/Analysis';

interface EntityTableProps {
  entities: Record<string, string[]>;
  richEntities?: EntityItem[];
}

const LABEL_COLORS: Record<string, { bg: string; text: string; border: string }> = {
  PERSON: { bg: 'bg-primary/15', text: 'text-primary', border: 'border-primary/30' },
  ORG: { bg: 'bg-secondary/15', text: 'text-secondary', border: 'border-secondary/30' },
  GPE: { bg: 'bg-primary-active/15', text: 'text-primary-active', border: 'border-primary-active/30' },
  DATE: { bg: 'bg-success/15', text: 'text-success', border: 'border-success/30' },
  PRODUCT: { bg: 'bg-warning/15', text: 'text-warning', border: 'border-warning/30' },
  EVENT: { bg: 'bg-secondary/10', text: 'text-secondary', border: 'border-secondary/20' },
  LAW: { bg: 'bg-error/15', text: 'text-error', border: 'border-error/30' },
  WORK_OF_ART: { bg: 'bg-primary/10', text: 'text-primary', border: 'border-primary/20' },
};

export const EntityTable: React.FC<EntityTableProps> = ({ entities, richEntities }) => {
  const [selectedLabel, setSelectedLabel] = useState<string>('ALL');

  const labels = Object.keys(entities).filter(
    (label) => entities[label] && entities[label].length > 0
  );

  const totalEntities = labels.reduce(
    (sum, label) => sum + (entities[label]?.length || 0),
    0
  );

  const filteredLabels =
    selectedLabel === 'ALL'
      ? labels
      : labels.filter((l) => l === selectedLabel);

  // Map rich entity lookup
  const richMap = new Map<string, EntityItem>();
  if (richEntities) {
    for (const re of richEntities) {
      richMap.set(`${re.name.toLowerCase()}_${re.label}`, re);
    }
  }

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-outline-variant pb-3">
        <div className="flex items-center space-x-3">
          <div className="w-9 h-9 rounded bg-primary-container border border-primary/30 flex items-center justify-center text-primary shrink-0">
            <span className="material-symbols-outlined text-[20px]">category</span>
          </div>
          <div>
            <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">
              Named Entities ({totalEntities})
            </h3>
            <p className="text-ui-label-sm font-ui text-on-surface-variant">
              Extracted &amp; validated named entities with frequency counts and page provenance
            </p>
          </div>
        </div>

        {/* Filter Pills */}
        <div className="flex flex-wrap gap-1">
          <button
            onClick={() => setSelectedLabel('ALL')}
            className={`px-2 py-1 rounded text-[11px] font-mono transition-colors cursor-pointer ${
              selectedLabel === 'ALL'
                ? 'bg-primary text-on-primary font-semibold'
                : 'bg-surface-container-low text-on-surface-variant hover:text-on-surface border border-outline-variant'
            }`}
          >
            All ({totalEntities})
          </button>
          {labels.map((label) => (
            <button
              key={label}
              onClick={() => setSelectedLabel(label)}
              className={`px-2 py-1 rounded text-[11px] font-mono transition-colors cursor-pointer ${
                selectedLabel === label
                  ? 'bg-primary text-on-primary font-semibold'
                  : 'bg-surface-container-low text-on-surface-variant hover:text-on-surface border border-outline-variant'
              }`}
            >
              {label} ({entities[label].length})
            </button>
          ))}
        </div>
      </div>

      {/* Entity Categories List */}
      {filteredLabels.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
          {filteredLabels.map((label) => {
            const style = LABEL_COLORS[label] || {
              bg: 'bg-surface-container-low',
              text: 'text-on-surface',
              border: 'border-outline-variant',
            };
            const items = entities[label] || [];

            return (
              <div
                key={label}
                className={`p-3.5 rounded border ${style.border} ${style.bg} space-y-2`}
              >
                <div className="flex items-center justify-between">
                  <span className={`text-[11px] font-mono font-bold uppercase tracking-wider ${style.text}`}>
                    {label}
                  </span>
                  <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-surface text-on-surface-variant border border-outline-variant">
                    {items.length} items
                  </span>
                </div>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {items.map((item, idx) => {
                    const rich = richMap.get(`${item.toLowerCase()}_${label}`);
                    return (
                      <span
                        key={idx}
                        className="inline-flex items-center gap-1.5 px-2 py-1 rounded bg-surface text-on-surface text-xs font-serif border border-outline-variant/60 hover:border-primary/40 transition-colors"
                      >
                        <span>{item}</span>
                        {rich && rich.count > 1 && (
                          <span className="text-[10px] font-mono font-bold text-primary bg-primary/10 px-1 rounded">
                            x{rich.count}
                          </span>
                        )}
                        {rich && rich.pages && rich.pages.length > 0 && (
                          <span className="text-[9px] font-mono text-on-surface-variant bg-surface-variant px-1 rounded">
                            p.{rich.pages.slice(0, 2).join(',')}
                            {rich.pages.length > 2 ? '+' : ''}
                          </span>
                        )}
                      </span>
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        <p className="text-ui-label-sm font-ui text-on-surface-variant italic">
          No named entities found for the selected filter.
        </p>
      )}
    </div>
  );
};

export default EntityTable;
