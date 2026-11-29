import React from 'react';
import { TopicAlignmentItem } from '../../types/Comparison';

interface TopicAlignmentCardProps {
  topicAlignment: TopicAlignmentItem[];
  paper1Title: string;
  paper2Title: string;
}

export const TopicAlignmentCard: React.FC<TopicAlignmentCardProps> = ({
  topicAlignment,
  paper1Title,
  paper2Title,
}) => {
  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      <div className="border-b border-outline-variant pb-2.5">
        <h3 className="text-ui-label-md font-headline font-semibold text-on-surface flex items-center space-x-2">
          <span className="w-2 h-2 rounded-full bg-primary"></span>
          <span>LDA Topic Alignment &amp; Cross-Paper Matching</span>
        </h3>
        <p className="text-ui-label-sm font-ui text-on-surface-variant mt-0.5">
          Maps Latent Dirichlet Allocation (LDA) topics from Paper A to matches in Paper B
        </p>
      </div>

      {topicAlignment.length === 0 ? (
        <p className="text-ui-label-sm font-ui text-on-surface-variant italic py-2">
          No topic alignment available.
        </p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5 pt-1">
          {topicAlignment.map((item, idx) => (
            <div
              key={idx}
              className="bg-surface-container-low border border-outline-variant rounded p-3.5 space-y-2.5"
            >
              <div className="flex items-center justify-between border-b border-outline-variant pb-2">
                <span className="text-ui-label-sm font-headline font-semibold text-on-surface">
                  Topic Alignment Pair #{idx + 1}
                </span>
                <span className="text-[10px] font-mono font-bold text-primary bg-primary/10 px-2 py-0.5 rounded border border-primary/20">
                  Match: {(item.alignment_score * 100).toFixed(1)}%
                </span>
              </div>

              {/* Paper A Topic */}
              <div className="space-y-1 text-xs">
                <div className="text-[11px] font-mono font-semibold text-primary truncate">
                  Paper A Topic #{item.topic_1_id + 1} ({paper1Title})
                </div>
                <div className="flex flex-wrap gap-1">
                  {item.topic_1_keywords.map((kw, kIdx) => (
                    <span
                      key={kIdx}
                      className="px-2 py-0.5 rounded text-[10px] font-serif bg-surface text-on-surface border border-outline-variant"
                    >
                      {kw}
                    </span>
                  ))}
                </div>
              </div>

              {/* Paper B Aligned Topic */}
              <div className="space-y-1 text-xs pt-1">
                <div className="text-[11px] font-mono font-semibold text-secondary truncate">
                  Paper B Matched Topic #{item.topic_2_id + 1} ({paper2Title})
                </div>
                <div className="flex flex-wrap gap-1">
                  {item.topic_2_keywords.map((kw, kIdx) => (
                    <span
                      key={kIdx}
                      className="px-2 py-0.5 rounded text-[10px] font-serif bg-surface text-on-surface border border-outline-variant"
                    >
                      {kw}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default TopicAlignmentCard;
