import React from 'react';
import { formatCurrency, formatNumber } from '@/utils/formatters';

export interface TooltipItem {
  name: string;
  value: number;
  color?: string;
  isCurrency?: boolean;
}

export interface CustomChartTooltipProps {
  active?: boolean;
  payload?: Array<{
    name: string;
    value: number;
    color?: string;
    payload?: Record<string, unknown>;
  }>;
  label?: string;
  isCurrency?: boolean;
}

export const CustomChartTooltip: React.FC<CustomChartTooltipProps> = ({
  active,
  payload,
  label,
  isCurrency = false,
}) => {
  if (!active || !payload || payload.length === 0) {
    return null;
  }

  return (
    <div className="rounded-lg border border-slate-200 dark:border-charcoal-700 bg-white/95 dark:bg-charcoal-800/95 p-3 shadow-xl backdrop-blur-md text-xs z-50">
      {label && (
        <p className="font-semibold text-slate-900 dark:text-slate-100 mb-2 border-b border-slate-100 dark:border-charcoal-700 pb-1">
          {label}
        </p>
      )}
      <div className="space-y-1.5">
        {payload.map((item, index) => {
          const formatted = isCurrency
            ? formatCurrency(item.value)
            : formatNumber(item.value);

          return (
            <div key={index} className="flex items-center justify-between gap-4">
              <div className="flex items-center gap-1.5">
                <span
                  className="w-2.5 h-2.5 rounded-full shrink-0"
                  style={{ backgroundColor: item.color || '#3b82f6' }}
                />
                <span className="text-slate-600 dark:text-slate-300 capitalize">
                  {item.name}:
                </span>
              </div>
              <span className="font-semibold text-slate-900 dark:text-slate-100 font-mono">
                {formatted}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};
