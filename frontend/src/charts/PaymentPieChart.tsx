import React from 'react';
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';
import type { PaymentDistributionPoint } from '@/services/dashboardService';
import { CustomChartTooltip } from './CustomChartTooltip';

export interface PaymentPieChartProps {
  data: PaymentDistributionPoint[];
}

const COLORS = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b'];

export const PaymentPieChart: React.FC<PaymentPieChartProps> = ({ data }) => {
  return (
    <ResponsiveContainer width="100%" height="100%">
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="45%"
          innerRadius={50}
          outerRadius={75}
          paddingAngle={3}
          dataKey="value"
          nameKey="type"
        >
          {data.map((_, index) => (
            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
          ))}
        </Pie>
        <Tooltip content={<CustomChartTooltip isCurrency />} />
        <Legend
          verticalAlign="bottom"
          height={36}
          iconType="circle"
          iconSize={8}
          wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }}
        />
      </PieChart>
    </ResponsiveContainer>
  );
};
