import React from 'react';
import Button from './Button';

export interface EmptyStateProps {
  icon?: React.ReactNode | string;
  title: string;
  description: string;
  actionLabel?: string;
  onAction?: () => void;
  className?: string;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  icon,
  title,
  description,
  actionLabel,
  onAction,
  className = '',
}) => {
  return (
    <div
      className={`p-10 bg-surface-container border border-outline-variant rounded text-center flex flex-col items-center justify-center space-y-3.5 max-w-lg mx-auto my-6 ${className}`}
    >
      <div className="w-12 h-12 rounded bg-surface-container-high border border-outline-variant flex items-center justify-center text-primary">
        {typeof icon === 'string' ? (
          <span className="material-symbols-outlined text-[24px]">{icon}</span>
        ) : icon ? (
          icon
        ) : (
          <span className="material-symbols-outlined text-[24px]">description</span>
        )}
      </div>
      <div className="space-y-1">
        <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">{title}</h3>
        <p className="text-ui-label-sm font-ui text-on-surface-variant max-w-sm">{description}</p>
      </div>
      {actionLabel && onAction && (
        <Button variant="primary" size="sm" onClick={onAction} className="mt-2">
          {actionLabel}
        </Button>
      )}
    </div>
  );
};

export default EmptyState;
