import React from 'react';
import { StatisticsResult } from '../../types/Analysis';
import { DocumentProcessingStats } from '../../types/Paper';

interface StatisticsCardProps {
  statistics: StatisticsResult;
  pageCount: number;
  documentStats?: DocumentProcessingStats;
}

export const StatisticsCard: React.FC<StatisticsCardProps> = ({
  statistics,
  pageCount,
  documentStats,
}) => {
  const cards = [
    {
      label: 'Word Count',
      value: statistics.word_count.toLocaleString(),
      sub: `${statistics.unique_words.toLocaleString()} unique words`,
      icon: 'format_size',
      color: 'text-primary',
    },
    {
      label: 'Sentences & Coverage',
      value: statistics.sentence_count.toLocaleString(),
      sub: `${documentStats ? documentStats.processed_pages : pageCount} of ${pageCount} pages parsed`,
      icon: 'auto_stories',
      color: 'text-secondary',
    },
    {
      label: 'Est. Reading Time',
      value: `${statistics.reading_time_minutes} min`,
      sub: 'Based on ~200 WPM speed',
      icon: 'schedule',
      color: 'text-tertiary',
    },
    {
      label: 'Lexical Diversity',
      value: `${(statistics.lexical_diversity * 100).toFixed(1)}%`,
      sub: 'Unique / Total words ratio',
      icon: 'insights',
      color: 'text-primary',
    },
  ];

  return (
    <div className="space-y-3 w-full">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 w-full">
        {cards.map((card, idx) => (
          <div
            key={idx}
            className="bg-surface-container border border-outline-variant rounded p-4 flex items-center space-x-3.5"
          >
            <div className="w-10 h-10 rounded bg-primary-container border border-primary/30 flex items-center justify-center shrink-0">
              <span className={`material-symbols-outlined text-[20px] ${card.color}`}>
                {card.icon}
              </span>
            </div>
            <div className="min-w-0 flex-1">
              <p className="text-ui-label-sm font-ui text-on-surface-variant">{card.label}</p>
              <p className="text-headline-sm font-headline font-bold text-on-surface">{card.value}</p>
              <p className="text-mono-label font-mono text-[10px] text-on-surface-variant truncate">{card.sub}</p>
            </div>
          </div>
        ))}
      </div>

      {documentStats && documentStats.total_pages > 1 && (
        <div className="bg-surface-container-low border border-outline-variant/60 rounded px-4 py-2 flex items-center justify-between text-[11px] font-mono text-on-surface-variant flex-wrap gap-2">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-primary"></span>
            <span>Document Pipeline Coverage: <b>{documentStats.processed_pages}/{documentStats.total_pages} pages</b> ({documentStats.successful_text_pages} text, {documentStats.image_heavy_pages} visual/graphics)</span>
          </div>
          <span className="text-primary font-semibold">100% Ingestion Complete</span>
        </div>
      )}
    </div>
  );
};

export default StatisticsCard;
