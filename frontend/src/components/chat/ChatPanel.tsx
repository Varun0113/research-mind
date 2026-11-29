import React from 'react';
import { usePapers } from '../../store/PapersContext';
import ChatHistory from './ChatHistory';
import ChatInput from './ChatInput';
import EmptyChat from './EmptyChat';
import Button from '../shared/Button';
import Badge from '../shared/Badge';

export const ChatPanel: React.FC = () => {
  const {
    activePaperId,
    papers,
    activeAnalysis,
    chatHistory,
    chatLoading,
    sendChatMessage,
    clearChatHistory,
  } = usePapers();

  const activePaper = papers.find((p) => p.paper_id === activePaperId);
  const messages = activePaperId ? chatHistory[activePaperId] || [] : [];

  const handleSend = (query: string) => {
    if (activePaperId) {
      sendChatMessage(activePaperId, query);
    }
  };

  if (!activePaperId || !activeAnalysis) {
    return (
      <div className="bg-surface-container border border-outline-variant rounded p-10 text-center space-y-3 max-w-lg mx-auto my-8">
        <div className="w-12 h-12 rounded bg-surface-container-high border border-outline-variant text-primary mx-auto flex items-center justify-center">
          <span className="material-symbols-outlined text-[24px]">forum</span>
        </div>
        <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">No Paper Selected for Chat</h3>
        <p className="text-ui-label-sm font-ui text-on-surface-variant max-w-md mx-auto">
          Please select an uploaded paper from your Library to open the contextual NLP research assistant.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-surface-container border border-outline-variant rounded shadow-xl overflow-hidden flex flex-col min-h-[520px]">
      {/* Panel Header */}
      <div className="bg-surface-container-low border-b border-outline-variant p-4 flex items-center justify-between">
        <div className="flex items-center space-x-3 min-w-0">
          <div className="w-9 h-9 rounded bg-primary-container flex items-center justify-center text-on-primary-container shrink-0">
            <span className="material-symbols-outlined text-[20px]">neurology</span>
          </div>
          <div className="min-w-0">
            <div className="flex items-center space-x-2">
              <h3 className="text-ui-label-md font-headline font-semibold text-on-surface">
                Research Assistant
              </h3>
              <Badge variant="success" size="sm" pulse={true}>
                Local NLP Active
              </Badge>
            </div>
            <p className="text-ui-label-sm font-ui text-on-surface-variant truncate max-w-md mt-0.5">
              Context: <span className="text-primary font-medium">{activePaper?.title || activeAnalysis.title}</span>
            </p>
          </div>
        </div>

        {messages.length > 0 && (
          <Button
            variant="ghost"
            size="sm"
            onClick={() => clearChatHistory(activePaperId)}
          >
            Clear History
          </Button>
        )}
      </div>

      {/* Messages / Empty State */}
      <div className="flex-1 overflow-y-auto p-4">
        {messages.length === 0 ? (
          <EmptyChat
            paperTitle={activePaper?.title || activeAnalysis.title}
            onSelectSampleQuestion={handleSend}
          />
        ) : (
          <ChatHistory messages={messages} isLoading={chatLoading} />
        )}
      </div>

      {/* Message Input */}
      <ChatInput onSendMessage={handleSend} isLoading={chatLoading} disabled={chatLoading} />
    </div>
  );
};

export default ChatPanel;
