import React from 'react';

export const LoadingComparison: React.FC = () => {
  return (
    <div className="space-y-4">
      {/* Banner Skeleton */}
      <div className="bg-surface-container border border-outline-variant rounded p-5 h-44 space-y-3 animate-shimmer">
        <div className="h-4 bg-surface-container-high rounded w-1/4"></div>
        <div className="h-7 bg-surface-container-high rounded w-1/2"></div>
        <div className="grid grid-cols-3 gap-3 pt-2">
          <div className="h-14 bg-surface-container-low rounded"></div>
          <div className="h-14 bg-surface-container-low rounded"></div>
          <div className="h-14 bg-surface-container-low rounded"></div>
        </div>
      </div>

      {/* Cards Skeleton */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-surface-container border border-outline-variant rounded p-5 h-56 animate-shimmer"></div>
        <div className="bg-surface-container border border-outline-variant rounded p-5 h-56 animate-shimmer"></div>
      </div>
    </div>
  );
};

export default LoadingComparison;
