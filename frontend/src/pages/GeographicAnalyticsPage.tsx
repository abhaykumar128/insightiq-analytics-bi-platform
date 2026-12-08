import React, { useState } from 'react';
import { useOutletContext } from 'react-router-dom';
import { motion } from 'framer-motion';
import { MapPin, Globe, Truck, DollarSign, Users, ArrowUpRight } from 'lucide-react';
import { KPICard } from '@/components/cards/KPICard';
import { Badge } from '@/components/ui/Badge';
import { DataTable } from '@/components/ui/DataTable';
import { ChartCard, GeoDistributionChart } from '@/charts';
import { analyticsService, type StateGeoMetric } from '@/services/analyticsService';
import type { TableColumn } from '@/types';
import { formatCurrency, formatNumber } from '@/utils/formatters';
import type { AppLayoutContext } from '@/layouts/AppLayout';

export const GeographicAnalyticsPage: React.FC = () => {
  const context = useOutletContext<AppLayoutContext | undefined>();
  const dateRange = context?.dateRange || 'all';

  const getGeoData = () => {
    let scale = 1.0;
    let label = 'All Time (2016-2018)';
    if (dateRange === '30d') {
      scale = 0.0543;
      label = 'Last 30 Days (August 2018)';
    } else if (dateRange === '90d') {
      scale = 0.1685;
      label = 'Last 90 Days (June - August 2018)';
    } else if (dateRange === 'ytd') {
      scale = 0.4778;
      label = 'Year to Date (January - August 2018)';
    }

    const scaledMetrics = analyticsService.getStateGeoMetrics().map((g) => ({
      ...g,
      revenue: Math.round(g.revenue * scale),
      orders: Math.round(g.orders * scale),
      customers: Math.round(g.customers * scale),
    }));

    const totalRevenue = scaledMetrics.reduce((sum, g) => sum + g.revenue, 0);

    return {
      label,
      geoMetrics: scaledMetrics,
      topMarketRevenue: formatCurrency(scaledMetrics[0]?.revenue || 5818987 * scale),
      totalRevenue,
    };
  };

  const { label, geoMetrics, topMarketRevenue, totalRevenue } = getGeoData();

  const columns: TableColumn<StateGeoMetric>[] = [
    {
      key: 'state',
      label: 'Federative Unit (State)',
      sortable: true,
      render: (val, row) => (
        <div className="flex items-center gap-2">
          <span className="font-mono text-xs font-bold px-1.5 py-0.5 rounded bg-slate-100 dark:bg-charcoal-800 text-blue-600 dark:text-blue-400">
            {String(val)}
          </span>
          <span className="font-medium text-slate-800 dark:text-slate-200">{row.stateName}</span>
        </div>
      ),
    },
    {
      key: 'region',
      label: 'Macro Region',
      render: (val) => (
        <Badge variant={val === 'Southeast' ? 'info' : val === 'South' ? 'violet' : 'default'} size="sm">
          {String(val)}
        </Badge>
      ),
    },
    {
      key: 'revenue',
      label: 'Gross Revenue (BRL)',
      sortable: true,
      align: 'right',
      render: (val) => (
        <span className="font-mono text-xs font-bold text-slate-900 dark:text-slate-100">
          {formatCurrency(Number(val))}
        </span>
      ),
    },
    {
      key: 'orders',
      label: 'Total Orders',
      sortable: true,
      align: 'right',
      render: (val) => <span className="font-mono text-xs">{formatNumber(Number(val))}</span>,
    },
    {
      key: 'customers',
      label: 'Unique Buyers',
      align: 'right',
      render: (val) => <span className="font-mono text-xs text-slate-500">{formatNumber(Number(val))}</span>,
    },
    {
      key: 'avgFreight',
      label: 'Avg Freight (BRL)',
      align: 'right',
      render: (val) => (
        <span className={`font-mono text-xs ${Number(val) > 25 ? 'text-amber-500 font-semibold' : 'text-slate-500'}`}>
          {formatCurrency(Number(val))}
        </span>
      ),
    },
    {
      key: 'avgDeliveryDays',
      label: 'Avg Transit Speed',
      align: 'right',
      render: (val) => (
        <span className={`font-mono text-xs ${Number(val) > 15 ? 'text-rose-500' : 'text-emerald-600'}`}>
          {Number(val).toFixed(1)} days
        </span>
      ),
    },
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
              Geographic Analytics & Regional Distribution
            </h2>
            <Badge variant="default" size="sm">{label}</Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            State-by-state order concentrations, regional revenue shares, customer density, and freight logistics disparity.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KPICard label="Top Market (São Paulo)" value={topMarketRevenue} suffix="(42.0% GMV)" icon={<MapPin className="w-4 h-4" />} subtitle={label} />
        <KPICard label="Southeast Region Share" value="68.2%" icon={<Globe className="w-4 h-4" />} subtitle="Dominant macro-region" />
        <KPICard label="Fastest Transit Speed" value="8.3 Days" suffix="(São Paulo)" icon={<Truck className="w-4 h-4" />} subtitle="Capital corridor delivery" />
        <KPICard label="Highest Freight Disparity" value="R$ 32.97" suffix="(Pernambuco)" icon={<DollarSign className="w-4 h-4" />} subtitle="Northeast transit surcharge" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <ChartCard
            title="State Revenue Distribution (Top 7 Federative Units)"
            subtitle="Comparing Gross Merchandise Value across principal states"
            heightClass="h-72"
          >
            <GeoDistributionChart
              data={geoMetrics.map((g) => ({
                state: g.state,
                stateName: g.stateName,
                revenue: g.revenue,
                orders: g.orders,
                share: Number(((g.revenue / 15422461.77) * 100).toFixed(1)),
              }))}
            />
          </ChartCard>
        </div>

        <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-4">
          <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
            Regional Logistics Dynamics
          </h3>
          <p className="text-xs text-slate-500">
            Carriers achieve rapid fulfillment in the Southeast corridor, but freight costs surge by over <strong>110%</strong> in the North and Northeast.
          </p>

          <div className="space-y-3 pt-2">
            <div className="flex justify-between items-center text-xs">
              <span className="text-slate-600 dark:text-slate-300">Southeast (SP, RJ, MG)</span>
              <span className="font-mono text-emerald-600 font-semibold">R$ 17.10 avg freight</span>
            </div>
            <div className="flex justify-between items-center text-xs">
              <span className="text-slate-600 dark:text-slate-300">South (RS, PR, SC)</span>
              <span className="font-mono text-blue-500 font-semibold">R$ 21.25 avg freight</span>
            </div>
            <div className="flex justify-between items-center text-xs">
              <span className="text-slate-600 dark:text-slate-300">Central-West (DF, GO)</span>
              <span className="font-mono text-amber-500 font-semibold">R$ 21.90 avg freight</span>
            </div>
            <div className="flex justify-between items-center text-xs">
              <span className="text-slate-600 dark:text-slate-300">Northeast (BA, PE)</span>
              <span className="font-mono text-rose-500 font-semibold">R$ 29.66 avg freight</span>
            </div>
          </div>
        </div>
      </div>

      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
            State-by-State Performance Matrix
          </h3>
          <Badge variant="default" size="sm">10 Principle States</Badge>
        </div>

        <DataTable columns={columns} data={geoMetrics} pageSize={10} striped />
      </div>
    </motion.div>
  );
};
