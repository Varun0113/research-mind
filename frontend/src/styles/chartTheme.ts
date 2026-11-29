/**
 * Academic Lavender Chart Theme Configuration
 * Supports dynamic Dark and Light theme styling for Recharts
 */

export const getChartTheme = () => ({
  grid: 'var(--chart-grid)',
  text: 'var(--chart-text)',
  primary: 'var(--chart-color-1)',
  secondary: 'var(--chart-color-2)',
  tertiary: 'var(--chart-color-3)',
  colors: [
    'var(--chart-color-1)',
    'var(--chart-color-2)',
    'var(--chart-color-3)',
    'var(--chart-color-4)',
    'var(--chart-color-5)',
    'var(--chart-color-6)',
  ],
  tooltipStyle: {
    backgroundColor: 'var(--chart-tooltip-bg)',
    borderColor: 'var(--chart-tooltip-border)',
    borderRadius: '4px',
    color: 'var(--chart-tooltip-text)',
    fontSize: '11px',
    fontFamily: 'JetBrains Mono',
    boxShadow: 'var(--chart-tooltip-shadow)',
    padding: '8px 12px',
  },
  itemStyle: {
    color: 'var(--chart-tooltip-text)',
    fontSize: '11px',
    fontFamily: 'JetBrains Mono',
  },
  labelStyle: {
    color: 'var(--chart-tooltip-secondary)',
    fontSize: '11px',
    fontFamily: 'JetBrains Mono',
    fontWeight: 600,
    marginBottom: '4px',
  },
  legendStyle: {
    fontSize: '11px',
    color: 'var(--chart-text)',
  },
  posColors: {
    NOUN: 'var(--chart-color-1)',
    VERB: 'var(--chart-color-2)',
    ADJ: 'var(--chart-color-4)',
    ADV: 'var(--chart-color-6)',
    PROPN: 'var(--chart-color-3)',
    ADP: 'var(--chart-color-5)',
    DET: 'var(--color-text-muted)',
    NUM: 'var(--chart-text)',
  } as Record<string, string>,
});

export default getChartTheme;
