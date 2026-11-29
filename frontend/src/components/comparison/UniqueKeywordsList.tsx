import React from 'react';

interface UniqueKeywordsListProps {
  uniqueToPaper1: string[];
  uniqueToPaper2: string[];
  paper1Title: string;
  paper2Title: string;
}

export const UniqueKeywordsList: React.FC<UniqueKeywordsListProps> = ({
  uniqueToPaper1,
  uniqueToPaper2,
  paper1Title,
  paper2Title,
}) => {
  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      <div className="border-b border-outline-variant pb-2.5">
        <h3 className="text-ui-label-md font-headline font-semibold text-on-surface flex items-center space-x-2">
          <span className="w-2 h-2 rounded-full bg-primary"></span>
          <span>Unique Domain Keywords</span>
        </h3>
        <p className="text-ui-label-sm font-ui text-on-surface-variant mt-0.5">
          Keywords exclusive to Paper A or Paper B indicating distinct focus areas
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Paper A Unique */}
        <div className="bg-surface-container-low border border-primary/20 rounded p-3.5 space-y-2.5">
          <div className="flex items-center justify-between border-b border-outline-variant pb-2">
            <span className="text-ui-label-sm font-semibold text-primary truncate max-w-[200px]">
              {paper1Title}
            </span>
            <span className="text-[10px] font-mono bg-primary/10 text-primary px-2 py-0.5 rounded border border-primary/20">
              {uniqueToPaper1.length} keywords
            </span>
          </div>

          {uniqueToPaper1.length === 0 ? (
            <p className="text-xs text-on-surface-variant italic font-ui">No unique keywords.</p>
          ) : (
            <div className="flex flex-wrap gap-1 pt-1">
              {uniqueToPaper1.map((kw, idx) => (
                <span
                  key={idx}
                  className="px-2 py-0.5 rounded text-xs font-mono bg-primary/10 border border-primary/20 text-primary"
                >
                  {kw}
                </span>
              ))}
            </div>
          )}
        </div>

        {/* Paper B Unique */}
        <div className="bg-surface-container-low border border-secondary/20 rounded p-3.5 space-y-2.5">
          <div className="flex items-center justify-between border-b border-outline-variant pb-2">
            <span className="text-ui-label-sm font-semibold text-secondary truncate max-w-[200px]">
              {paper2Title}
            </span>
            <span className="text-[10px] font-mono bg-secondary/15 text-secondary px-2 py-0.5 rounded border border-secondary/25">
              {uniqueToPaper2.length} keywords
            </span>
          </div>

          {uniqueToPaper2.length === 0 ? (
            <p className="text-xs text-on-surface-variant italic font-ui">No unique keywords.</p>
          ) : (
            <div className="flex flex-wrap gap-1 pt-1">
              {uniqueToPaper2.map((kw, idx) => (
                <span
                  key={idx}
                  className="px-2 py-0.5 rounded text-xs font-mono bg-secondary/15 border border-secondary/25 text-secondary"
                >
                  {kw}
                </span>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default UniqueKeywordsList;
