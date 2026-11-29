import React from 'react';

export interface ErrorBannerProps {
  message: string;
  onRetry?: () => void;
  className?: string;
}

export const ErrorBanner: React.FC<ErrorBannerProps> = ({
  message,
  onRetry,
  className = '',
}) => {
  return (
    <div
      className={`p-4 rounded bg-error-container/20 border border-error/30 text-on-surface flex items-center justify-between gap-3 ${className}`}
      role="alert"
    >
      <div className="flex items-center gap-2.5">
        <span className="material-symbols-outlined text-error text-[20px] shrink-0">error</span>
        <span className="text-ui-label-sm font-ui text-on-surface">{message}</span>
      </div>
      {onRetry && (
        <button
          onClick={onRetry}
          className="px-3 py-1 bg-surface-container border border-outline-variant hover:border-primary text-xs font-ui rounded text-primary hover:bg-surface-container-high transition-colors shrink-0 cursor-pointer"
        >
          Retry
        </button>
      )}
    </div>
  );
};

export default ErrorBanner;
