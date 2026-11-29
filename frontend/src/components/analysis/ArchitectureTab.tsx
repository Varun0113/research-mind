import React, { useState } from 'react';
import { ArchitectureAnalysis, ExtractedDiagram } from '../../types/Analysis';

const SECTION_COLORS: Record<string, string> = {
  'System Architecture': 'bg-primary/10 text-primary border-primary/20',
  Architecture: 'bg-primary/10 text-primary border-primary/20',
  'Proposed System': 'bg-secondary-soft text-primary border-outline',
  Framework: 'bg-secondary/15 text-primary border-secondary/30',
  Methodology: 'bg-secondary-soft text-primary border-outline',
  Pipeline: 'bg-primary/10 text-primary border-primary/20',
  Workflow: 'bg-secondary/15 text-primary border-secondary/30',
  'Model Overview': 'bg-primary/10 text-primary border-primary/20',
};

function getSectionColor(section: string): string {
  return SECTION_COLORS[section] ?? 'bg-surface-variant text-on-surface-variant border-outline-variant';
}

interface ArchitectureTabProps {
  architectureAnalysis?: ArchitectureAnalysis;
  visualDiagrams?: ExtractedDiagram[];
}

export const ArchitectureTab: React.FC<ArchitectureTabProps> = ({
  architectureAnalysis,
  visualDiagrams,
}) => {
  const [modalImage, setModalImage] = useState<ExtractedDiagram | null>(null);

  const sections = architectureAnalysis?.sections ?? [];
  const extractedImages = visualDiagrams ?? [];

  const hasData = sections.length > 0 || extractedImages.length > 0;

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-outline-variant pb-4 gap-3">
        <div className="flex items-center space-x-3">
          <div className="w-9 h-9 rounded bg-primary-container border border-primary/30 flex items-center justify-center text-primary shrink-0">
            <span className="material-symbols-outlined text-[20px]">architecture</span>
          </div>
          <div>
            <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">
              Architecture &amp; Methodology
            </h3>
            <p className="text-ui-label-sm font-ui text-on-surface-variant">
              Extracted visual system diagrams, pipeline schematics, and structural methodology
            </p>
          </div>
        </div>

        {hasData && (
          <div className="flex items-center space-x-2 shrink-0">
            {extractedImages.length > 0 && (
              <span className="px-2.5 py-0.5 text-[11px] font-mono font-semibold bg-primary/10 text-primary border border-primary/20 rounded">
                {extractedImages.length} visual diagram{extractedImages.length !== 1 ? 's' : ''}
              </span>
            )}
            {sections.length > 0 && (
              <span className="px-2.5 py-0.5 text-[11px] font-mono font-semibold bg-secondary/15 text-secondary border border-secondary/25 rounded">
                {sections.length} section{sections.length !== 1 ? 's' : ''}
              </span>
            )}
          </div>
        )}
      </div>

      {/* Content Area */}
      <div className="space-y-6">
        {/* Note when architecture text exists but no visual diagrams */}
        {extractedImages.length === 0 && sections.length > 0 && (
          <div className="p-3 bg-surface-container-low border border-outline-variant/60 rounded text-ui-label-sm text-on-surface-variant flex items-center gap-2">
            <span className="material-symbols-outlined text-outline text-[18px]">info</span>
            <span>Architecture-related text detected, but no visual architecture diagram was found in the document.</span>
          </div>
        )}

        {/* SECTION 1: Actual Visual Diagrams extracted from PDF (Raw image preserved without tinting) */}
        {extractedImages.length > 0 && (
          <div className="space-y-3">
            <h4 className="text-ui-label-sm font-mono uppercase tracking-wider text-on-surface-variant flex items-center gap-2">
              <span className="material-symbols-outlined text-primary text-[18px]">image</span>
              Extracted Source PDF Diagrams
            </h4>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {extractedImages.map((diag) => (
                <div
                  key={diag.diagram_id}
                  className="bg-surface-container-low border border-outline-variant rounded overflow-hidden hover:border-primary/50 transition-colors flex flex-col justify-between"
                >
                  <div className="p-3 border-b border-outline-variant/60 flex items-center justify-between bg-surface-container">
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono font-semibold bg-primary/10 text-primary border border-primary/20">
                      {diag.diagram_type}
                    </span>
                    <span className="text-[10px] font-mono text-on-surface-variant">
                      Page {diag.page_number}
                    </span>
                  </div>

                  {/* Figure Image Canvas — raw source artifact unchanged */}
                  <div className="relative bg-surface p-3 flex items-center justify-center min-h-[180px] max-h-[260px] overflow-hidden group">
                    <img
                      src={diag.image_url}
                      alt={diag.caption}
                      className="max-h-[240px] w-auto object-contain rounded transition-transform duration-200 group-hover:scale-105"
                      onError={(e) => {
                        (e.target as HTMLElement).style.display = 'none';
                      }}
                    />
                    <button
                      onClick={() => setModalImage(diag)}
                      className="absolute inset-0 bg-background/60 opacity-0 group-hover:opacity-100 flex items-center justify-center text-primary text-ui-label-sm font-semibold transition-opacity gap-1.5 cursor-pointer"
                    >
                      <span className="material-symbols-outlined text-[18px]">zoom_in</span>
                      Expand Figure
                    </button>
                  </div>

                  {/* Caption & Metadata */}
                  <div className="p-3 bg-surface-container space-y-1.5 border-t border-outline-variant/60">
                    <p className="text-ui-label-sm font-serif text-on-surface line-clamp-2">
                      {diag.caption}
                    </p>
                    <div className="flex items-center justify-between text-[10px] text-on-surface-variant font-mono">
                      <span>Method: {diag.extraction_method || 'raster_clip'}</span>
                      <a
                        href={diag.image_url}
                        download={`diagram_page_${diag.page_number}.png`}
                        target="_blank"
                        rel="noreferrer"
                        className="text-primary hover:underline font-ui font-medium flex items-center gap-0.5"
                      >
                        <span className="material-symbols-outlined text-[14px]">download</span>
                        Download
                      </a>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* SECTION 2: Architecture Section Excerpts */}
        {sections.length > 0 && (
          <div className="space-y-3">
            <h4 className="text-ui-label-sm font-mono uppercase tracking-wider text-on-surface-variant flex items-center gap-2">
              <span className="material-symbols-outlined text-primary text-[18px]">menu_book</span>
              Methodology &amp; Architecture Text Sections
            </h4>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
              {sections.map((sec, idx) => {
                const colorClass = getSectionColor(sec.section);
                return (
                  <div
                    key={idx}
                    className="bg-surface-container-low border border-outline-variant rounded p-4 space-y-2 hover:border-outline transition-colors"
                  >
                    <div className="flex items-center justify-between">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-semibold uppercase tracking-wider border ${colorClass}`}>
                        {sec.section}
                      </span>
                      <span className="text-[10px] text-on-surface-variant font-mono">Page {sec.page_number}</span>
                    </div>
                    <p className="text-ui-label-md font-headline font-semibold text-on-surface">{sec.title}</p>
                    <p className="text-content-body font-serif text-on-surface-variant text-[14px] leading-relaxed line-clamp-4">
                      {sec.paragraph}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Empty state */}
        {!hasData && (
          <div className="py-12 text-center text-on-surface-variant space-y-1.5">
            <span className="material-symbols-outlined text-outline text-[32px]">schema</span>
            <p className="text-ui-label-md font-semibold text-on-surface">
              No visual architecture diagrams or explicit methodology sections detected.
            </p>
            <p className="text-ui-label-sm font-ui text-on-surface-variant max-w-md mx-auto">
              If this document contains figures, ensure it is a high-resolution vector or raster PDF file.
            </p>
          </div>
        )}
      </div>

      {/* Fullscreen Zoom Modal */}
      {modalImage && (
        <div
          className="fixed inset-0 z-50 bg-background/85 backdrop-blur-md flex items-center justify-center p-4"
          onClick={() => setModalImage(null)}
        >
          <div
            className="bg-surface-container border border-outline-variant rounded max-w-4xl w-full p-5 space-y-3 shadow-2xl relative overflow-hidden"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between border-b border-outline-variant pb-3">
              <div>
                <span className="text-[10px] font-mono font-semibold uppercase tracking-wider bg-primary/10 text-primary px-2 py-0.5 rounded border border-primary/20">
                  {modalImage.diagram_type}
                </span>
                <h3 className="text-ui-label-md font-headline font-semibold text-on-surface mt-1">
                  {modalImage.caption} (Page {modalImage.page_number})
                </h3>
              </div>
              <button
                onClick={() => setModalImage(null)}
                className="w-7 h-7 rounded hover:bg-surface-container-high text-on-surface-variant hover:text-on-surface flex items-center justify-center cursor-pointer"
              >
                <span className="material-symbols-outlined text-[18px]">close</span>
              </button>
            </div>

            <div className="flex items-center justify-center bg-surface p-4 rounded max-h-[70vh] overflow-auto">
              <img
                src={modalImage.image_url}
                alt={modalImage.caption}
                className="max-h-[65vh] w-auto object-contain rounded"
              />
            </div>

            <div className="flex items-center justify-between text-ui-label-sm font-ui text-on-surface-variant pt-2 border-t border-outline-variant">
              <span className="font-mono text-[11px]">Confidence: {Math.round(modalImage.confidence * 100)}%</span>
              <a
                href={modalImage.image_url}
                download={`diagram_page_${modalImage.page_number}.png`}
                className="px-3 py-1.5 bg-primary text-on-primary font-semibold text-ui-label-sm rounded hover:bg-primary-hover active:bg-primary-active transition-colors"
              >
                Download Figure Image
              </a>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ArchitectureTab;
