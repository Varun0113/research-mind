/**
 * ChatHistory component — Phase 5: Chat Workspace.
 * Scrollable list of chat messages with auto-scroll to bottom.
 */

import React, { useEffect, useRef } from 'react';
import { ChatMessage as ChatMessageType } from '../../types/Chat';
import ChatMessage from './ChatMessage';
import TypingIndicator from './TypingIndicator';

interface ChatHistoryProps {
  messages: ChatMessageType[];
  isLoading: boolean;
}

export const ChatHistory: React.FC<ChatHistoryProps> = ({
  messages,
  isLoading,
}) => {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  return (
    <div className="flex-1 overflow-y-auto p-4 space-y-3 min-h-[350px] max-h-[500px]">
      {messages.map((msg, index) => (
        <ChatMessage key={index} message={msg} />
      ))}

      {isLoading && (
        <div className="flex justify-start my-2">
          <TypingIndicator />
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  );
};

export default ChatHistory;
