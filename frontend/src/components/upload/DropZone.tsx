import React, { useCallback, useRef, useState } from 'react';
import Button from '../shared/Button';
import { usePapers } from '../../store/PapersContext';

interface DropZoneProps {
  /** Called with the list of File objects when the user selects/drops files. */
  onFilesSelected: (files: File[]) => void;
  /** Whether any upload is currently in progress (disables interaction). */
  disabled?: boolean;
}

const DropZone: React.FC<DropZoneProps> = ({ onFilesSelected, disabled = false }) => {
  const [activeTab, setActiveTab] = useState<'pdf' | 'text'>('pdf');
  const [isDraggingOver, setIsDraggingOver] = useState(false);
  const [textTitle, setTextTitle] = useState('');
  const [textInput, setTextInput] = useState('');
  const [isSubmittingText, setIsSubmittingText] = useState(false);

  const { submitText, setActivePaper } = usePapers();
  const inputRef = useRef<HTMLInputElement>(null);

  const wordCount = textInput.trim() ? textInput.trim().split(/\s+/).length : 0;
  const charCount = textInput.length;

  const handleFiles = useCallback(
    (files: FileList | null) => {
      if (!files || disabled) return;
      const pdfFiles = Array.from(files).filter((f) =>
        f.name.toLowerCase().endsWith('.pdf'),
      );
      if (pdfFiles.length > 0) {
        onFilesSelected(pdfFiles);
      }
    },
    [onFilesSelected, disabled],
  );

  const onDragOver = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    if (!disabled && activeTab === 'pdf') setIsDraggingOver(true);
  };

  const onDragLeave = () => setIsDraggingOver(false);

  const onDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDraggingOver(false);
    if (activeTab === 'pdf') {
      handleFiles(e.dataTransfer.files);
    }
  };

  const onClick = () => {
    if (!disabled && activeTab === 'pdf') inputRef.current?.click();
  };

  const onInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    handleFiles(e.target.files);
    e.target.value = '';
  };

  const handleTextSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!textInput.trim() || isSubmittingText) return;

    setIsSubmittingText(true);
    const result = await submitText(textTitle.trim() || null, textInput.trim());
    setIsSubmittingText(false);

    if (result) {
      setTextTitle('');
      setTextInput('');
      setActivePaper(result.paper_id);
    }
  };

  return (
    <div className="w-full space-y-4">
      {/* Navigation Switcher */}
      <div className="flex items-center space-x-1 bg-surface-container-low p-1 rounded border border-outline-variant w-fit">
        <button
          type="button"
          onClick={() => setActiveTab('pdf')}
          className={`flex items-center space-x-2 px-3.5 py-1.5 rounded text-ui-label-sm font-ui transition-colors duration-150 cursor-pointer ${
            activeTab === 'pdf'
              ? 'bg-surface-container-high text-primary font-semibold border border-outline-variant'
              : 'text-on-surface-variant hover:text-on-surface hover:bg-surface-container'
          }`}
        >
          <span className="material-symbols-outlined text-[18px]">upload_file</span>
          <span>Upload PDF Document</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTab('text')}
          className={`flex items-center space-x-2 px-3.5 py-1.5 rounded text-ui-label-sm font-ui transition-colors duration-150 cursor-pointer ${
            activeTab === 'text'
              ? 'bg-surface-container-high text-primary font-semibold border border-outline-variant'
              : 'text-on-surface-variant hover:text-on-surface hover:bg-surface-container'
          }`}
        >
          <span className="material-symbols-outlined text-[18px]">edit_note</span>
          <span>Paste Research Text</span>
        </button>
      </div>

      {/* Tab 1: Upload PDF */}
      {activeTab === 'pdf' ? (
        <div
          id="drop-zone"
          role="button"
          tabIndex={disabled ? -1 : 0}
          aria-label="Drop PDF files here or click to browse"
          aria-disabled={disabled}
          onClick={onClick}
          onKeyDown={(e) => e.key === 'Enter' && onClick()}
          onDragOver={onDragOver}
          onDragLeave={onDragLeave}
          onDrop={onDrop}
          className={`upload-area-pattern border border-dashed rounded-xl p-8 md:p-10 text-center cursor-pointer transition-colors duration-200 outline-none flex flex-col items-center justify-center space-y-4 ${
            disabled ? 'opacity-50 cursor-not-allowed border-outline-variant bg-surface' : ''
          } ${
            isDraggingOver
              ? 'border-primary bg-surface-container'
              : 'border-primary/40 bg-surface-container-low/50 hover:bg-surface-container-low'
          }`}
        >
          <div
            className={`w-14 h-14 rounded-full flex items-center justify-center transition-transform duration-200 border border-outline-variant ${
              isDraggingOver ? 'bg-surface-container scale-105' : 'bg-surface'
            }`}
          >
            <span
              className="material-symbols-outlined text-primary text-[32px]"
              style={{ fontVariationSettings: "'FILL' 1" }}
            >
              cloud_upload
            </span>
          </div>

          <div className="space-y-1">
            <h3 className="font-headline font-semibold text-headline-sm text-on-surface">
              {isDraggingOver ? 'Release to upload PDF papers' : 'Drop PDF Here'}
            </h3>
            <p className="font-serif text-content-body text-on-surface-variant text-[15px]">
              or click to browse your files
            </p>
          </div>

          <Button
            type="button"
            id="browse-button"
            disabled={disabled}
            variant="primary"
            size="md"
            onClick={(e) => {
              e.stopPropagation();
              onClick();
            }}
            leftIcon={<span className="material-symbols-outlined text-[18px]">folder_open</span>}
          >
            Browse Files
          </Button>

          <div className="flex flex-wrap items-center justify-center gap-2 pt-2">
            <span className="px-3 py-1 rounded bg-surface-variant text-on-surface-variant font-mono text-[11px] border border-outline-variant">
              PDF up to 50MB
            </span>
            <span className="px-3 py-1 rounded bg-surface-variant text-on-surface-variant font-mono text-[11px] border border-outline-variant">
              OCR Supported
            </span>
            <span className="px-3 py-1 rounded bg-surface-variant text-on-surface-variant font-mono text-[11px] border border-outline-variant">
              Multi-Column Aware
            </span>
            <span className="px-3 py-1 rounded bg-surface-variant text-on-surface-variant font-mono text-[11px] border border-outline-variant">
              spaCy v3.7 NLP
            </span>
          </div>

          <input
            ref={inputRef}
            type="file"
            accept=".pdf,application/pdf"
            multiple
            onChange={onInputChange}
            className="hidden"
            aria-hidden="true"
          />
        </div>
      ) : (
        /* Tab 2: Paste Text */
        <form onSubmit={handleTextSubmit} className="bg-surface-container border border-outline-variant rounded p-6 space-y-4">
          <div>
            <label htmlFor="text-title" className="block text-ui-label-sm font-mono text-on-surface-variant uppercase tracking-wider mb-2">
              Document Title (Optional)
            </label>
            <input
              id="text-title"
              type="text"
              placeholder="e.g. Attention Is All You Need Abstract & Introduction"
              value={textTitle}
              onChange={(e) => setTextTitle(e.target.value)}
              className="w-full bg-surface-container-low border border-outline-variant rounded px-3.5 py-2 text-ui-label-md font-ui text-on-surface placeholder:text-outline focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition-colors"
            />
          </div>

          <div>
            <div className="flex items-center justify-between mb-2">
              <label htmlFor="text-editor" className="block text-ui-label-sm font-mono text-on-surface-variant uppercase tracking-wider">
                Research Content Editor
              </label>
              <div className="flex items-center space-x-3 text-xs font-mono text-on-surface-variant">
                <span>{wordCount.toLocaleString()} words</span>
                <span>•</span>
                <span>{charCount.toLocaleString()} chars</span>
              </div>
            </div>
            <textarea
              id="text-editor"
              rows={8}
              placeholder="Paste research paper content, abstracts, articles, or notes here for full NLP analysis..."
              value={textInput}
              onChange={(e) => setTextInput(e.target.value)}
              className="w-full bg-surface-container-low border border-outline-variant rounded p-3.5 text-content-body font-serif text-on-surface placeholder:text-outline focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition-colors resize-y leading-relaxed"
              required
            />
          </div>

          <div className="flex items-center justify-end space-x-3 pt-2">
            <Button
              type="submit"
              disabled={!textInput.trim() || isSubmittingText}
              variant="primary"
              size="md"
              leftIcon={<span className="material-symbols-outlined text-[18px]">send</span>}
            >
              {isSubmittingText ? 'Analyzing Text...' : 'Analyze Research Text'}
            </Button>
          </div>
        </form>
      )}
    </div>
  );
};

export default DropZone;
