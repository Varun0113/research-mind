import React from 'react';
import PageWrapper from '../components/layout/PageWrapper';
import ChatPanel from '../components/chat/ChatPanel';

export const ChatPage: React.FC = () => {
  return (
    <PageWrapper>
      <div className="space-y-6">
        {/* Header Title */}
        <div className="space-y-1 border-b border-outline-variant pb-3">
          <h2 className="text-headline-md font-headline font-semibold text-on-surface flex items-center gap-2.5">
            <span className="material-symbols-outlined text-primary text-[24px]">forum</span>
            NLP Research Assistant Chat
          </h2>
          <p className="text-ui-label-sm font-ui text-on-surface-variant">
            Interactive AI assistant for querying paper methodology, spaCy entity extractions, and key findings.
          </p>
        </div>

        {/* Chat Panel Workspace */}
        <ChatPanel />
      </div>
    </PageWrapper>
  );
};

export default ChatPage;
