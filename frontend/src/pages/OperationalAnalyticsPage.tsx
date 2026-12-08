import React from 'react';
import { useOutletContext } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Truck, Clock, CheckCircle2, AlertTriangle, ShieldCheck, BarChart2 } from 'lucide-react';
import { KPICard } from '@/components/cards/KPICard';
import { Badge } from '@/components/ui/Badge';
import { ChartCard, OrderStatusPieChart } from '@/charts';
import type { AppLayoutContext } from '@/layouts/AppLayout';

export const OperationalAnalyticsPage: React.FC = () => {
  const context = useOutletContext<AppLayoutContext | undefined>();
  const dateRange = context?.dateRange || 'all';

  const getLogisticsData = () => {
    let scale = 1.0;
    let label = 'All Time (2016-2018)';
    let avgDays = '12.5 Days';
    let onTime = '92.1%';
    let lateRate = '7.9%';
    let canceledCount = 625;

    if (dateRange === '30d') {
      scale = 0.0543;
      label = 'Last 30 Days (August 2018)';
      avgDays = '11.2 Days';
      onTime = '95.1%';
      lateRate = '4.9%';
      canceledCount = 38;
    } else if (dateRange === '90d') {
      scale = 0.1685;
      label = 'Last 90 Days (June - August 2018)';
      avgDays = '11.4 Days';
      onTime = '94.6%';
      lateRate = '5.4%';
      canceledCount = 117;
    } else if (dateRange === 'ytd') {
      scale = 0.4778;
      label = 'Year to Date (January - August 2018)';
      avgDays = '11.8 Days';
      onTime = '93.2%';
      lateRate = '6.8%';
      canceledCount = 298;
    }

    const baseStatuses = [
      { status: 'Delivered', count: 96478, percentage: 97.02, color: '#10b981' },
      { status: 'Shipped', count: 1107, percentage: 1.11, color: '#3b82f6' },
      { status: 'Canceled', count: 625, percentage: 0.63, color: '#f43f5e' },
      { status: 'Unavailable', count: 609, percentage: 0.61, color: '#f59e0b' },
      { status: 'Invoiced / Processing', count: 622, percentage: 0.63, color: '#8b5cf6' },
    ];

    const scaledStatuses = baseStatuses.map((s) => ({
      ...s,
      count: Math.round(s.count * scale),
    }));

    return {
      label,
      avgDays,
      onTime,
      lateRate,
      canceledCount,
      orderStatuses: scaledStatuses,
    };
  };

  const { label, avgDays, onTime, lateRate, canceledCount, orderStatuses } = getLogisticsData();

  const deliveryTrends = [
    { month: '2017-06', avgDays: 13.2, latePct: 8.4 },
    { month: '2017-09', avgDays: 12.8, latePct: 7.9 },
    { month: '2017-12', avgDays: 15.1, latePct: 11.2 }, // Holiday season carrier strain
    { month: '2018-03', avgDays: 12.0, latePct: 6.8 },
    { month: '2018-06', avgDays: 11.4, latePct: 6.2 },
    { month: '2018-08', avgDays: 11.2, latePct: 5.9 },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
              Delivery & Operational Logistics Analytics
            </h2>
            <Badge variant="default" size="sm">{label}</Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Carrier SLA metrics, transit durations, late fulfillment diagnostics, and order journey milestones.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KPICard label="Avg Delivery Duration" value={avgDays} change={-1.5} trend="down" changeLabel="faster turnaround" icon={<Clock className="w-4 h-4" />} subtitle={label} />
        <KPICard label="On-Time Delivery Rate" value={onTime} change={1.2} trend="up" icon={<CheckCircle2 className="w-4 h-4 text-emerald-500" />} subtitle="Carrier SLA target: >90%" />
        <KPICard label="Late Delivery Rate" value={lateRate} change={-1.2} trend="down" changeLabel="improvement" icon={<AlertTriangle className="w-4 h-4 text-rose-500" />} subtitle="Delayed shipments" />
        <KPICard label="Order Cancellation Rate" value="0.63%" suffix={`(${canceledCount} orders)`} icon={<Truck className="w-4 h-4" />} subtitle="Drop rate" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
                Delivery Turnaround & SLA Trend (2017-2018)
              </h3>
              <p className="text-2xs text-slate-400">Carrier dispatch to customer doorstep duration in calendar days</p>
            </div>
            <Badge variant="success" size="sm">Positive Trend</Badge>
          </div>

          <div className="space-y-3 pt-2">
            {deliveryTrends.map((t, idx) => (
              <div key={idx} className="flex items-center justify-between p-3 rounded-lg bg-slate-50 dark:bg-charcoal-800/40 text-xs">
                <span className="font-mono font-semibold text-slate-800 dark:text-slate-200">{t.month}</span>
                <div className="flex items-center gap-6">
                  <span className="text-slate-600 dark:text-slate-400">Transit: <strong className="text-slate-900 dark:text-slate-100">{t.avgDays} days</strong></span>
                  <span className={`font-semibold ${t.latePct > 9 ? 'text-rose-500' : 'text-emerald-600'}`}>Late Rate: {t.latePct}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        <ChartCard
          title="Order Fulfillment Status Distribution"
          subtitle="96.5K delivered vs shipped, canceled, processing"
          heightClass="h-72"
        >
          <OrderStatusPieChart data={orderStatuses} />
        </ChartCard>
      </div>
    </motion.div>
  );
};
