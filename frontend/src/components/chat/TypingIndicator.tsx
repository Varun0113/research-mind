import React from 'react';

export const TypingIndicator: React.FC = () => {
  return (
    <div className="flex items-center space-x-2 bg-surface-container-low border border-outline-variant rounded px-4 py-2.5 max-w-xs text-on-surface-variant">
      <div className="w-6 h-6 rounded bg-primary-container border border-primary/30 text-primary flex items-center justify-center text-xs font-bold">
        <span className="material-symbols-outlined text-[14px]">smart_toy</span>
      </div>
      <span className="text-xs font-mono">Analyzing context</span>
      <div className="flex space-x-1 items-center">
        <span className="w-1.5 h-1.5 bg-primary rounded-full animate-bounce [animation-delay:-0.3s]"></span>
        <span className="w-1.5 h-1.5 bg-primary rounded-full animate-bounce [animation-delay:-0.15s]"></span>
        <span className="w-1.5 h-1.5 bg-primary rounded-full animate-bounce"></span>
      </div>
    </div>
  );
};

export default TypingIndicator;
