import React, { useCallback, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import DropZone from '../components/upload/DropZone';
import FileQueue, { QueuedFile } from '../components/upload/FileQueue';
import UploadProgressBar from '../components/upload/UploadProgressBar';
import { uploadPaper } from '../services/api';
import { usePapers } from '../store/PapersContext';
import { PaperMeta } from '../types/Paper';
import PageWrapper from '../components/layout/PageWrapper';
import Card, { CardTitle, CardHeader } from '../components/shared/Card';
import Button from '../components/shared/Button';

interface Toast {
  id: string;
  type: 'success' | 'error';
  message: string;
  paperId?: string;
}

function extractErrorMessage(err: unknown): string {
  if (
    err &&
    typeof err === 'object' &&
    'response' in err &&
    (err as { response?: { data?: { detail?: string } } }).response?.data?.detail
  ) {
    return String((err as { response: { data: { detail: string } } }).response.data.detail);
  }
  if (err instanceof Error) return err.message;
  return 'An unexpected error occurred.';
}

function formatBytes(bytes: number): string {
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export const UploadPage: React.FC = () => {
  const navigate = useNavigate();
  const { papers, addPaper, removePaper, setActivePaper } = usePapers();

  const [queue, setQueue] = useState<QueuedFile[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [overallProgress, setOverallProgress] = useState(0);
  const [toasts, setToasts] = useState<Toast[]>([]);

  const handleFilesSelected = useCallback((files: File[]) => {
    setQueue((prev) => [
      ...prev,
      ...files.map((f) => ({
        file: f,
        status: 'pending' as const,
        progress: 0,
      })),
    ]);
  }, []);

  const handleRemove = useCallback((index: number) => {
    setQueue((prev) => prev.filter((_, i) => i !== index));
  }, []);

  const addToast = (toast: Omit<Toast, 'id'>) => {
    const id = `${Date.now()}-${Math.random()}`;
    setToasts((prev) => [...prev, { ...toast, id }]);
    setTimeout(() => {
      setToasts((t) => t.filter((x) => x.id !== id));
    }, 6000);
  };

  const handleUpload = async () => {
    const pending = queue.filter((q) => q.status === 'pending');
    if (pending.length === 0) return;

    setIsUploading(true);
    setOverallProgress(0);

    let doneCount = 0;

    for (let i = 0; i < queue.length; i++) {
      if (queue[i].status !== 'pending') continue;

      setQueue((prev) =>
        prev.map((item, idx) =>
          idx === i ? { ...item, status: 'uploading', progress: 0 } : item,
        ),
      );

      try {
        const meta: PaperMeta = await uploadPaper(queue[i].file, (pct) => {
          setQueue((prev) =>
            prev.map((item, idx) =>
              idx === i ? { ...item, progress: pct } : item,
            ),
          );
        });

        setQueue((prev) =>
          prev.map((item, idx) =>
            idx === i ? { ...item, status: 'success', progress: 100 } : item,
          ),
        );

        addPaper(meta);
        setActivePaper(meta.paper_id);
        addToast({
          type: 'success',
          message: `"${meta.title}" uploaded successfully.`,
          paperId: meta.paper_id,
        });
      } catch (err) {
        const msg = extractErrorMessage(err);
        setQueue((prev) =>
          prev.map((item, idx) =>
            idx === i
              ? { ...item, status: 'error', errorMessage: msg }
              : item,
          ),
        );
        addToast({
          type: 'error',
          message: `Failed to upload "${queue[i].file.name}": ${msg}`,
        });
      }

      doneCount++;
      setOverallProgress(Math.round((doneCount / pending.length) * 100));
    }

    setIsUploading(false);
  };

  const pendingCount = queue.filter((q) => q.status === 'pending').length;

  return (
    <PageWrapper>
      <div className="space-y-6">
        {/* Header Title */}
        <div className="space-y-1">
          <h2 className="text-headline-md font-headline font-semibold text-on-surface flex items-center gap-2.5">
            <span className="material-symbols-outlined text-primary text-[24px]">cloud_upload</span>
            PDF Upload Workspace
          </h2>
          <p className="text-ui-label-sm font-ui text-on-surface-variant">
            Upload PDF research papers for PyMuPDF text extraction, spaCy NLP analysis, and LDA topic modeling.
          </p>
        </div>

        {/* Toasts */}
        {toasts.length > 0 && (
          <div className="space-y-2">
            {toasts.map((toast) => (
              <div
                key={toast.id}
                role="alert"
                className={`p-4 rounded border flex items-center justify-between gap-3 text-ui-label-sm font-ui ${
                  toast.type === 'success'
                    ? 'bg-surface-container-high border-success/50 text-success'
                    : 'bg-surface-container-high border-error/50 text-error'
                }`}
              >
                <div className="flex items-center gap-2">
                  <span className="material-symbols-outlined text-[18px]">
                    {toast.type === 'success' ? 'check_circle' : 'warning'}
                  </span>
                  <span>{toast.message}</span>
                </div>

                {toast.type === 'success' && toast.paperId && (
                  <Button
                    variant="primary"
                    size="sm"
                    onClick={() => {
                      if (toast.paperId) setActivePaper(toast.paperId);
                      navigate('/analysis');
                    }}
                    rightIcon={<span className="material-symbols-outlined text-[16px]">arrow_forward</span>}
                  >
                    View Analysis
                  </Button>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Drop Zone Card */}
        <Card variant="surface" className="space-y-4">
          <DropZone onFilesSelected={handleFilesSelected} disabled={isUploading} />

          {/* File Queue */}
          <FileQueue files={queue} onRemove={handleRemove} />

          {/* Upload Progress */}
          {isUploading && (
            <UploadProgressBar
              progress={overallProgress}
              label={`Uploading ${pendingCount} file${pendingCount !== 1 ? 's' : ''}…`}
            />
          )}

          {/* Upload Action Button */}
          {pendingCount > 0 && (
            <Button
              variant="primary"
              size="lg"
              className="w-full"
              disabled={isUploading}
              onClick={handleUpload}
            >
              {isUploading
                ? `Uploading… (${overallProgress}%)`
                : `Upload ${pendingCount} PDF Paper${pendingCount !== 1 ? 's' : ''}`}
            </Button>
          )}
        </Card>

        {/* Uploaded Papers Store Table */}
        {papers.length > 0 && (
          <Card variant="surface" className="space-y-4">
            <CardHeader className="pb-3 border-outline-variant">
              <CardTitle className="text-ui-label-md font-headline font-semibold text-on-surface flex items-center justify-between w-full">
                <span className="flex items-center gap-2">
                  <span className="material-symbols-outlined text-primary text-[18px]">description</span>
                  Uploaded Papers Store ({papers.length})
                </span>
                <span className="text-[11px] font-mono text-on-surface-variant">Available in Session</span>
              </CardTitle>
            </CardHeader>

            <div className="space-y-3">
              {papers.map((paper) => (
                <div
                  key={paper.paper_id}
                  className="p-4 rounded bg-surface-container-low border border-outline-variant flex flex-col md:flex-row md:items-center justify-between gap-4 transition-colors hover:border-primary/40"
                >
                  <div className="space-y-1 min-w-0">
                    <h4 className="text-ui-label-sm font-semibold text-on-surface truncate">
                      {paper.title || paper.filename}
                    </h4>
                    <p className="text-mono-label text-[11px] text-on-surface-variant font-mono">
                      {paper.page_count} pages • {paper.word_count.toLocaleString()} words •{' '}
                      {formatBytes(paper.character_count)}
                    </p>
                  </div>

                  <div className="flex items-center gap-2 shrink-0">
                    <Button
                      variant="primary"
                      size="sm"
                      onClick={() => {
                        setActivePaper(paper.paper_id);
                        navigate('/analysis');
                      }}
                    >
                      Analyse
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => removePaper(paper.paper_id)}
                      leftIcon={<span className="material-symbols-outlined text-[16px] text-error">delete</span>}
                    >
                      Delete
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        )}
      </div>
    </PageWrapper>
  );
};

export default UploadPage;
