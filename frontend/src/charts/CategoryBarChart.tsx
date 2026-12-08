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
import type { CategoryPerformancePoint } from '@/services/dashboardService';
import { CustomChartTooltip } from './CustomChartTooltip';
import { formatCurrency } from '@/utils/formatters';

export interface CategoryBarChartProps {
  data: CategoryPerformancePoint[];
}

export const CategoryBarChart: React.FC<CategoryBarChartProps> = ({ data }) => {
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart
        data={data}
        layout="vertical"
        margin={{ top: 5, right: 30, left: 40, bottom: 5 }}
      >
        <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="currentColor" className="text-slate-200 dark:text-charcoal-800" />
        <XAxis
          type="number"
          tickLine={false}
          axisLine={false}
          tickFormatter={(val) => `R$${(val / 1000).toFixed(0)}k`}
          tick={{ fontSize: 10, fill: '#94a3b8' }}
        />
        <YAxis
          dataKey="displayName"
          type="category"
          tickLine={false}
          axisLine={false}
          width={110}
          tick={{ fontSize: 11, fill: '#94a3b8' }}
        />
        <Tooltip content={<CustomChartTooltip isCurrency />} />
        <Bar
          dataKey="revenue"
          name="Revenue"
          fill="#3b82f6"
          radius={[0, 4, 4, 0]}
        />
      </BarChart>
    </ResponsiveContainer>
  );
};
