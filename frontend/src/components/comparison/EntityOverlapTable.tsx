import React from 'react';
import { EntityOverlapItem } from '../../types/Comparison';

interface EntityOverlapTableProps {
  entityOverlap: EntityOverlapItem[];
  paper1Title: string;
  paper2Title: string;
}

export const EntityOverlapTable: React.FC<EntityOverlapTableProps> = ({
  entityOverlap,
  paper1Title,
  paper2Title,
}) => {
  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-3">
      <div className="border-b border-outline-variant pb-2.5">
        <h3 className="text-ui-label-md font-headline font-semibold text-on-surface flex items-center space-x-2">
          <span className="w-2 h-2 rounded-full bg-primary"></span>
          <span>Named Entity Overlap Comparison</span>
        </h3>
        <p className="text-ui-label-sm font-ui text-on-surface-variant mt-0.5">
          Side-by-side overlap of recognized entities per category
        </p>
      </div>

      {entityOverlap.length === 0 ? (
        <p className="text-ui-label-sm font-ui text-on-surface-variant italic py-2">
          No entity overlap data available.
        </p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse font-ui">
            <thead>
              <tr className="border-b border-outline-variant text-on-surface-variant uppercase font-mono text-[10px]">
                <th className="py-2.5 px-3">NER Label</th>
                <th className="py-2.5 px-3 text-center truncate max-w-[150px]">
                  {paper1Title}
                </th>
                <th className="py-2.5 px-3 text-center truncate max-w-[150px]">
                  {paper2Title}
                </th>
                <th className="py-2.5 px-3 text-center">Shared Entities</th>
                <th className="py-2.5 px-3 text-right">Overlap %</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-outline-variant/50">
              {entityOverlap.map((item, idx) => (
                <tr key={idx} className="hover:bg-surface-container-low transition-colors">
                  <td className="py-2.5 px-3">
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-surface text-primary border border-outline-variant">
                      {item.label}
                    </span>
                  </td>
                  <td className="py-2.5 px-3 text-center font-mono text-primary font-semibold">
                    {item.paper_1_count}
                  </td>
                  <td className="py-2.5 px-3 text-center font-mono text-secondary font-semibold">
                    {item.paper_2_count}
                  </td>
                  <td className="py-2.5 px-3">
                    {item.shared_entities.length > 0 ? (
                      <div className="flex flex-wrap gap-1 max-w-md">
                        {item.shared_entities.map((ent, eIdx) => (
                          <span
                            key={eIdx}
                            className="px-2 py-0.5 rounded text-[10px] bg-surface text-on-surface border border-outline-variant font-serif"
                          >
                            {ent}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <span className="text-on-surface-variant italic text-[11px]">
                        None shared
                      </span>
                    )}
                  </td>
                  <td className="py-2.5 px-3 text-right font-mono font-bold text-on-surface">
                    <span
                      className={`px-2 py-0.5 rounded text-[11px] ${
                        item.overlap_percentage > 50
                          ? 'bg-primary/15 text-primary border border-primary/30'
                          : item.overlap_percentage > 0
                          ? 'bg-secondary/15 text-secondary border border-secondary/25'
                          : 'bg-surface text-on-surface-variant border border-outline-variant'
                      }`}
                    >
                      {item.overlap_percentage}%
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default EntityOverlapTable;
