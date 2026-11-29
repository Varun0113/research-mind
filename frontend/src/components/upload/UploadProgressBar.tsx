import React from 'react';

interface UploadProgressBarProps {
  /** Progress value from 0 to 100. */
  progress: number;
  /** Label shown above the bar (e.g. "Uploading 1 of 3…"). */
  label?: string;
}

export const UploadProgressBar: React.FC<UploadProgressBarProps> = ({
  progress,
  label,
}) => {
  const clamped = Math.min(100, Math.max(0, progress));

  return (
    <div
      id="upload-progress-bar"
      className="mt-4 space-y-1.5"
      aria-label="Upload progress"
      role="progressbar"
      aria-valuenow={clamped}
      aria-valuemin={0}
      aria-valuemax={100}
    >
      {label && (
        <div className="flex justify-between items-center text-ui-label-sm font-ui">
          <span className="text-on-surface-variant">{label}</span>
          <span className="text-primary font-mono font-semibold">{clamped}%</span>
        </div>
      )}

      {/* Track */}
      <div className="h-1.5 w-full bg-surface-variant rounded-full overflow-hidden">
        {/* Fill */}
        <div
          className="h-full bg-primary rounded-full transition-all duration-200"
          style={{ width: `${clamped}%` }}
        />
      </div>
    </div>
  );
};

export default UploadProgressBar;
