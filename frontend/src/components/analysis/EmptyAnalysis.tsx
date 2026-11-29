import React from 'react';
import Button from '../shared/Button';

interface EmptyAnalysisProps {
  onSelectUpload?: () => void;
}

export const EmptyAnalysis: React.FC<EmptyAnalysisProps> = ({
  onSelectUpload,
}) => {
  return (
    <div className="bg-surface-container border border-outline-variant rounded p-12 text-center space-y-4 max-w-lg mx-auto my-10">
      <div className="w-14 h-14 rounded bg-surface-container-high border border-outline-variant text-primary flex items-center justify-center mx-auto">
        <span className="material-symbols-outlined text-[28px]">article</span>
      </div>

      <div className="space-y-1">
        <h3 className="text-headline-sm font-headline font-semibold text-on-surface">
          No Paper Selected
        </h3>
        <p className="text-ui-label-sm font-ui text-on-surface-variant max-w-sm mx-auto">
          Upload a research paper or select an existing paper from your Library to view complete NLP analytics.
        </p>
      </div>

      {onSelectUpload && (
        <Button
          variant="primary"
          size="md"
          onClick={onSelectUpload}
          leftIcon={<span className="material-symbols-outlined text-[18px]">upload</span>}
          className="mt-2"
        >
          Upload Paper
        </Button>
      )}
    </div>
  );
};

export default EmptyAnalysis;
