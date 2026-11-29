import React from 'react';
import Button from '../shared/Button';

interface ComparisonErrorProps {
  error: string;
  onRetry: () => void;
}

export const ComparisonError: React.FC<ComparisonErrorProps> = ({
  error,
  onRetry,
}) => {
  return (
    <div className="bg-surface-container border border-error/40 rounded p-6 text-center space-y-3 max-w-lg mx-auto my-8">
      <div className="w-10 h-10 rounded bg-error/10 border border-error/20 text-error flex items-center justify-center mx-auto">
        <span className="material-symbols-outlined text-[20px]">warning</span>
      </div>
      <div className="space-y-1">
        <h4 className="text-ui-label-md font-headline font-semibold text-error">
          Comparison Error
        </h4>
        <p className="text-xs text-on-surface-variant font-mono">{error}</p>
      </div>
      <Button
        onClick={onRetry}
        variant="danger"
        size="sm"
        leftIcon={<span className="material-symbols-outlined text-[16px]">refresh</span>}
      >
        Retry Comparison
      </Button>
    </div>
  );
};

export default ComparisonError;
