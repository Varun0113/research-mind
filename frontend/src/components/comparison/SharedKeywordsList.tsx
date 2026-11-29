import React from 'react';

interface SharedKeywordsListProps {
  sharedKeywords: string[];
  overlapPercentage: number;
}

export const SharedKeywordsList: React.FC<SharedKeywordsListProps> = ({
  sharedKeywords,
  overlapPercentage,
}) => {
  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-3">
      <div className="flex items-center justify-between border-b border-outline-variant pb-2.5">
        <div>
          <h3 className="text-ui-label-md font-headline font-semibold text-on-surface flex items-center space-x-2">
            <span className="w-2 h-2 rounded-full bg-primary"></span>
            <span>Shared Keywords Overlap ({sharedKeywords.length})</span>
          </h3>
          <p className="text-ui-label-sm font-ui text-on-surface-variant mt-0.5">
            Key concepts present in both Paper A and Paper B
          </p>
        </div>
        <span className="text-[11px] font-mono text-primary font-semibold bg-primary/10 px-2 py-0.5 rounded border border-primary/20">
          {overlapPercentage}% Overlap
        </span>
      </div>

      {sharedKeywords.length === 0 ? (
        <p className="text-ui-label-sm font-ui text-on-surface-variant italic py-2">
          No shared keywords found between the two papers.
        </p>
      ) : (
        <div className="flex flex-wrap gap-1.5 pt-1">
          {sharedKeywords.map((kw, idx) => (
            <span
              key={idx}
              className="px-2.5 py-1 rounded text-xs font-mono bg-primary/10 border border-primary/20 text-primary"
            >
              {kw}
            </span>
          ))}
        </div>
      )}
    </div>
  );
};

export default SharedKeywordsList;
