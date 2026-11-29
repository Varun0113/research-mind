import React from 'react';

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode;
  variant?: 'glass' | 'surface' | 'gradient' | 'outline';
  hoverable?: boolean;
  className?: string;
}

export const Card: React.FC<CardProps> = ({
  children,
  variant = 'surface',
  hoverable = false,
  className = '',
  ...props
}) => {
  const getVariantStyles = () => {
    switch (variant) {
      case 'surface':
        return 'bg-surface-container border border-outline-variant';
      case 'gradient':
        return 'bg-surface-container border border-outline-variant relative overflow-hidden';
      case 'outline':
        return 'bg-surface border border-outline-variant hover:border-outline';
      case 'glass':
      default:
        return 'bg-surface-container border border-outline-variant';
    }
  };

  return (
    <div
      className={`p-5 rounded-md transition-colors duration-150 ${getVariantStyles()} ${
        hoverable ? 'hover:border-primary/50' : ''
      } ${className}`}
      {...props}
    >
      {children}
    </div>
  );
};

export const CardHeader: React.FC<{ children: React.ReactNode; className?: string }> = ({
  children,
  className = '',
}) => (
  <div className={`flex items-center justify-between pb-3 border-b border-outline-variant mb-4 ${className}`}>
    {children}
  </div>
);

export const CardTitle: React.FC<{ children: React.ReactNode; className?: string }> = ({
  children,
  className = '',
}) => (
  <h3 className={`text-ui-label-lg font-headline font-semibold text-on-surface flex items-center gap-2 ${className}`}>
    {children}
  </h3>
);

export const CardDescription: React.FC<{ children: React.ReactNode; className?: string }> = ({
  children,
  className = '',
}) => <p className={`text-ui-label-sm text-on-surface-variant font-ui mt-0.5 ${className}`}>{children}</p>;

export default Card;
