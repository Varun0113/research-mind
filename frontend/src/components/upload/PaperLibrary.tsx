import React, { useState, useMemo } from 'react';
import Button from '../shared/Button';
import Badge from '../shared/Badge';
import { usePapers } from '../../store/PapersContext';
import { PaperMeta, PaperHistoryItem } from '../../types/Paper';
import { downloadOriginalPdf, getPaperHistory, deletePaper as apiDeletePaper } from '../../services/api';

interface PaperLibraryProps {
  onNavigateTab: (tab: 'analytics' | 'comparison' | 'export') => void;
}

function formatBytes(bytes?: number): string {
  if (!bytes) return '0 B';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function formatDate(isoString: string): string {
  try {
    const d = new Date(isoString);
    return d.toLocaleDateString(undefined, {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  } catch {
    return isoString;
  }
}

export const PaperLibrary: React.FC<PaperLibraryProps> = ({ onNavigateTab }) => {
  const {
    papers,
    removePaper,
    removeBulkPapers,
    removeAllPapers,
    setActivePaper,
    updatePaperTitle,
    setSelectedComparisonPapers,
    activeProcessingStatus,
  } = usePapers();

  // Search, Filter, Sort State
  const [searchQuery, setSearchQuery] = useState('');
  const [filterType, setFilterType] = useState<'all' | 'pdf' | 'text' | 'completed' | 'processing'>('all');
  const [sortBy, setSortBy] = useState<'date' | 'name' | 'size' | 'pages' | 'status'>('date');

  // Multi-select state for Bulk Actions
  const [selectedIds, setSelectedIds] = useState<string[]>([]);

  // Modals & Action States
  const [renameTarget, setRenameTarget] = useState<{ id: string; title: string } | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<PaperMeta | null>(null);
  const [showBulkDeleteModal, setShowBulkDeleteModal] = useState<boolean>(false);
  const [showDeleteAllModal, setShowDeleteAllModal] = useState<boolean>(false);
  const [historyTarget, setHistoryTarget] = useState<{ paper: PaperMeta; items: PaperHistoryItem[] } | null>(null);
  const [isActionLoading, setIsActionLoading] = useState(false);
  const [toast, setToast] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  const showToast = (type: 'success' | 'error', text: string) => {
    setToast({ type, text });
    setTimeout(() => setToast(null), 4000);
  };

  // Filter and Sort Logic
  const filteredPapers = useMemo(() => {
    return papers
      .filter((p) => {
        const matchesQuery =
          p.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
          p.filename.toLowerCase().includes(searchQuery.toLowerCase());

        if (!matchesQuery) return false;

        if (filterType === 'pdf') return p.input_type === 'pdf';
        if (filterType === 'text') return p.input_type === 'text';
        if (filterType === 'completed') return p.status === 'Completed' || !p.status;
        if (filterType === 'processing') return p.status === 'Processing';

        return true;
      })
      .sort((a, b) => {
        if (sortBy === 'name') return a.title.localeCompare(b.title);
        if (sortBy === 'size') return (b.file_size_bytes || 0) - (a.file_size_bytes || 0);
        if (sortBy === 'pages') return b.page_count - a.page_count;
        if (sortBy === 'status') return (a.status || '').localeCompare(b.status || '');
        return new Date(b.upload_time).getTime() - new Date(a.upload_time).getTime();
      });
  }, [papers, searchQuery, filterType, sortBy]);

  const isAllSelected =
    filteredPapers.length > 0 && filteredPapers.every((p) => selectedIds.includes(p.paper_id));

  const toggleSelect = (id: string) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const toggleSelectAll = () => {
    if (isAllSelected) {
      setSelectedIds([]);
    } else {
      setSelectedIds(filteredPapers.map((p) => p.paper_id));
    }
  };

  const handleCompareSelected = () => {
    if (selectedIds.length === 2) {
      setSelectedComparisonPapers([selectedIds[0], selectedIds[1]]);
      onNavigateTab('comparison');
    }
  };

  const handleConfirmRename = async () => {
    if (!renameTarget || !renameTarget.title.trim()) return;
    setIsActionLoading(true);
    await updatePaperTitle(renameTarget.id, renameTarget.title.trim());
    setIsActionLoading(false);
    setRenameTarget(null);
    showToast('success', 'Document title updated successfully.');
  };

  const handleConfirmSingleDelete = async () => {
    if (!deleteTarget) return;
    setIsActionLoading(true);
    try {
      await apiDeletePaper(deleteTarget.paper_id);
    } catch {
      // Handled gracefully
    }
    removePaper(deleteTarget.paper_id);
    setSelectedIds((prev) => prev.filter((id) => id !== deleteTarget.paper_id));
    setIsActionLoading(false);
    setDeleteTarget(null);
    showToast('success', '1 document deleted successfully.');
  };

  const handleConfirmBulkDelete = async () => {
    if (selectedIds.length === 0) return;
    setIsActionLoading(true);
    const count = selectedIds.length;
    const ok = await removeBulkPapers(selectedIds);
    setIsActionLoading(false);
    setShowBulkDeleteModal(false);
    setSelectedIds([]);

    if (ok) {
      showToast('success', `${count} paper(s) deleted successfully.`);
    } else {
      showToast('error', 'Some paper deletions failed. Please try again.');
    }
  };

  const handleConfirmDeleteAll = async () => {
    setIsActionLoading(true);
    const count = papers.length;
    const ok = await removeAllPapers();
    setIsActionLoading(false);
    setShowDeleteAllModal(false);
    setSelectedIds([]);

    if (ok) {
      showToast('success', `All ${count} paper(s) deleted successfully.`);
    } else {
      showToast('error', 'Failed to delete all papers.');
    }
  };

  const handleOpenHistory = async (paper: PaperMeta) => {
    try {
      const items = await getPaperHistory(paper.paper_id);
      setHistoryTarget({ paper, items });
    } catch {
      setHistoryTarget({ paper, items: [] });
    }
  };

  return (
    <div className="space-y-5 w-full">
      {/* Toast Notification Banner */}
      {toast && (
        <div
          className={`p-3.5 px-4 rounded border flex items-center justify-between text-ui-label-sm font-ui shadow-xl animate-in slide-in-from-top-2 duration-300 ${
            toast.type === 'success'
              ? 'bg-surface-container-high border-success/50 text-success'
              : 'bg-surface-container-high border-error/50 text-error'
          }`}
        >
          <div className="flex items-center space-x-2">
            <span className="material-symbols-outlined text-[18px]">
              {toast.type === 'success' ? 'check_circle' : 'error'}
            </span>
            <span>{toast.text}</span>
          </div>
          <button onClick={() => setToast(null)} className="text-on-surface-variant hover:text-on-surface cursor-pointer">
            <span className="material-symbols-outlined text-[16px]">close</span>
          </button>
        </div>
      )}

      {/* Library Section Header & Controls */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between border-b border-outline-variant pb-3 gap-3">
        <div>
          <h2 className="font-headline text-headline-md font-semibold text-on-surface">
            Your Research Library
          </h2>
          <p className="font-serif text-content-body text-on-surface-variant text-[14px]">
            {papers.length} paper{papers.length !== 1 ? 's' : ''} indexed for NLP analysis
          </p>
        </div>

        {/* Search, Filter & Action Controls */}
        <div className="flex flex-wrap items-center gap-2">
          {/* Search Box */}
          <div className="relative">
            <input
              type="text"
              placeholder="Search library..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="bg-surface-container-low border border-outline-variant rounded-xl pl-8 pr-3 py-1 text-ui-label-sm font-ui text-on-surface placeholder:text-outline focus:border-primary focus:outline-none w-44 sm:w-56"
            />
            <span className="material-symbols-outlined text-outline text-[16px] absolute left-2.5 top-1.5 pointer-events-none">
              search
            </span>
          </div>

          {/* Filter Dropdown */}
          <div className="flex items-center gap-1 bg-surface-container-low border border-outline-variant rounded px-2.5 py-1 text-ui-label-sm font-ui text-on-surface-variant">
            <span className="material-symbols-outlined text-[16px] text-outline">filter_list</span>
            <select
              value={filterType}
              onChange={(e) => setFilterType(e.target.value as any)}
              className="bg-transparent text-on-surface text-ui-label-sm font-ui focus:outline-none cursor-pointer"
            >
              <option value="all">All ({papers.length})</option>
              <option value="pdf">PDF Uploads</option>
              <option value="text">Pasted Text</option>
              <option value="completed">Completed</option>
              <option value="processing">Processing</option>
            </select>
          </div>

          {/* Sort Dropdown */}
          <div className="flex items-center gap-1 bg-surface-container-low border border-outline-variant rounded px-2.5 py-1 text-ui-label-sm font-ui text-on-surface-variant">
            <span className="material-symbols-outlined text-[16px] text-outline">sort</span>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as any)}
              className="bg-transparent text-on-surface text-ui-label-sm font-ui focus:outline-none cursor-pointer"
            >
              <option value="date">Date</option>
              <option value="name">Title</option>
              <option value="size">Size</option>
              <option value="pages">Pages</option>
              <option value="status">Status</option>
            </select>
          </div>

          {/* Select All */}
          {filteredPapers.length > 0 && (
            <button
              type="button"
              onClick={toggleSelectAll}
              className="flex items-center gap-1 bg-surface-container-low border border-outline-variant hover:border-outline rounded px-2.5 py-1 text-ui-label-sm font-ui text-on-surface-variant transition-colors cursor-pointer"
              title={isAllSelected ? 'Deselect All' : 'Select All'}
            >
              <span className="material-symbols-outlined text-[16px] text-primary">
                {isAllSelected ? 'check_box' : 'check_box_outline_blank'}
              </span>
              <span>{isAllSelected ? 'Deselect' : 'Select All'}</span>
            </button>
          )}

          {/* Delete All Papers Button */}
          {papers.length > 0 && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => setShowDeleteAllModal(true)}
              leftIcon={<span className="material-symbols-outlined text-[16px] text-error">delete_forever</span>}
              className="border-error/30 text-error hover:bg-error/10 text-ui-label-sm py-1"
            >
              Clear All
            </Button>
          )}
        </div>
      </div>

      {/* Sticky Bulk Actions Toolbar */}
      {selectedIds.length > 0 && (
        <div className="sticky top-16 z-30 bg-surface-container-high border border-primary/40 rounded p-2.5 px-4 flex flex-wrap items-center justify-between gap-3 shadow-lg animate-in slide-in-from-top-2 duration-200">
          <div className="flex items-center space-x-2 text-ui-label-sm font-ui text-on-surface">
            <span className="px-2 py-0.5 rounded bg-primary text-on-primary font-mono font-bold text-[11px]">
              {selectedIds.length}
            </span>
            <span>{selectedIds.length} paper(s) selected</span>
          </div>

          <div className="flex items-center space-x-2">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setSelectedIds([])}
            >
              Clear Selection
            </Button>

            {selectedIds.length === 2 && (
              <Button
                variant="accent"
                size="sm"
                onClick={handleCompareSelected}
                leftIcon={<span className="material-symbols-outlined text-[16px]">compare_arrows</span>}
              >
                Compare Selected (2)
              </Button>
            )}

            <Button
              variant="danger"
              size="sm"
              onClick={() => setShowBulkDeleteModal(true)}
              leftIcon={<span className="material-symbols-outlined text-[16px]">delete</span>}
              disabled={isActionLoading}
            >
              Delete Selected ({selectedIds.length})
            </Button>
          </div>
        </div>
      )}

      {/* Bento Grid for Library */}
      {filteredPapers.length > 0 ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 pb-6">
          {filteredPapers.map((paper) => {
            const isSelected = selectedIds.includes(paper.paper_id);
            const isProcessing = paper.status === 'Processing';
            const isFailed = paper.status === 'Failed';
            const currentStatus =
              isProcessing && activeProcessingStatus?.paper_id === paper.paper_id
                ? activeProcessingStatus
                : null;

            return (
              <div
                key={paper.paper_id}
                className={`bg-surface border rounded p-4 flex flex-col justify-between gap-3 transition-colors group relative ${
                  isFailed
                    ? 'border-error/50 bg-error/5'
                    : isSelected
                    ? 'border-primary bg-surface-container'
                    : 'border-outline-variant hover:border-outline bg-surface'
                }`}
              >
                {/* Processing Overlay if currently processing */}
                {isProcessing && (
                  <div className="absolute inset-0 bg-surface/85 backdrop-blur-[2px] z-10 rounded flex flex-col items-center justify-center gap-2.5 border border-primary p-4">
                    <div className="w-7 h-7 border-2 border-primary/30 border-t-primary rounded-full animate-spin" />
                    <span className="font-ui text-ui-label-md text-primary font-medium animate-pulse">
                      {currentStatus?.current_stage || paper.current_stage || 'Extracting Content'} (
                      {currentStatus?.progress_percentage || paper.progress_percentage || 50}%)
                    </span>
                    <div className="w-48 h-1 bg-surface-variant rounded-full overflow-hidden mt-1">
                      <div
                        className="h-full bg-primary transition-all duration-300"
                        style={{
                          width: `${currentStatus?.progress_percentage || paper.progress_percentage || 50}%`,
                        }}
                      />
                    </div>
                  </div>
                )}

                {/* Card Top: Checkbox, Icon, Title, Delete */}
                <div>
                  <div className="flex justify-between items-start gap-2.5">
                    <div className="flex gap-2.5 items-start">
                      <button
                        type="button"
                        onClick={() => toggleSelect(paper.paper_id)}
                        className="text-on-surface-variant hover:text-primary transition-colors pt-0.5 cursor-pointer"
                        title={isSelected ? 'Deselect' : 'Select'}
                      >
                        <span className="material-symbols-outlined text-[20px] text-primary">
                          {isSelected ? 'check_box' : 'check_box_outline_blank'}
                        </span>
                      </button>

                      <span
                        className="material-symbols-outlined text-primary text-[22px] mt-0.5 shrink-0"
                        style={{ fontVariationSettings: "'FILL' 1" }}
                      >
                        description
                      </span>

                      <div>
                        <h3
                          onClick={() => {
                            setActivePaper(paper.paper_id);
                            onNavigateTab('analytics');
                          }}
                          className="font-ui text-ui-label-lg font-semibold text-on-surface group-hover:text-primary transition-colors cursor-pointer line-clamp-2 leading-snug"
                          title={paper.title}
                        >
                          {paper.title || paper.filename}
                        </h3>
                        <p className="font-mono text-mono-label text-[11px] text-on-surface-variant mt-0.5">
                          {formatDate(paper.upload_time)} • {formatBytes(paper.file_size_bytes)}
                        </p>
                      </div>
                    </div>

                    <button
                      onClick={() => setDeleteTarget(paper)}
                      className="text-on-surface-variant hover:text-error transition-colors p-1 cursor-pointer"
                      title="Delete paper"
                      aria-label="Delete paper"
                    >
                      <span className="material-symbols-outlined text-[18px]">delete</span>
                    </button>
                  </div>

                  {/* Academic Metadata Line */}
                  <div className="flex items-center gap-3 text-on-surface-variant font-mono text-mono-label text-[12px] my-2 ml-8">
                    <span className="flex items-center gap-1">
                      <span className="material-symbols-outlined text-[14px]">auto_stories</span>
                      {paper.page_count} {paper.page_count === 1 ? 'page' : 'pages'}
                    </span>
                    <span className="w-1 h-1 rounded-full bg-outline-variant"></span>
                    <span className="flex items-center gap-1">
                      <span className="material-symbols-outlined text-[14px]">format_size</span>
                      ~{paper.word_count.toLocaleString()} words
                    </span>
                    <span className="w-1 h-1 rounded-full bg-outline-variant"></span>
                    <Badge variant={paper.input_type === 'text' ? 'accent' : 'primary'} size="sm">
                      {paper.input_type === 'text' ? 'Text' : 'PDF'}
                    </Badge>
                  </div>
                </div>

                {/* Card Footer: Action Buttons */}
                <div className="pt-3 flex items-center gap-2 border-t border-outline-variant/50">
                  <button
                    onClick={() => {
                      setActivePaper(paper.paper_id);
                      onNavigateTab('analytics');
                    }}
                    className="flex-1 bg-primary text-on-primary font-ui text-ui-label-sm font-semibold py-1.5 px-3 rounded hover:bg-primary-hover active:bg-primary-active transition-colors flex items-center justify-center gap-1.5 cursor-pointer"
                  >
                    <span className="material-symbols-outlined text-[16px]">analytics</span>
                    Open Analysis
                  </button>

                  <button
                    onClick={() => {
                      setSelectedComparisonPapers([paper.paper_id, null]);
                      onNavigateTab('comparison');
                    }}
                    className="px-2.5 py-1.5 border border-primary/40 text-primary rounded hover:bg-primary/10 transition-colors flex items-center justify-center cursor-pointer"
                    title="Compare paper"
                  >
                    <span className="material-symbols-outlined text-[16px]">compare_arrows</span>
                  </button>

                  <button
                    onClick={() => setRenameTarget({ id: paper.paper_id, title: paper.title })}
                    className="px-2 py-1.5 border border-outline-variant text-on-surface-variant hover:text-on-surface rounded hover:bg-surface-container transition-colors cursor-pointer"
                    title="Rename document"
                  >
                    <span className="material-symbols-outlined text-[16px]">edit</span>
                  </button>

                  <button
                    onClick={() => downloadOriginalPdf(paper.paper_id, paper.filename)}
                    className="px-2 py-1.5 border border-outline-variant text-on-surface-variant hover:text-on-surface rounded hover:bg-surface-container transition-colors cursor-pointer"
                    title="Download file"
                  >
                    <span className="material-symbols-outlined text-[16px]">download</span>
                  </button>

                  <button
                    onClick={() => handleOpenHistory(paper)}
                    className="px-2 py-1.5 border border-outline-variant text-on-surface-variant hover:text-on-surface rounded hover:bg-surface-container transition-colors cursor-pointer"
                    title="Process history"
                  >
                    <span className="material-symbols-outlined text-[16px]">history</span>
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        <div className="bg-surface-container border border-outline-variant rounded p-10 text-center space-y-2">
          <span className="material-symbols-outlined text-outline text-[36px]">folder_off</span>
          <h4 className="font-headline font-semibold text-ui-label-lg text-on-surface">No Papers Found</h4>
          <p className="font-ui text-ui-label-sm text-on-surface-variant max-w-sm mx-auto">
            {searchQuery || filterType !== 'all'
              ? 'No research papers match your current search and filter criteria.'
              : 'Upload a PDF research paper or paste text above to build your paper library.'}
          </p>
        </div>
      )}

      {/* RENAME MODAL */}
      {renameTarget && (
        <div className="fixed inset-0 z-50 bg-background/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-surface-container border border-outline-variant rounded p-6 max-w-md w-full space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-outline-variant pb-3">
              <h3 className="font-headline font-semibold text-ui-label-lg text-on-surface flex items-center gap-2">
                <span className="material-symbols-outlined text-primary text-[20px]">edit</span>
                Rename Document
              </h3>
              <button
                onClick={() => setRenameTarget(null)}
                className="text-on-surface-variant hover:text-on-surface cursor-pointer"
              >
                <span className="material-symbols-outlined text-[18px]">close</span>
              </button>
            </div>

            <div className="space-y-1.5">
              <label htmlFor="rename-input" className="block text-ui-label-sm font-mono text-on-surface-variant uppercase">
                New Document Title
              </label>
              <input
                id="rename-input"
                type="text"
                value={renameTarget.title}
                onChange={(e) => setRenameTarget({ ...renameTarget, title: e.target.value })}
                className="w-full bg-surface-container-low border border-outline-variant rounded px-3 py-2 text-ui-label-md font-ui text-on-surface focus:outline-none focus:border-primary"
                autoFocus
              />
            </div>

            <div className="flex items-center justify-end space-x-2 pt-2">
              <Button variant="ghost" size="sm" onClick={() => setRenameTarget(null)}>
                Cancel
              </Button>
              <Button
                variant="primary"
                size="sm"
                disabled={isActionLoading || !renameTarget.title.trim()}
                onClick={handleConfirmRename}
              >
                Save Changes
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* SINGLE DELETE CONFIRMATION MODAL */}
      {deleteTarget && (
        <div className="fixed inset-0 z-50 bg-background/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-surface-container border border-outline-variant rounded p-6 max-w-md w-full space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-outline-variant pb-3">
              <h3 className="font-headline font-semibold text-ui-label-lg text-error flex items-center gap-2">
                <span className="material-symbols-outlined text-error text-[20px]">warning</span>
                Confirm Deletion
              </h3>
              <button
                onClick={() => setDeleteTarget(null)}
                className="text-on-surface-variant hover:text-on-surface cursor-pointer"
              >
                <span className="material-symbols-outlined text-[18px]">close</span>
              </button>
            </div>

            <div className="space-y-2 text-ui-label-sm font-ui text-on-surface-variant">
              <p>
                Are you sure you want to permanently delete <strong>"{deleteTarget.title}"</strong>?
              </p>
              <div className="p-3 bg-surface-container-high border border-outline-variant rounded text-[11px] space-y-1">
                <p className="font-semibold text-on-surface">This action will remove:</p>
                <ul className="list-disc list-inside space-y-0.5">
                  <li>Original PDF file from disk</li>
                  <li>In-memory NLP analysis cache</li>
                  <li>Exported report files & comparison cache</li>
                </ul>
              </div>
            </div>

            <div className="flex items-center justify-end space-x-2 pt-2">
              <Button variant="ghost" size="sm" onClick={() => setDeleteTarget(null)}>
                Cancel
              </Button>
              <Button
                variant="danger"
                size="sm"
                disabled={isActionLoading}
                onClick={handleConfirmSingleDelete}
              >
                Delete Document
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* BULK DELETE CONFIRMATION MODAL */}
      {showBulkDeleteModal && (
        <div className="fixed inset-0 z-50 bg-background/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-surface-container border border-outline-variant rounded p-6 max-w-md w-full space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-outline-variant pb-3">
              <h3 className="font-headline font-semibold text-ui-label-lg text-error flex items-center gap-2">
                <span className="material-symbols-outlined text-error text-[20px]">warning</span>
                Confirm Bulk Deletion
              </h3>
              <button
                onClick={() => setShowBulkDeleteModal(false)}
                className="text-on-surface-variant hover:text-on-surface cursor-pointer"
              >
                <span className="material-symbols-outlined text-[18px]">close</span>
              </button>
            </div>

            <div className="space-y-2 text-ui-label-sm font-ui text-on-surface-variant">
              <p>
                Are you sure you want to permanently delete <strong>{selectedIds.length} selected document(s)</strong>?
              </p>
            </div>

            <div className="flex items-center justify-end space-x-2 pt-2">
              <Button variant="ghost" size="sm" onClick={() => setShowBulkDeleteModal(false)}>
                Cancel
              </Button>
              <Button
                variant="danger"
                size="sm"
                disabled={isActionLoading}
                onClick={handleConfirmBulkDelete}
              >
                Delete Selected ({selectedIds.length})
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* DELETE ALL CONFIRMATION MODAL */}
      {showDeleteAllModal && (
        <div className="fixed inset-0 z-50 bg-background/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-surface-container border border-error/40 rounded p-6 max-w-md w-full space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-error/20 pb-3">
              <h3 className="font-headline font-semibold text-ui-label-lg text-error flex items-center gap-2">
                <span className="material-symbols-outlined text-error text-[20px]">warning</span>
                Delete All Papers
              </h3>
              <button
                onClick={() => setShowDeleteAllModal(false)}
                className="text-on-surface-variant hover:text-on-surface cursor-pointer"
              >
                <span className="material-symbols-outlined text-[18px]">close</span>
              </button>
            </div>

            <div className="space-y-2 text-ui-label-sm font-ui text-on-surface-variant">
              <p>
                Permanently erase all <strong>{papers.length}</strong> uploaded documents and clear all NLP caches?
              </p>
            </div>

            <div className="flex items-center justify-end space-x-2 pt-2">
              <Button variant="ghost" size="sm" onClick={() => setShowDeleteAllModal(false)}>
                Cancel
              </Button>
              <Button
                variant="danger"
                size="sm"
                disabled={isActionLoading}
                onClick={handleConfirmDeleteAll}
              >
                Delete Everything
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* PROCESS HISTORY DRAWER / MODAL */}
      {historyTarget && (
        <div className="fixed inset-0 z-50 bg-background/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-surface-container border border-outline-variant rounded p-6 max-w-lg w-full space-y-4 shadow-2xl max-h-[80vh] flex flex-col">
            <div className="flex items-center justify-between border-b border-outline-variant pb-3">
              <div>
                <h3 className="font-headline font-semibold text-ui-label-lg text-on-surface flex items-center gap-2">
                  <span className="material-symbols-outlined text-primary text-[20px]">history</span>
                  Process History Log
                </h3>
                <p className="font-mono text-mono-label text-[11px] text-on-surface-variant truncate max-w-xs">{historyTarget.paper.title}</p>
              </div>
              <button
                onClick={() => setHistoryTarget(null)}
                className="text-on-surface-variant hover:text-on-surface cursor-pointer"
              >
                <span className="material-symbols-outlined text-[18px]">close</span>
              </button>
            </div>

            <div className="overflow-y-auto space-y-2.5 pr-1 flex-1">
              {historyTarget.items.length > 0 ? (
                historyTarget.items.map((item, idx) => (
                  <div
                    key={idx}
                    className="p-3 rounded bg-surface-container-high border border-outline-variant flex items-start space-x-2.5 text-xs font-ui"
                  >
                    <div className="w-2 h-2 rounded-full bg-primary mt-1.5 shrink-0" />
                    <div className="space-y-0.5 flex-1">
                      <div className="flex items-center justify-between">
                        <span className="font-semibold text-on-surface">{item.event_type}</span>
                        <span className="text-[10px] text-on-surface-variant font-mono">
                          {formatDate(item.timestamp)}
                        </span>
                      </div>
                      <p className="text-on-surface-variant leading-relaxed">{item.description}</p>
                    </div>
                  </div>
                ))
              ) : (
                <div className="p-6 text-center text-on-surface-variant font-mono text-xs">
                  No process history events recorded.
                </div>
              )}
            </div>

            <div className="flex items-center justify-end pt-2 border-t border-outline-variant">
              <Button variant="primary" size="sm" onClick={() => setHistoryTarget(null)}>
                Close
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default PaperLibrary;
