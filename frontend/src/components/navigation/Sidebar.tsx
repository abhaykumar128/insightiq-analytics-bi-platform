import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Box,
  Database,
  UploadCloud,
  FileSearch,
  GitBranch,
  ShieldCheck,
  Server,
  TrendingUp,
  BarChart3,
  Globe,
  FileText,
  Activity,
  Settings,
  ChevronLeft,
  ChevronRight,
  Layers,
  BrainCircuit,
  AlertTriangle,
  Sparkles,
  Cpu,
  LineChart,
  Bot,
  Lightbulb,
  SearchCode,
  FileSpreadsheet,
  HelpCircle,
  FolderKanban,
  History,
  BookmarkCheck,
  Map,
  Archive,
  MessageSquare,
} from 'lucide-react';
import { cn } from '@/utils/cn';

export interface SidebarProps {
  collapsed: boolean;
  onToggle: () => void;
  className?: string;
}

interface NavItem {
  label: string;
  path: string;
  icon: React.ComponentType<{ className?: string }>;
  badge?: string;
}

interface NavGroup {
  title: string;
  items: NavItem[];
}

const NAV_GROUPS: NavGroup[] = [
  {
    title: 'Overview',
    items: [
      { label: 'Overview', path: '/', icon: LayoutDashboard },
      { label: 'How It Works', path: '/welcome', icon: HelpCircle },
      { label: '3D Pipeline', path: '/pipeline-3d', icon: Box, badge: 'Three.js' },
    ],
  },
  {
    title: 'My Workspace',
    items: [
      { label: 'My Datasets', path: '/workspace/datasets', icon: FolderKanban },
      { label: 'Recent Activity', path: '/workspace/activity', icon: History },
      { label: 'Saved Analyses', path: '/workspace/analyses', icon: BookmarkCheck },
      { label: 'Saved Reports', path: '/workspace/reports', icon: FileText },
      { label: 'AI Conversations', path: '/workspace/conversations', icon: MessageSquare },
      { label: 'Analytics Roadmaps', path: '/workspace/roadmaps', icon: Map },
      { label: 'Archived Datasets', path: '/workspace/archived', icon: Archive },
    ],
  },
  {
    title: 'Data Management',
    items: [
      { label: 'Data Sources', path: '/data-sources', icon: Database },
      { label: 'Data Ingestion', path: '/data-ingestion', icon: UploadCloud },
      { label: 'AI Data Discovery', path: '/data-discovery', icon: Sparkles, badge: 'AI' },
      { label: 'Dataset Explorer', path: '/dataset-explorer', icon: FileSearch },
      { label: 'ETL Pipeline', path: '/etl-pipeline', icon: GitBranch },
      { label: 'Data Quality', path: '/data-quality', icon: ShieldCheck, badge: '99.6%' },
      { label: 'Data Warehouse', path: '/data-warehouse', icon: Server },
    ],
  },
  {
    title: 'Intelligence & Insights',
    items: [
      { label: 'Business Analytics', path: '/business-analytics', icon: BarChart3 },
      { label: 'Geographic Analytics', path: '/geographic-analytics', icon: Globe },
      { label: 'KPI Explorer', path: '/kpi-explorer', icon: TrendingUp },
      { label: 'Reports', path: '/reports', icon: FileText },
    ],
  },
  {
    title: 'AI & Predictive Analytics',
    items: [
      { label: 'Predictive Overview', path: '/predictive-overview', icon: BrainCircuit, badge: 'ML' },
      { label: 'Sales Forecasting', path: '/sales-forecasting', icon: LineChart },
      { label: 'Anomaly Monitor', path: '/anomaly-monitor', icon: AlertTriangle },
      { label: 'Explainable AI', path: '/explainable-ai', icon: Sparkles },
      { label: 'ML Model Management', path: '/ml-models', icon: Cpu },
    ],
  },
  {
    title: 'AI Intelligence',
    items: [
      { label: 'AI Business Copilot', path: '/ai-copilot', icon: Bot, badge: 'Agentic' },
      { label: 'AI Insight Center', path: '/ai-insights', icon: Lightbulb },
      { label: 'Investigation Center', path: '/ai-investigations', icon: SearchCode },
      { label: 'AI Report Center', path: '/ai-reports', icon: FileSpreadsheet },
    ],
  },
  {
    title: 'System & Admin',
    items: [
      { label: 'Pipeline Monitoring', path: '/pipeline-monitoring', icon: Activity },
      { label: 'Settings', path: '/settings', icon: Settings },
    ],
  },
];

