import React from 'react';

export interface SkeletonLoaderProps {
  type?: 'card' | 'text' | 'chart' | 'table';
  count?: number;
  className?: string;
}

export const SkeletonLoader: React.FC<SkeletonLoaderProps> = ({
  type = 'card',
  count = 1,
  className = '',
}) => {
  const renderItems = () => {
    return Array.from({ length: count }).map((_, idx) => {
      if (type === 'text') {
        return (
          <div key={idx} className="space-y-2 w-full">
            <div className="h-3.5 bg-surface-container-high rounded animate-shimmer w-3/4"></div>
            <div className="h-3.5 bg-surface-container-high rounded animate-shimmer w-1/2"></div>
          </div>
        );
      }

      if (type === 'chart') {
        return (
          <div
            key={idx}
            className="p-5 bg-surface-container border border-outline-variant rounded space-y-4 w-full"
          >
            <div className="h-4 bg-surface-container-high rounded animate-shimmer w-1/3"></div>
            <div className="h-44 bg-surface-container-low rounded animate-shimmer w-full"></div>
          </div>
        );
      }

      if (type === 'table') {
        return (
          <div key={idx} className="p-4 bg-surface-container border border-outline-variant rounded space-y-3 w-full">
            <div className="h-7 bg-surface-container-high rounded animate-shimmer w-full"></div>
            <div className="h-5 bg-surface-container-low rounded animate-shimmer w-full"></div>
            <div className="h-5 bg-surface-container-low rounded animate-shimmer w-full"></div>
          </div>
        );
      }

      return (
        <div
          key={idx}
          className="p-5 bg-surface-container border border-outline-variant rounded space-y-3 w-full"
        >
          <div className="h-3.5 bg-surface-container-high rounded animate-shimmer w-1/2"></div>
          <div className="h-6 bg-surface-container-high rounded animate-shimmer w-1/4"></div>
          <div className="h-3 bg-surface-container-low rounded animate-shimmer w-3/4"></div>
        </div>
      );
    });
  };

  return <div className={`space-y-3.5 ${className}`}>{renderItems()}</div>;
};

export default SkeletonLoader;
