import React from 'react';

export interface TopStatisticsProps {
  paperCount: number;
  totalWords: number;
  topicCount: number;
  similarityScore: number | string;
  entityCount: number;
  keywordCount: number;
}

export const TopStatisticsOverview: React.FC<TopStatisticsProps> = ({
  paperCount,
  totalWords,
  topicCount,
  similarityScore,
  entityCount,
  keywordCount,
}) => {
  const cards = [
    {
      title: 'Uploaded Papers',
      value: paperCount.toLocaleString(),
      subtitle: 'Indexed in library',
      icon: 'description',
      color: 'text-primary',
    },
    {
      title: 'Total Words',
      value: totalWords > 0 ? totalWords.toLocaleString() : '0',
      subtitle: 'Extracted tokens',
      icon: 'format_size',
      color: 'text-secondary',
    },
    {
      title: 'Topics',
      value: topicCount > 0 ? topicCount.toString() : '0',
      subtitle: 'LDA clusters',
      icon: 'topic',
      color: 'text-primary',
    },
    {
      title: 'Similarity',
      value: typeof similarityScore === 'number' ? `${(similarityScore * 100).toFixed(1)}%` : similarityScore,
      subtitle: 'Corpus match',
      icon: 'compare_arrows',
      color: 'text-primary',
    },
    {
      title: 'Entities',
      value: entityCount > 0 ? entityCount.toLocaleString() : '0',
      subtitle: 'spaCy NER',
      icon: 'category',
      color: 'text-secondary',
    },
    {
      title: 'Keywords',
      value: keywordCount > 0 ? keywordCount.toLocaleString() : '0',
      subtitle: 'TF-IDF terms',
      icon: 'key',
      color: 'text-primary',
    },
  ];

  return (
    <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 w-full">
      {cards.map((card, idx) => (
        <div
          key={idx}
          className="p-3.5 rounded bg-surface-container border border-outline-variant hover:border-primary/40 transition-colors flex flex-col justify-between"
        >
          <div className="flex items-center justify-between">
            <span className={`material-symbols-outlined text-[20px] ${card.color}`}>
              {card.icon}
            </span>
            <span className="text-[10px] font-mono uppercase px-1.5 py-0.5 rounded bg-surface-variant text-on-surface-variant border border-outline-variant/60">
              Live
            </span>
          </div>

          <div className="mt-2.5">
            <div className="text-headline-sm font-headline font-bold text-on-surface tracking-tight">
              {card.value}
            </div>
            <div className="text-ui-label-sm font-semibold text-on-surface truncate mt-0.5">{card.title}</div>
            <div className="text-mono-label font-mono text-[10px] text-on-surface-variant truncate">
              {card.subtitle}
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default TopStatisticsOverview;
