import React from 'react';

export interface QueuedFile {
  /** The raw File object. */
  file: File;
  /** Upload status for this file. */
  status: 'pending' | 'uploading' | 'success' | 'error';
  /** Upload progress percentage (0–100). */
  progress: number;
  /** Error message if status === 'error'. */
  errorMessage?: string;
}

interface FileQueueProps {
  files: QueuedFile[];
  /** Called when user clicks the remove button for a file. */
  onRemove: (index: number) => void;
}

function formatBytes(bytes: number): string {
  if (!bytes) return '0 B';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

const statusColors: Record<QueuedFile['status'], string> = {
  pending: 'text-on-surface-variant',
  uploading: 'text-primary',
  success: 'text-success',
  error: 'text-error',
};

const statusLabels: Record<QueuedFile['status'], string> = {
  pending: 'Queued',
  uploading: 'Uploading…',
  success: 'Ready',
  error: 'Failed',
};

export const FileQueue: React.FC<FileQueueProps> = ({ files, onRemove }) => {
  if (files.length === 0) return null;

  return (
    <div id="file-queue" className="flex flex-col gap-2 mt-4">
      {files.map((item, index) => (
        <div
          key={`${item.file.name}-${index}`}
          className="bg-surface-container border border-outline-variant rounded p-3"
        >
          {/* File row */}
          <div className="flex items-center gap-3">
            <span
              className="material-symbols-outlined text-primary text-[22px] shrink-0"
              style={{ fontVariationSettings: "'FILL' 1" }}
            >
              description
            </span>

            {/* Name + size */}
            <div className="flex-1 overflow-hidden font-ui">
              <p className="m-0 text-on-surface text-ui-label-sm font-semibold truncate">
                {item.file.name}
              </p>
              <p className="m-0 text-on-surface-variant font-mono text-[11px]">
                {formatBytes(item.file.size)}
              </p>
            </div>

            {/* Status badge */}
            <span
              className={`font-mono text-[11px] font-semibold min-w-[60px] text-right ${statusColors[item.status]}`}
            >
              {statusLabels[item.status]}
            </span>

            {/* Remove button */}
            {item.status !== 'uploading' && (
              <button
                type="button"
                id={`remove-file-${index}`}
                aria-label={`Remove ${item.file.name}`}
                onClick={() => onRemove(index)}
                className="text-on-surface-variant hover:text-error text-xs p-1 cursor-pointer transition-colors"
              >
                <span className="material-symbols-outlined text-[16px]">close</span>
              </button>
            )}
          </div>

          {/* Progress bar */}
          {item.status === 'uploading' && (
            <div className="mt-2 h-1 bg-surface-variant rounded-full overflow-hidden">
              <div
                className="h-full bg-primary rounded-full transition-all duration-200"
                style={{ width: `${item.progress}%` }}
              />
            </div>
          )}

          {/* Error message */}
          {item.status === 'error' && item.errorMessage && (
            <p className="mt-1 text-error font-ui text-[11px]">
              {item.errorMessage}
            </p>
          )}
        </div>
      ))}
    </div>
  );
};

export default FileQueue;
