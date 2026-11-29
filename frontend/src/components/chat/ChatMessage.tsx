import React, { useState } from 'react';
import { ChatMessage as ChatMessageType } from '../../types/Chat';

interface ChatMessageProps {
  message: ChatMessageType;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({ message }) => {
  const [showEvidence, setShowEvidence] = useState<boolean>(false);
  const isUser = message.role === 'user';

  const hasCitations = (message.source_pages && message.source_pages.length > 0) ||
    (message.source_sections && message.source_sections.length > 0);
  const hasEvidence = message.evidence_snippets && message.evidence_snippets.length > 0;

  return (
    <div
      className={`flex ${
        isUser ? 'justify-end' : 'justify-start'
      } my-2.5 w-full space-x-2`}
    >
      {!isUser && (
        <div className="w-7 h-7 rounded bg-primary-container border border-primary/30 text-primary shrink-0 flex items-center justify-center font-bold text-xs">
          <span className="material-symbols-outlined text-[16px]">smart_toy</span>
        </div>
      )}

      <div
        className={`max-w-[88%] rounded px-4 py-3 text-ui-label-sm font-ui leading-relaxed space-y-2.5 ${
          isUser
            ? 'bg-primary-soft border border-primary/40 text-on-surface font-medium'
            : 'bg-surface-container-low border border-outline-variant text-on-surface'
        }`}
      >
        {/* Intent & Grounding Badges */}
        {!isUser && (
          <div className="flex items-center flex-wrap gap-1.5 mb-1">
            {message.intent && (
              <span className="px-2 py-0.5 rounded bg-primary/10 text-primary font-mono text-[10px] border border-primary/20">
                {message.intent === 'rag_answer' ? 'Paper-Grounded RAG' : message.intent}
              </span>
            )}
            {message.is_grounded !== undefined && (
              <span
                className={`px-1.5 py-0.5 rounded font-mono text-[10px] border ${
                  message.is_grounded
                    ? 'bg-secondary/15 text-primary border-outline'
                    : 'bg-error/10 text-error border-error/20'
                }`}
              >
                {message.is_grounded ? 'Grounded in Paper' : 'Out of Document Scope'}
              </span>
            )}
          </div>
        )}

        {/* Message Body */}
        <div className="whitespace-pre-wrap font-serif text-content-body text-[14px] leading-relaxed">
          {message.content}
        </div>

        {/* Source Citations Badges */}
        {!isUser && hasCitations && (
          <div className="pt-2 border-t border-outline-variant/60 flex items-center flex-wrap gap-1.5 text-[10px] font-mono">
            <span className="text-on-surface-variant font-semibold">Citations:</span>
            {message.source_pages?.map((p) => (
              <span
                key={p}
                className="px-1.5 py-0.5 rounded bg-surface-variant text-on-surface-variant border border-outline-variant"
              >
                Page {p}
              </span>
            ))}
            {message.source_sections?.map((s, idx) => (
              <span
                key={idx}
                className="px-1.5 py-0.5 rounded bg-primary/10 text-primary border border-primary/20"
              >
                {s}
              </span>
            ))}
          </div>
        )}

        {/* Verbatim Evidence Snippets Accordion */}
        {!isUser && hasEvidence && (
          <div className="pt-1">
            <button
              onClick={() => setShowEvidence(!showEvidence)}
              className="text-[11px] font-mono text-primary hover:underline flex items-center gap-1 cursor-pointer"
            >
              <span className="material-symbols-outlined text-[14px]">
                {showEvidence ? 'expand_less' : 'expand_more'}
              </span>
              {showEvidence ? 'Hide Source Evidence' : `View ${message.evidence_snippets!.length} Source Quotes`}
            </button>

            {showEvidence && (
              <div className="mt-2 space-y-1.5 pl-2 border-l-2 border-primary/40 bg-secondary-soft/50 p-2.5 rounded border border-outline-variant/50">
                {message.evidence_snippets!.map((quote, idx) => (
                  <p
                    key={idx}
                    className="text-[11px] font-serif text-on-surface-variant italic leading-normal"
                  >
                    "{quote}"
                  </p>
                ))}
              </div>
            )}
          </div>
        )}

        {message.timestamp && (
          <div
            className={`text-[9px] font-mono text-right mt-1 ${
              isUser ? 'text-on-surface-variant' : 'text-on-surface-variant'
            }`}
          >
            {message.timestamp}
          </div>
        )}
      </div>

      {isUser && (
        <div className="w-7 h-7 rounded bg-primary-soft border border-primary/40 shrink-0 flex items-center justify-center text-primary text-xs font-bold">
          <span className="material-symbols-outlined text-[16px]">person</span>
        </div>
      )}
    </div>
  );
};

export default ChatMessage;
