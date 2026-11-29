/** @type {import('tailwindcss').Config} */

function withOpacity(variableName) {
  return ({ opacityValue }) => {
    if (opacityValue !== undefined) {
      return `rgb(var(${variableName}-rgb) / ${opacityValue})`;
    }
    return `var(${variableName})`;
  };
}

export default {
  darkMode: "class",
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Academic Lavender Color Palette (Theme Token Linked)
        "background": withOpacity("--color-bg"),
        "surface": withOpacity("--color-surface"),
        "surface-dim": withOpacity("--color-bg-deep"),
        "surface-bright": withOpacity("--color-surface-high"),
        "surface-container-lowest": withOpacity("--color-bg-deep"),
        "surface-container-low": withOpacity("--color-surface"),
        "surface-container": withOpacity("--color-surface-elevated"),
        "surface-container-high": withOpacity("--color-surface-high"),
        "surface-container-highest": withOpacity("--color-surface-high"),
        "surface-variant": withOpacity("--color-surface-elevated"),
        "on-surface": withOpacity("--color-text-primary"),
        "on-surface-variant": withOpacity("--color-text-secondary"),
        "on-background": withOpacity("--color-text-primary"),
        "inverse-surface": withOpacity("--color-text-primary"),
        "inverse-on-surface": withOpacity("--color-bg"),

        // Primary: Lavender
        "primary": withOpacity("--color-primary"),
        "primary-hover": withOpacity("--color-primary-hover"),
        "primary-active": withOpacity("--color-primary-active"),
        "primary-container": withOpacity("--color-primary-soft"),
        "primary-soft": withOpacity("--color-primary-soft"),
        "primary-muted": withOpacity("--color-secondary"),
        "on-primary": "var(--color-on-primary)",
        "on-primary-container": withOpacity("--color-text-primary"),
        "primary-fixed": withOpacity("--color-primary-hover"),
        "primary-fixed-dim": withOpacity("--color-primary"),
        "on-primary-fixed": "var(--color-on-primary)",
        "on-primary-fixed-variant": withOpacity("--color-primary-soft"),
        "surface-tint": withOpacity("--color-primary"),
        "inverse-primary": withOpacity("--color-primary-soft"),

        // Secondary: Muted Violet / Deep Plum
        "secondary": withOpacity("--color-secondary"),
        "secondary-hover": withOpacity("--color-secondary"),
        "secondary-soft": withOpacity("--color-secondary-soft"),
        "secondary-container": withOpacity("--color-secondary-container"),
        "on-secondary": withOpacity("--color-text-primary"),
        "on-secondary-container": withOpacity("--color-text-primary"),
        "secondary-fixed": withOpacity("--color-secondary"),
        "secondary-fixed-dim": withOpacity("--color-secondary"),
        "on-secondary-fixed": "var(--color-on-primary)",
        "on-secondary-fixed-variant": withOpacity("--color-secondary-soft"),

        // Tertiary: Scholarly Gold / Highlight
        "tertiary": withOpacity("--color-tertiary"),
        "tertiary-container": withOpacity("--color-surface-elevated"),
        "on-tertiary": "var(--color-on-primary)",
        "on-tertiary-container": withOpacity("--color-text-primary"),
        "tertiary-fixed": withOpacity("--color-tertiary"),
        "tertiary-fixed-dim": withOpacity("--color-tertiary"),
        "on-tertiary-fixed": "var(--color-on-primary)",
        "on-tertiary-fixed-variant": withOpacity("--color-surface-elevated"),

        // Outlines & Borders
        "outline": withOpacity("--color-border-active"),
        "outline-variant": withOpacity("--color-border"),
        "border": withOpacity("--color-border"),
        "border-subtle": withOpacity("--color-border-subtle"),
        "border-primary": withOpacity("--color-border-active"),

        // Status & Errors
        "success": withOpacity("--color-success"),
        "on-success": "var(--color-on-primary)",
        "warning": withOpacity("--color-warning"),
        "on-warning": "var(--color-on-primary)",
        "error": withOpacity("--color-error"),
        "on-error": "var(--color-on-primary)",
        "error-container": withOpacity("--color-surface-high"),
        "on-error-container": withOpacity("--color-error"),

        // Backward compatibility mappings
        "bg-primary": withOpacity("--color-bg"),
        "bg-surface": withOpacity("--color-surface"),
      },
      fontFamily: {
        "headline": ["Space Grotesk", "sans-serif"],
        "headline-sm": ["Space Grotesk", "sans-serif"],
        "headline-md": ["Space Grotesk", "sans-serif"],
        "display-lg": ["Space Grotesk", "sans-serif"],
        "sans": ["Manrope", "sans-serif"],
        "ui": ["Manrope", "sans-serif"],
        "ui-label-sm": ["Manrope", "sans-serif"],
        "ui-label-md": ["Manrope", "sans-serif"],
        "ui-label-lg": ["Manrope", "sans-serif"],
        "serif": ["\"Source Serif 4\"", "Georgia", "serif"],
        "content-body": ["\"Source Serif 4\"", "Georgia", "serif"],
        "content-quote": ["\"Source Serif 4\"", "Georgia", "serif"],
        "mono": ["JetBrains Mono", "monospace"],
        "mono-label": ["JetBrains Mono", "monospace"],
      },
      fontSize: {
        "mono-label": ["13px", { lineHeight: "18px", fontWeight: "400" }],
        "ui-label-sm": ["12px", { lineHeight: "16px", fontWeight: "500" }],
        "ui-label-md": ["14px", { lineHeight: "20px", fontWeight: "500" }],
        "ui-label-lg": ["16px", { lineHeight: "24px", fontWeight: "600" }],
        "content-body": ["17px", { lineHeight: "28px", fontWeight: "400" }],
        "content-quote": ["18px", { lineHeight: "30px", fontWeight: "400" }],
        "headline-sm": ["22px", { lineHeight: "28px", fontWeight: "600" }],
        "headline-md": ["30px", { lineHeight: "36px", fontWeight: "600" }],
        "display-lg": ["44px", { lineHeight: "52px", letterSpacing: "-0.02em", fontWeight: "700" }],
      },
      spacing: {
        "unit": "4px",
        "stack-sm": "8px",
        "stack-md": "16px",
        "stack-lg": "32px",
        "gutter": "24px",
        "container-padding": "32px",
        "sidebar-width": "320px",
      },
      borderRadius: {
        "DEFAULT": "0.25rem", // 4px
        "sm": "0.125rem",     // 2px
        "md": "0.375rem",     // 6px
        "lg": "0.5rem",       // 8px
        "xl": "0.75rem",      // 12px
        "2xl": "1rem",        // 16px
        "full": "9999px",
      },
    },
  },
  plugins: [],
};
