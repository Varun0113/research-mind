import React from 'react';
import { PaperMeta } from '../../types/Paper';
import Button from '../shared/Button';
import Badge from '../shared/Badge';

interface PaperSelectorProps {
  papers: PaperMeta[];
  selectedPaper1Id: string | null;
  selectedPaper2Id: string | null;
  onSelectPaper1: (paperId: string) => void;
  onSelectPaper2: (paperId: string) => void;
  onRunComparison: () => void;
  isLoading: boolean;
}

export const PaperSelector: React.FC<PaperSelectorProps> = ({
  papers,
  selectedPaper1Id,
  selectedPaper2Id,
  onSelectPaper1,
  onSelectPaper2,
  onRunComparison,
  isLoading,
}) => {
  const paper1 = papers.find((p) => p.paper_id === selectedPaper1Id);
  const paper2 = papers.find((p) => p.paper_id === selectedPaper2Id);

  const canCompare =
    selectedPaper1Id &&
    selectedPaper2Id &&
    selectedPaper1Id !== selectedPaper2Id &&
    !isLoading;

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      <div>
        <h2 className="text-ui-label-lg font-headline font-semibold text-on-surface flex items-center space-x-2">
          <span className="material-symbols-outlined text-primary text-[20px]">compare_arrows</span>
          <span>Paper Comparison Selector</span>
        </h2>
        <p className="text-ui-label-sm font-ui text-on-surface-variant mt-0.5">
          Select two distinct uploaded research papers to calculate similarity scores and side-by-side analytics.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Paper A / 1 Selector */}
        <div className="bg-surface-container-low border border-primary/30 rounded p-4 space-y-2.5">
          <div className="flex items-center justify-between">
            <Badge variant="primary" size="sm">
              Paper A (Primary)
            </Badge>
            {paper1 && (
              <span className="text-[10px] text-on-surface-variant font-mono">
                {paper1.page_count} pages • {paper1.word_count.toLocaleString()} words
              </span>
            )}
          </div>

          <select
            value={selectedPaper1Id || ''}
            onChange={(e) => onSelectPaper1(e.target.value)}
            className="w-full bg-surface border border-outline-variant text-on-surface text-ui-label-sm font-ui rounded px-3 py-2 focus:outline-none focus:border-primary transition-colors cursor-pointer"
          >
            <option value="" disabled>
              -- Select Paper A --
            </option>
            {papers.map((p) => (
              <option
                key={p.paper_id}
                value={p.paper_id}
                disabled={p.paper_id === selectedPaper2Id}
              >
                {p.title || p.filename}
              </option>
            ))}
          </select>

          {paper1 && (
            <div className="text-ui-label-sm text-on-surface font-medium truncate pt-0.5">
              <span className="text-on-surface-variant">Title: </span>
              {paper1.title || paper1.filename}
            </div>
          )}
        </div>

        {/* Paper B / 2 Selector */}
        <div className="bg-surface-container-low border border-secondary/30 rounded p-4 space-y-2.5">
          <div className="flex items-center justify-between">
            <Badge variant="accent" size="sm">
              Paper B (Comparison)
            </Badge>
            {paper2 && (
              <span className="text-[10px] text-on-surface-variant font-mono">
                {paper2.page_count} pages • {paper2.word_count.toLocaleString()} words
              </span>
            )}
          </div>

          <select
            value={selectedPaper2Id || ''}
            onChange={(e) => onSelectPaper2(e.target.value)}
            className="w-full bg-surface border border-outline-variant text-on-surface text-ui-label-sm font-ui rounded px-3 py-2 focus:outline-none focus:border-secondary transition-colors cursor-pointer"
          >
            <option value="" disabled>
              -- Select Paper B --
            </option>
            {papers.map((p) => (
              <option
                key={p.paper_id}
                value={p.paper_id}
                disabled={p.paper_id === selectedPaper1Id}
              >
                {p.title || p.filename}
              </option>
            ))}
          </select>

          {paper2 && (
            <div className="text-ui-label-sm text-on-surface font-medium truncate pt-0.5">
              <span className="text-on-surface-variant">Title: </span>
              {paper2.title || paper2.filename}
            </div>
          )}
        </div>
      </div>

      <div className="flex justify-end pt-1">
        <Button
          onClick={onRunComparison}
          disabled={!canCompare}
          isLoading={isLoading}
          variant="primary"
          size="md"
          leftIcon={<span className="material-symbols-outlined text-[18px]">compare_arrows</span>}
        >
          {isLoading ? 'Computing Comparison...' : 'Run Side-by-Side Comparison'}
        </Button>
      </div>
    </div>
  );
};

export default PaperSelector;
