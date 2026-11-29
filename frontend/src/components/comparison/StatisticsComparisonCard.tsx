import React from 'react';
import { SectionComparisonItem, StatisticsComparison } from '../../types/Comparison';

interface StatisticsComparisonCardProps {
  statistics: StatisticsComparison;
  sections: SectionComparisonItem[];
  paper1Title: string;
  paper2Title: string;
}

export const StatisticsComparisonCard: React.FC<StatisticsComparisonCardProps> = ({
  statistics,
  sections,
  paper1Title,
  paper2Title,
}) => {
  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-5">
      <div className="border-b border-outline-variant pb-2.5">
        <h3 className="text-ui-label-md font-headline font-semibold text-on-surface flex items-center space-x-2">
          <span className="w-2 h-2 rounded-full bg-primary"></span>
          <span>Document Statistics &amp; Structural Sections Comparison</span>
        </h3>
        <p className="text-ui-label-sm font-ui text-on-surface-variant mt-0.5">
          Side-by-side metrics comparing word counts, sentence lengths, and detected section structures
        </p>
      </div>

      {/* Metric Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3.5">
        {/* Word Count Paper A */}
        <div className="bg-surface-container-low border border-primary/30 rounded p-3.5 space-y-1">
          <div className="text-[11px] font-ui text-on-surface-variant truncate">
            {paper1Title} Words
          </div>
          <div className="text-headline-sm font-bold font-mono text-primary">
            {statistics.paper_1_word_count.toLocaleString()}
          </div>
        </div>

        {/* Word Count Paper B */}
        <div className="bg-surface-container-low border border-secondary/30 rounded p-3.5 space-y-1">
          <div className="text-[11px] font-ui text-on-surface-variant truncate">
            {paper2Title} Words
          </div>
          <div className="text-headline-sm font-bold font-mono text-secondary">
            {statistics.paper_2_word_count.toLocaleString()}
          </div>
        </div>

        {/* Word Count Difference */}
        <div className="bg-surface-container-low border border-outline-variant rounded p-3.5 space-y-1">
          <div className="text-[11px] font-ui text-on-surface-variant">
            Word Count Delta
          </div>
          <div className="text-headline-sm font-bold font-mono text-on-surface">
            ±{statistics.word_count_diff.toLocaleString()}
          </div>
        </div>

        {/* Sentence Count Difference */}
        <div className="bg-surface-container-low border border-outline-variant rounded p-3.5 space-y-1">
          <div className="text-[11px] font-ui text-on-surface-variant">
            Sentence Count Delta
          </div>
          <div className="text-headline-sm font-bold font-mono text-primary">
            ±{statistics.sentence_count_diff.toLocaleString()}
          </div>
        </div>
      </div>

      {/* Sections Presence Table */}
      {sections.length > 0 && (
        <div className="space-y-2.5 pt-2">
          <h4 className="text-ui-label-sm font-mono font-semibold text-on-surface-variant uppercase tracking-wider">
            Detected Section Alignment
          </h4>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border-collapse font-ui">
              <thead>
                <tr className="border-b border-outline-variant text-on-surface-variant uppercase font-mono text-[10px]">
                  <th className="py-2 px-3">Section Title</th>
                  <th className="py-2 px-3 text-center truncate max-w-[180px]">
                    {paper1Title}
                  </th>
                  <th className="py-2 px-3 text-center truncate max-w-[180px]">
                    {paper2Title}
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-outline-variant/50">
                {sections.map((sec, idx) => (
                  <tr key={idx} className="hover:bg-surface-container-low transition-colors">
                    <td className="py-2 px-3 font-medium text-on-surface">
                      {sec.section_name}
                    </td>
                    <td className="py-2 px-3 text-center">
                      {sec.present_in_paper_1 ? (
                        <span className="text-success font-bold font-mono">✓ Present</span>
                      ) : (
                        <span className="text-on-surface-variant font-mono opacity-50">— Missing</span>
                      )}
                    </td>
                    <td className="py-2 px-3 text-center">
                      {sec.present_in_paper_2 ? (
                        <span className="text-success font-bold font-mono">✓ Present</span>
                      ) : (
                        <span className="text-on-surface-variant font-mono opacity-50">— Missing</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

export default StatisticsComparisonCard;
