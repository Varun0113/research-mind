import React from 'react';

export interface ProgressBarProps {
  progress: number;
  label?: string;
  showPercentage?: boolean;
  color?: 'primary' | 'secondary' | 'tertiary' | 'blue' | 'sky' | 'emerald' | 'purple';
  className?: string;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({
  progress,
  label,
  showPercentage = true,
  color = 'primary',
  className = '',
}) => {
  const colorGradients: Record<string, string> = {
    primary: 'bg-primary',
    secondary: 'bg-secondary',
    tertiary: 'bg-tertiary',
    blue: 'bg-primary',
    sky: 'bg-primary',
    emerald: 'bg-success',
    purple: 'bg-secondary',
  };

  const clampedProgress = Math.min(100, Math.max(0, progress));

  return (
    <div className={`space-y-1 w-full ${className}`}>
      {(label || showPercentage) && (
        <div className="flex justify-between items-center text-ui-label-sm font-ui text-on-surface-variant">
          {label && <span>{label}</span>}
          {showPercentage && <span className="font-mono text-on-surface">{clampedProgress}%</span>}
        </div>
      )}
      <div className="h-1.5 w-full bg-surface-variant rounded-full overflow-hidden border border-outline-variant/30">
        <div
          className={`h-full rounded-full ${colorGradients[color] || 'bg-primary'} transition-all duration-300 ease-out`}
          style={{ width: `${clampedProgress}%` }}
        />
      </div>
    </div>
  );
};

export default ProgressBar;
