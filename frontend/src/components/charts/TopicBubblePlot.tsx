import React from 'react';
import { TopicData } from '../../types/Visualization';

interface TopicBubblePlotProps {
  topics: TopicData[];
}

export const TopicBubblePlot: React.FC<TopicBubblePlotProps> = ({ topics }) => {
  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      <div className="flex items-center justify-between border-b border-outline-variant pb-3">
        <h3 className="text-ui-label-md font-headline font-semibold text-on-surface">LDA Topic Clusters</h3>
        <span className="text-[10px] font-mono text-primary bg-primary/10 px-2 py-0.5 rounded border border-primary/20">
          scikit-learn LDA
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {topics.map((t) => (
          <div
            key={t.topic_id}
            className="p-3 bg-surface-container-low rounded border border-outline-variant space-y-2 hover:border-primary/40 transition-colors"
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold font-headline text-primary">
                Topic #{t.topic_id + 1}
              </span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {t.keywords.map((kw, i) => (
                <span
                  key={i}
                  className="px-2 py-0.5 rounded bg-primary/10 text-primary text-[10px] font-mono border border-primary/20"
                >
                  {kw}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default TopicBubblePlot;
