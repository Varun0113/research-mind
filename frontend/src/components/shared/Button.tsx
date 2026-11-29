import React from 'react';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'accent' | 'outline' | 'ghost' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  isLoading?: boolean;
  leftIcon?: React.ReactNode;
  rightIcon?: React.ReactNode;
}

export const Button: React.FC<ButtonProps> = ({
  children,
  variant = 'primary',
  size = 'md',
  isLoading = false,
  leftIcon,
  rightIcon,
  className = '',
  disabled,
  ...props
}) => {
  const sizeStyles = {
    sm: 'px-2.5 py-1 text-ui-label-sm font-ui rounded gap-1.5',
    md: 'px-3.5 py-1.5 text-ui-label-md font-ui rounded gap-2 font-medium',
    lg: 'px-5 py-2.5 text-ui-label-lg font-ui rounded-md gap-2.5 font-semibold',
  };

  const variantStyles = {
    primary:
      'bg-primary hover:bg-primary-hover active:bg-primary-active text-on-primary font-semibold transition-colors duration-150 active:scale-[0.99] border border-transparent shadow-none',
    secondary:
      'bg-surface hover:bg-surface-container text-on-surface border border-primary/35 hover:border-primary transition-colors duration-150 active:scale-[0.99]',
    accent:
      'bg-secondary-soft hover:bg-secondary-container text-primary border border-primary/30 transition-colors duration-150 active:scale-[0.99]',
    outline:
      'border border-primary/40 hover:border-primary text-primary hover:bg-primary/10 bg-transparent transition-colors duration-150 active:scale-[0.99]',
    ghost:
      'text-on-surface-variant hover:text-on-surface hover:bg-surface-container bg-transparent transition-colors duration-150 active:scale-[0.99]',
    danger:
      'bg-error/15 hover:bg-error/25 text-error border border-error/30 transition-colors duration-150 active:scale-[0.99]',
  };

  return (
    <button
      disabled={disabled || isLoading}
      className={`inline-flex items-center justify-center transition-all duration-150 cursor-pointer focus:outline-none focus:ring-1 focus:ring-primary disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none ${sizeStyles[size]} ${variantStyles[variant]} ${className}`}
      {...props}
    >
      {isLoading ? (
        <svg
          className="animate-spin h-4 w-4 text-current"
          xmlns="http://www.w3.org/2000/svg"
          fill="none"
          viewBox="0 0 24 24"
        >
          <circle
            className="opacity-25"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            strokeWidth="4"
          ></circle>
          <path
            className="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
          ></path>
        </svg>
      ) : (
        <>
          {leftIcon && <span className="inline-flex shrink-0">{leftIcon}</span>}
          <span>{children}</span>
          {rightIcon && <span className="inline-flex shrink-0">{rightIcon}</span>}
        </>
      )}
    </button>
  );
};

export default Button;
