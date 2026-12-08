import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
  TrendingUp,
  Search,
  BookOpen,
  Filter,
  Code,
  AlertCircle,
  CheckCircle,
  Copy,
  ExternalLink,
} from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { Modal } from '@/components/ui/Modal';
import { analyticsService, type KPICatalogueItem } from '@/services/analyticsService';

export const KPIExplorerPage: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string>('ALL');
  const [activeKpi, setActiveKpi] = useState<KPICatalogueItem | null>(null);
  const [copied, setCopied] = useState(false);

  const kpis = analyticsService.getKPICatalogue();

  const filteredKpis = kpis.filter((kpi) => {
    const matchesSearch =
      kpi.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      kpi.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
      kpi.formula.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCat = selectedCategory === 'ALL' || kpi.category === selectedCategory;
    return matchesSearch && matchesCat;
  });

  const handleCopySql = (sql: string) => {
    navigator.clipboard.writeText(sql);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const categories = ['ALL', 'SALES', 'CUSTOMERS', 'OPERATIONS', 'REVIEWS'];

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
            Standardized Business KPI Catalogue
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Enterprise single-source-of-truth metric glossary: formulas, source grains, SQL definitions, and limitations.
          </p>
        </div>
        <Badge variant="violet" size="md">
          {kpis.length} Standardized Metrics
        </Badge>
      </div>

      {/* Filter and Search Bar */}
      <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
        <div className="flex-1 max-w-md">
          <Input
            placeholder="Search metric name, formula, or table..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            leftIcon={<Search className="w-4 h-4" />}
            size="sm"
          />
        </div>

        <div className="flex gap-1.5 overflow-x-auto pb-1 sm:pb-0">
          {categories.map((cat) => (
            <button
              key={cat}
              onClick={() => setSelectedCategory(cat)}
              className={`px-3 py-1.5 text-xs font-semibold rounded-lg transition-colors whitespace-nowrap ${
                selectedCategory === cat
                  ? 'bg-blue-600 text-white shadow-sm'
                  : 'bg-white dark:bg-charcoal-900 text-slate-600 dark:text-slate-400 border border-slate-200 dark:border-charcoal-700 hover:bg-slate-50 dark:hover:bg-charcoal-800'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {filteredKpis.map((kpi) => (
          <div
            key={kpi.id}
            onClick={() => setActiveKpi(kpi)}
            className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm flex flex-col justify-between space-y-4 cursor-pointer hover:border-blue-500/50 hover:shadow-md transition-all group"
          >
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Badge variant={kpi.category === 'SALES' ? 'info' : kpi.category === 'CUSTOMERS' ? 'violet' : 'default'} size="sm">
                  {kpi.category}
                </Badge>
                <span className="text-2xs font-semibold text-emerald-600 dark:text-emerald-400">
                  {kpi.change}
                </span>
              </div>

              <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100 group-hover:text-blue-500 transition-colors">
                {kpi.name}
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed line-clamp-2">
                {kpi.description}
              </p>
            </div>

            <div className="pt-3 border-t border-slate-100 dark:border-charcoal-800 flex items-center justify-between">
              <div>
                <span className="text-2xs uppercase text-slate-400 font-semibold">Value</span>
                <p className="text-base font-extrabold text-slate-900 dark:text-slate-100 font-mono">
                  {kpi.currentValue}
                </p>
              </div>

              <Button size="sm" variant="ghost" className="text-2xs px-2.5 py-1 h-7">
                Inspect Spec
              </Button>
            </div>
          </div>
        ))}
      </div>

      {/* KPI Detail Modal */}
      {activeKpi && (
        <Modal
          isOpen={!!activeKpi}
          onClose={() => setActiveKpi(null)}
          title={activeKpi.name}
          description={`Standardized Enterprise Definition • ${activeKpi.category}`}
          size="lg"
        >
          <div className="space-y-5 text-xs text-slate-700 dark:text-slate-300">
            {/* Header Value & Change */}
            <div className="p-4 rounded-xl bg-slate-50 dark:bg-charcoal-800/60 border border-slate-100 dark:border-charcoal-700 flex items-center justify-between">
              <div>
                <span className="text-2xs text-slate-400 uppercase font-bold">Current Metric Value</span>
                <p className="text-2xl font-black text-slate-900 dark:text-slate-50 font-mono mt-0.5">
                  {activeKpi.currentValue}
                </p>
              </div>
              <div className="text-right">
                <span className="text-2xs text-slate-400 uppercase font-bold">Comparison Period</span>
                <p className="text-xs font-semibold text-slate-700 dark:text-slate-300 mt-0.5">
                  {activeKpi.comparisonPeriod} ({activeKpi.change})
                </p>
              </div>
            </div>

            {/* Description */}
            <div>
              <h4 className="font-bold text-slate-900 dark:text-slate-100 uppercase text-2xs tracking-wider mb-1">
                Business Meaning
              </h4>
              <p className="leading-relaxed">{activeKpi.description}</p>
            </div>

            {/* Formula & Tables */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <h4 className="font-bold text-slate-900 dark:text-slate-100 uppercase text-2xs tracking-wider mb-1">
                  Mathematical Formula
                </h4>
                <code className="block p-2 rounded bg-slate-100 dark:bg-charcoal-800 text-2xs font-mono text-blue-600 dark:text-blue-400">
                  {activeKpi.formula}
                </code>
              </div>
              <div>
                <h4 className="font-bold text-slate-900 dark:text-slate-100 uppercase text-2xs tracking-wider mb-1">
                  Table Grain & Sources
                </h4>
                <p className="text-2xs mb-1">Grain: <em>{activeKpi.grain}</em></p>
                <div className="flex gap-1 flex-wrap">
                  {activeKpi.sourceTables.map((t, i) => (
                    <span key={i} className="text-2xs font-mono px-1.5 py-0.5 rounded bg-slate-100 dark:bg-charcoal-800 text-slate-600 dark:text-slate-300">
                      {t}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            {/* SQL Calculation Snippet */}
            <div>
              <div className="flex items-center justify-between mb-1">
                <h4 className="font-bold text-slate-900 dark:text-slate-100 uppercase text-2xs tracking-wider">
                  PostgreSQL Calculation Source
                </h4>
                <button
                  onClick={() => handleCopySql(activeKpi.sqlSnippet)}
                  className="text-2xs font-medium text-blue-500 hover:text-blue-600 flex items-center gap-1"
                >
                  <Copy className="w-3 h-3" />
                  {copied ? 'Copied to clipboard' : 'Copy SQL'}
                </button>
              </div>
              <pre className="p-3 rounded-lg bg-slate-900 text-slate-200 font-mono text-2xs overflow-x-auto leading-relaxed">
                {activeKpi.sqlSnippet}
              </pre>
            </div>

            {/* Known Limitations */}
            <div className="p-3 rounded-lg bg-amber-50 dark:bg-amber-950/20 border border-amber-200 dark:border-amber-900/40 text-amber-900 dark:text-amber-300 text-2xs">
              <span className="font-bold block mb-0.5">Known Metric Boundary / Limitation:</span>
              <p>{activeKpi.limitations}</p>
            </div>
          </div>
        </Modal>
      )}
    </motion.div>
  );
};