export const Sidebar: React.FC<SidebarProps> = ({ collapsed, onToggle, className }) => {
  return (
    <aside
      className={cn(
        'relative flex flex-col h-screen border-r transition-all duration-300 z-30 select-none bg-white dark:bg-charcoal-950 border-slate-200 dark:border-charcoal-800',
        collapsed ? 'w-[72px]' : 'w-[250px]',
        className
      )}
    >
      {/* Brand Header */}
      <div className="h-16 flex items-center px-4 border-b border-slate-200 dark:border-charcoal-800 shrink-0">
        <NavLink to="/" className="flex items-center gap-3 overflow-hidden">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-blue-600 via-indigo-600 to-violet-600 flex items-center justify-center text-white shadow-md shadow-blue-500/20 shrink-0">
            <Layers className="w-5 h-5" />
          </div>
          {!collapsed && (
            <div className="flex flex-col truncate">
              <span className="font-bold text-sm text-slate-900 dark:text-slate-100 tracking-tight leading-tight truncate">
                Analytics Intel
              </span>
              <span className="text-2xs text-slate-400 dark:text-slate-500 font-medium tracking-wider uppercase">
                BI Platform
              </span>
            </div>
          )}
        </NavLink>
      </div>

      {/* Nav Menu */}
      <div className="flex-1 overflow-y-auto overflow-x-hidden py-3 px-3 space-y-4">
        {NAV_GROUPS.map((group, gIdx) => (
          <div key={gIdx} className="space-y-1">
            {!collapsed && (
              <h4 className="px-2.5 text-2xs font-semibold uppercase tracking-wider text-slate-400 dark:text-slate-500 mb-1">
                {group.title}
              </h4>
            )}
            {group.items.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  end={item.path === '/'}
                  data-tour-path={item.path}
                  className={({ isActive }) =>
                    cn(
                      'flex items-center gap-3 px-3 py-2 rounded-lg text-xs font-medium transition-all group relative',
                      'data-[tour-active=true]:ring-2 data-[tour-active=true]:ring-blue-500 data-[tour-active=true]:bg-blue-50/90 dark:data-[tour-active=true]:bg-blue-900/40',
                      isActive
                        ? 'bg-blue-50 text-blue-600 dark:bg-blue-900/30 dark:text-blue-400 font-semibold'
                        : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-charcoal-800 hover:text-slate-900 dark:hover:text-slate-200'
                    )
                  }
                  title={collapsed ? item.label : undefined}
                >
                  <Icon className="w-4 h-4 shrink-0 transition-transform group-hover:scale-105" />
                  {!collapsed && <span className="truncate">{item.label}</span>}
                  {!collapsed && item.badge && (
                    <span className="ml-auto text-2xs px-1.5 py-0.5 rounded font-semibold bg-emerald-100 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-400">
                      {item.badge}
                    </span>
                  )}
                </NavLink>
              );
            })}
          </div>
        ))}
      </div>

      {/* Collapse Footer Button */}
      <div className="p-3 border-t border-slate-200 dark:border-charcoal-800 shrink-0">
        <button
          onClick={onToggle}
          className="w-full flex items-center justify-center p-2 rounded-lg text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-charcoal-800 transition-colors"
          title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
          {!collapsed && <span className="ml-2 text-xs font-medium">Collapse Menu</span>}
        </button>
      </div>
    </aside>
  );
};
