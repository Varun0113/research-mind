import React from 'react';

interface EmptyChatProps {
  paperTitle: string;
  onSelectSampleQuestion: (question: string) => void;
}

export const EmptyChat: React.FC<EmptyChatProps> = ({
  paperTitle,
  onSelectSampleQuestion,
}) => {
  const sampleQuestions = [
    'Give me a 3-sentence executive summary of this paper.',
    'What are the top extracted TF-IDF keywords?',
    'Which organizations and persons were mentioned in NER?',
    'What are the main topics discovered by LDA?',
    'Show document word count and grammar statistics.',
  ];

  return (
    <div className="flex flex-col items-center justify-center p-8 text-center space-y-4 bg-surface-container-low rounded border border-outline-variant/60 my-auto">
      <div className="w-12 h-12 rounded bg-surface-container-high border border-outline-variant flex items-center justify-center text-primary">
        <span className="material-symbols-outlined text-[24px]">forum</span>
      </div>

      <div className="max-w-md space-y-1">
        <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">
          Chat with &ldquo;{paperTitle}&rdquo;
        </h3>
        <p className="text-ui-label-sm font-ui text-on-surface-variant leading-relaxed">
          Ask questions scoped contextually to this paper. Powered entirely by local NLP algorithms.
        </p>
      </div>

      <div className="w-full max-w-lg space-y-2 pt-2">
        <span className="text-[10px] uppercase font-mono font-semibold tracking-wider text-on-surface-variant">
          Suggested Questions
        </span>
        <div className="flex flex-wrap gap-1.5 justify-center">
          {sampleQuestions.map((q, idx) => (
            <button
              key={idx}
              onClick={() => onSelectSampleQuestion(q)}
              className="text-left text-ui-label-sm bg-surface-container hover:bg-surface-container-high hover:border-primary border border-outline-variant text-on-surface px-3 py-1.5 rounded transition-colors cursor-pointer"
            >
              {q}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

export default EmptyChat;
