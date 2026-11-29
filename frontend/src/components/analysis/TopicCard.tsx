import React from 'react';
import { TopicItem } from '../../types/Analysis';

interface TopicCardProps {
  topics: TopicItem[];
}

export const TopicCard: React.FC<TopicCardProps> = ({ topics }) => {
  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      <div className="flex items-center space-x-3 border-b border-outline-variant pb-3">
        <div className="w-9 h-9 rounded bg-primary-container border border-primary/30 flex items-center justify-center text-primary shrink-0">
          <span className="material-symbols-outlined text-[20px]">topic</span>
        </div>
        <div>
          <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">
            LDA Topic Modeling ({topics.length} Topics)
          </h3>
          <p className="text-ui-label-sm font-ui text-on-surface-variant">
            Unsupervised latent topic clusters extracted from document vocabulary
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-3.5">
        {topics.map((topic) => (
          <div
            key={topic.topic_id}
            className="bg-surface-container-low border border-outline-variant rounded p-3.5 space-y-3 hover:border-primary/40 transition-colors group flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-ui-label-sm font-headline font-semibold text-primary">
                  Topic #{topic.topic_id}
                </span>
                <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-surface text-on-surface-variant border border-outline-variant">
                  {(topic.weight * 100).toFixed(0)}%
                </span>
              </div>

              <div className="flex flex-wrap gap-1">
                {topic.keywords.map((kw, kIdx) => (
                  <span
                    key={kIdx}
                    className="px-2 py-0.5 rounded bg-surface text-on-surface text-xs font-serif border border-outline-variant/60"
                  >
                    {kw}
                  </span>
                ))}
              </div>
            </div>

            {/* Weight Bar */}
            <div className="w-full bg-surface h-1 rounded-full overflow-hidden mt-2">
              <div
                className="bg-primary h-full rounded-full transition-all duration-300"
                style={{ width: `${Math.min(topic.weight * 100, 100)}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default TopicCard;
