import React from 'react';

export interface ToastMessage {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  title: string;
  description?: string;
}

export interface ToastProps {
  toast: ToastMessage;
  onDismiss: (id: string) => void;
}

export const Toast: React.FC<ToastProps> = ({ toast, onDismiss }) => {
  const typeStyles = {
    success: 'bg-surface-container-high border-tertiary/40 text-tertiary',
    error: 'bg-surface-container-high border-error/40 text-error',
    warning: 'bg-surface-container-high border-secondary/40 text-secondary',
    info: 'bg-surface-container-high border-primary/40 text-primary',
  };

  const icons = {
    success: 'check_circle',
    error: 'error',
    warning: 'warning',
    info: 'info',
  };

  return (
    <div
      className={`p-3.5 rounded border shadow-xl flex items-start gap-3 min-w-[280px] max-w-sm transition-all duration-200 animate-in slide-in-from-top-2 ${typeStyles[toast.type]}`}
    >
      <span className="material-symbols-outlined text-[18px] shrink-0 mt-0.5">{icons[toast.type]}</span>
      <div className="flex-1 font-ui">
        <h4 className="text-ui-label-sm font-semibold text-on-surface">{toast.title}</h4>
        {toast.description && <p className="text-[11px] text-on-surface-variant mt-0.5">{toast.description}</p>}
      </div>
      <button
        onClick={() => onDismiss(toast.id)}
        className="text-on-surface-variant hover:text-on-surface p-0.5 cursor-pointer"
        aria-label="Dismiss toast"
      >
        <span className="material-symbols-outlined text-[16px]">close</span>
      </button>
    </div>
  );
};

export default Toast;
