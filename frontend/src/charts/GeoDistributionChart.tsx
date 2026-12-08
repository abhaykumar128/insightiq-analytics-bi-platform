import React from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';
import type { GeoDistributionPoint } from '@/services/dashboardService';
import { CustomChartTooltip } from './CustomChartTooltip';

export interface GeoDistributionChartProps {
  data: GeoDistributionPoint[];
}

export const GeoDistributionChart: React.FC<GeoDistributionChartProps> = ({ data }) => {
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={data} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" className="text-slate-200 dark:text-charcoal-800" />
        <XAxis
          dataKey="state"
          tickLine={false}
          axisLine={false}
          tick={{ fontSize: 11, fill: '#94a3b8' }}
        />
        <YAxis
          tickLine={false}
          axisLine={false}
          tickFormatter={(val) => `R$${(val / 1000000).toFixed(1)}M`}
          tick={{ fontSize: 11, fill: '#94a3b8' }}
        />
        <Tooltip content={<CustomChartTooltip isCurrency />} />
        <Bar
          dataKey="revenue"
          name="Revenue"
          fill="#06b6d4"
          radius={[4, 4, 0, 0]}
        />
      </BarChart>
    </ResponsiveContainer>
  );
};
