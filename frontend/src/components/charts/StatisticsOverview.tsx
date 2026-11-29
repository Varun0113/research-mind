import React from 'react';
import { StatsOverviewData } from '../../types/Visualization';

interface StatisticsOverviewProps {
  data: StatsOverviewData;
}

export const StatisticsOverview: React.FC<StatisticsOverviewProps> = ({ data }) => {
  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      <div className="flex items-center justify-between border-b border-outline-variant pb-3">
        <h3 className="text-ui-label-md font-headline font-semibold text-on-surface">Document Analytics Overview</h3>
        <span className="text-[10px] font-mono text-primary bg-primary/10 px-2 py-0.5 rounded border border-primary/20">
          {data.processing_time_ms} ms
        </span>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div className="bg-surface-container-low p-3 rounded border border-outline-variant space-y-1">
          <span className="text-[10px] font-mono text-on-surface-variant">Total Words</span>
          <p className="text-ui-label-lg font-headline font-bold text-on-surface">{data.word_count.toLocaleString()}</p>
        </div>

        <div className="bg-surface-container-low p-3 rounded border border-outline-variant space-y-1">
          <span className="text-[10px] font-mono text-on-surface-variant">Unique Vocabulary</span>
          <p className="text-ui-label-lg font-headline font-bold text-secondary">{data.unique_words.toLocaleString()}</p>
        </div>

        <div className="bg-surface-container-low p-3 rounded border border-outline-variant space-y-1">
          <span className="text-[10px] font-mono text-on-surface-variant">Lexical Density</span>
          <p className="text-ui-label-lg font-headline font-bold text-primary">{data.vocabulary_density}%</p>
        </div>

        <div className="bg-surface-container-low p-3 rounded border border-outline-variant space-y-1">
          <span className="text-[10px] font-mono text-on-surface-variant">Total Sentences</span>
          <p className="text-ui-label-lg font-headline font-bold text-primary">{data.sentence_count}</p>
        </div>
      </div>
    </div>
  );
};

export default StatisticsOverview;
