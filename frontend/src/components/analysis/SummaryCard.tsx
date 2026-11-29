import React, { useState } from 'react';
import { ExtractedSummary } from '../../types/Analysis';
import Button from '../shared/Button';

interface SummaryCardProps {
  summary: string;
  paperTitle?: string;
  /** Optional rich extractive summary with sentence ranking metadata. */
  extractedSummary?: ExtractedSummary;
}

export const SummaryCard: React.FC<SummaryCardProps> = ({
  summary,
  paperTitle,
  extractedSummary,
}) => {
  const [copied, setCopied] = useState<boolean>(false);

  const displayText = extractedSummary?.summary_text || summary;

  const handleCopy = () => {
    if (!displayText) return;
    navigator.clipboard.writeText(displayText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Use rich sentence list if available, otherwise split plain text
  const hasMeta =
    extractedSummary?.selected_sentences &&
    extractedSummary.selected_sentences.length > 0;

  const plainSentences = !hasMeta
    ? (displayText
        ? displayText.split(/(?<=[.!?])\s+/).filter((s) => s.trim().length > 0)
        : [])
    : [];

  const sentenceCount = hasMeta
    ? extractedSummary!.selected_sentences.length
    : plainSentences.length;

  const algorithm = extractedSummary?.algorithm ?? 'tfidf';
  const processingMs = extractedSummary?.processing_time_ms;

  const sectionsCount = extractedSummary?.sections_covered?.length || 0;
  const pagesCount = extractedSummary?.page_ranges_covered?.length || 0;

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-outline-variant pb-3 gap-3">
        <div className="flex items-center space-x-3 min-w-0">
          <div className="w-9 h-9 rounded bg-primary-container border border-primary/30 flex items-center justify-center text-primary shrink-0">
            <span className="material-symbols-outlined text-[20px]">summarize</span>
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">Extractive Summary</h3>
              {/* Algorithm badge */}
              <span className="inline-flex items-center px-2 py-0.5 rounded text-[10px] font-mono font-medium uppercase tracking-wider bg-primary/10 text-primary border border-primary/20">
                TF-IDF {algorithm === 'tfidf' ? 'Extractive' : algorithm}
              </span>
            </div>
            {paperTitle && (
              <p className="text-ui-label-sm font-ui text-on-surface-variant truncate max-w-md">{paperTitle}</p>
            )}
          </div>
        </div>

        <div className="flex items-center space-x-3 shrink-0">
          {/* Stats */}
          <div className="hidden sm:flex items-center gap-2 text-mono-label font-mono text-[11px] text-on-surface-variant">
            <span className="font-semibold text-primary">{sentenceCount} sentence{sentenceCount !== 1 ? 's' : ''}</span>
            {sectionsCount > 0 && (
              <>
                <span>•</span>
                <span>{sectionsCount} section{sectionsCount !== 1 ? 's' : ''}</span>
              </>
            )}
            {pagesCount > 0 && (
              <>
                <span>•</span>
                <span>{pagesCount} page area{pagesCount !== 1 ? 's' : ''}</span>
              </>
            )}
            {processingMs !== undefined && (
              <>
                <span>•</span>
                <span>{processingMs} ms</span>
              </>
            )}
          </div>

          {/* Copy button */}
          <Button
            variant="outline"
            size="sm"
            onClick={handleCopy}
            leftIcon={
              <span className="material-symbols-outlined text-[16px]">
                {copied ? 'check' : 'content_copy'}
              </span>
            }
          >
            {copied ? 'Copied' : 'Copy'}
          </Button>
        </div>
      </div>

      {/* Coverage & Diversity Metadata Banner */}
      {extractedSummary?.sections_covered && extractedSummary.sections_covered.length > 0 && (
        <div className="flex items-center flex-wrap gap-2 text-[11px] font-mono bg-surface-container-low border border-outline-variant/60 p-2.5 rounded">
          <span className="text-on-surface-variant font-semibold">Document Coverage:</span>
          {extractedSummary.sections_covered.map((sec, i) => (
            <span key={i} className="px-1.5 py-0.5 rounded bg-primary/10 text-primary border border-primary/20 text-[10px]">
              {sec}
            </span>
          ))}
          {extractedSummary.page_ranges_covered && extractedSummary.page_ranges_covered.map((pr, i) => (
            <span key={`pr-${i}`} className="px-1.5 py-0.5 rounded bg-surface-variant text-on-surface-variant border border-outline-variant text-[10px]">
              {pr}
            </span>
          ))}
        </div>
      )}

      {/* Sentence List */}
      {hasMeta ? (
        /* Rich mode: show rank + score metadata */
        <div className="space-y-3">
          {extractedSummary!.selected_sentences.map((sent, idx) => (
            <div
              key={idx}
              className="flex items-start space-x-3 p-3.5 rounded bg-surface-container-low border border-outline-variant/60 hover:border-primary/50 transition-colors group"
            >
              {/* Rank badge */}
              <span className="shrink-0 w-6 h-6 rounded bg-primary/10 text-primary border border-primary/20 text-mono-label font-mono font-bold flex items-center justify-center mt-0.5 text-xs">
                #{sent.sentence_rank || idx + 1}
              </span>

              <div className="flex-1 space-y-2">
                <p className="font-serif text-content-body text-on-surface text-[15px] leading-relaxed">
                  "{sent.text}"
                </p>

                {/* Source Traceability Badges */}
                <div className="flex items-center flex-wrap gap-1.5 text-[10px] font-mono">
                  {sent.category && (
                    <span className="inline-flex items-center px-2 py-0.5 rounded bg-warning/15 text-warning border border-warning/30 font-semibold uppercase tracking-wider">
                      {sent.category}
                    </span>
                  )}
                  {sent.source_section && (
                    <span className="inline-flex items-center px-2 py-0.5 rounded bg-secondary-soft text-primary border border-outline font-semibold">
                      {sent.source_section}
                    </span>
                  )}
                  {sent.source_page && (
                    <span className="inline-flex items-center px-2 py-0.5 rounded bg-surface-variant text-on-surface-variant border border-outline-variant">
                      Page {sent.source_page}
                    </span>
                  )}
                  <span className="inline-flex items-center px-2 py-0.5 rounded bg-secondary/15 text-secondary border border-secondary/25">
                    Score {sent.summary_score.toFixed(2)}
                  </span>
                  {sent.sentence_integrity_score !== undefined && (
                    <span className="inline-flex items-center px-1.5 py-0.5 rounded bg-success/15 text-success border border-success/30">
                      ✓ Integrity {Math.round(sent.sentence_integrity_score * 100)}%
                    </span>
                  )}
                  {sent.extraction_reason && (
                    <span className="inline-flex items-center px-1.5 py-0.5 text-on-surface-variant italic font-ui">
                      ({sent.extraction_reason})
                    </span>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : plainSentences.length > 0 ? (
        /* Fallback mode: plain sentence split */
        <div className="space-y-2.5">
          {plainSentences.map((sentence, idx) => (
            <div
              key={idx}
              className="flex items-start space-x-3 p-3 rounded bg-surface-container-low border border-outline-variant/60"
            >
              <span className="shrink-0 w-5 h-5 rounded bg-primary/10 text-primary font-mono text-xs font-bold flex items-center justify-center mt-0.5">
                {idx + 1}
              </span>
              <p className="font-serif text-content-body text-on-surface text-[15px] leading-relaxed">
                "{sentence}"
              </p>
            </div>
          ))}
        </div>
      ) : (
        <p className="text-ui-label-sm font-ui text-on-surface-variant italic">
          No extractive summary available for this paper.
        </p>
      )}

      {/* Footer note */}
      <p className="text-[11px] font-mono text-on-surface-variant opacity-70 italic pt-1">
        All sentences are extracted directly from the original document using TF-IDF ranking with MMR diversity. No generative AI or paraphrasing.
      </p>
    </div>
  );
};

export default SummaryCard;
