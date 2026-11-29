import React from 'react';

export interface SearchBoxProps {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  className?: string;
}

export const SearchBox: React.FC<SearchBoxProps> = ({
  value,
  onChange,
  placeholder = 'Search...',
  className = '',
}) => {
  return (
    <div className={`relative flex items-center ${className}`}>
      <span className="material-symbols-outlined text-outline text-[18px] absolute left-3 pointer-events-none">
        search
      </span>
      <input
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="w-full bg-surface-container-low border border-outline-variant focus:border-primary focus:ring-1 focus:ring-primary text-on-surface placeholder:text-outline text-ui-label-sm font-ui rounded-xl pl-9 pr-8 py-1.5 transition-colors outline-none"
      />
      {value && (
        <button
          onClick={() => onChange('')}
          className="absolute right-2.5 text-outline hover:text-on-surface text-xs p-1 cursor-pointer"
          title="Clear search"
        >
          <span className="material-symbols-outlined text-[16px]">close</span>
        </button>
      )}
    </div>
  );
};

export default SearchBox;
