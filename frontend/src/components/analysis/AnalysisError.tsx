import React from 'react';
import Button from '../shared/Button';

interface AnalysisErrorProps {
  error: string;
  onRetry?: () => void;
}

export const AnalysisError: React.FC<AnalysisErrorProps> = ({
  error,
  onRetry,
}) => {
  return (
    <div className="bg-surface-container border border-error/40 rounded p-8 text-center space-y-4 max-w-lg mx-auto my-10">
      <div className="w-12 h-12 rounded bg-error/10 border border-error/20 text-error flex items-center justify-center mx-auto">
        <span className="material-symbols-outlined text-[24px]">error</span>
      </div>

      <div className="space-y-1">
        <h3 className="text-ui-label-lg font-headline font-semibold text-error">
          Failed to Load Analysis
        </h3>
        <p className="text-xs text-on-surface-variant font-mono">{error}</p>
      </div>

      {onRetry && (
        <Button
          variant="danger"
          size="sm"
          onClick={onRetry}
          leftIcon={<span className="material-symbols-outlined text-[16px]">refresh</span>}
        >
          Retry Analysis
        </Button>
      )}
    </div>
  );
};

export default AnalysisError;
