import React, { useState, KeyboardEvent } from 'react';

interface ChatInputProps {
  onSendMessage: (message: string) => void;
  isLoading: boolean;
  disabled?: boolean;
}

export const ChatInput: React.FC<ChatInputProps> = ({
  onSendMessage,
  isLoading,
  disabled = false,
}) => {
  const [input, setInput] = useState('');

  const handleSend = () => {
    if (input.trim() && !isLoading && !disabled) {
      onSendMessage(input.trim());
      setInput('');
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="relative flex items-end gap-2 bg-surface-container-low border border-outline-variant rounded p-2 focus-within:border-primary focus-within:ring-1 focus-within:ring-primary transition-all">
      <textarea
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder={
          disabled
            ? 'Select a research paper above to start chatting...'
            : 'Ask questions about methodology, findings, dataset, architecture (Shift+Enter for newline)...'
        }
        disabled={disabled || isLoading}
        rows={2}
        className="w-full bg-transparent text-on-surface placeholder:text-outline text-ui-label-sm font-ui resize-none outline-none max-h-32 disabled:opacity-50 disabled:cursor-not-allowed"
      />

      <button
        onClick={handleSend}
        disabled={!input.trim() || isLoading || disabled}
        className="bg-primary text-on-primary p-2 rounded hover:bg-primary-hover active:bg-primary-active disabled:opacity-40 disabled:cursor-not-allowed transition-colors shrink-0 cursor-pointer font-semibold"
        title="Send Question"
      >
        <span className="material-symbols-outlined text-[18px]">
          {isLoading ? 'hourglass_empty' : 'send'}
        </span>
      </button>
    </div>
  );
};

export default ChatInput;
