import React from 'react';
import Button from '../shared/Button';

interface EmptyComparisonProps {
  onSelectUpload?: () => void;
  paperCount: number;
}

export const EmptyComparison: React.FC<EmptyComparisonProps> = ({
  onSelectUpload,
  paperCount,
}) => {
  return (
    <div className="bg-surface-container border border-outline-variant rounded p-10 text-center space-y-4 max-w-lg mx-auto my-8">
      <div className="w-12 h-12 rounded bg-surface-container-high border border-outline-variant text-primary flex items-center justify-center mx-auto">
        <span className="material-symbols-outlined text-[24px]">compare_arrows</span>
      </div>

      <div className="space-y-1">
        <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">
          Comparison Workspace
        </h3>
        <p className="text-ui-label-sm font-ui text-on-surface-variant max-w-md mx-auto">
          {paperCount < 2
            ? `You need at least 2 uploaded papers to run a comparative NLP analysis. You currently have ${paperCount} uploaded.`
            : 'Select two distinct papers from the dropdowns above and click "Run Side-by-Side Comparison".'}
        </p>
      </div>

      {paperCount < 2 && onSelectUpload && (
        <Button
          onClick={onSelectUpload}
          variant="primary"
          size="sm"
          leftIcon={<span className="material-symbols-outlined text-[16px]">upload</span>}
        >
          Go to Upload PDFs
        </Button>
      )}
    </div>
  );
};

export default EmptyComparison;
