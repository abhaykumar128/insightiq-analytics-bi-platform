import React, { useState, useEffect, useRef } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import {
  Sun,
  Moon,
  Bell,
  RotateCw,
  Database,
  Sparkles,
  CheckCircle2,
  Check,
  Trash2,
  User,
  Settings,
  Activity,
  ShieldCheck,
  LogOut,
  ChevronDown,
  X,
  ExternalLink,
  Compass,
  BookOpen,
} from 'lucide-react';
import { cn } from '@/utils/cn';
import type { Theme } from '@/types/theme';
import { DatasetSelector, DateRangeFilter, type DateRangePreset } from '@/components/filters';
import { useWorkspace } from '@/context/WorkspaceContext';

export interface HeaderProps {
  theme: Theme;
  onToggleTheme: () => void;
  dateRange?: DateRangePreset;
  onDateRangeChange?: (range: DateRangePreset) => void;
  dataset?: string;
  onDatasetChange?: (dataset: string) => void;
  lastRefreshed?: string;
  onRefresh?: () => void;
  isRefreshing?: boolean;
  className?: string;
}

interface NotificationItem {
  id: string;
  title: string;
  message: string;
  timestamp: string;
  type: 'success' | 'info' | 'system' | 'warning';
  read: boolean;
}

export const Header: React.FC<HeaderProps> = ({
  theme,
  onToggleTheme,
  dateRange = 'all',
  onDateRangeChange = () => {},
  dataset = 'olist-brazil',
  onDatasetChange = () => {},
  lastRefreshed = 'Just now',
  onRefresh = () => {},
  isRefreshing = false,
  className,
}) => {
  const location = useLocation();
  const navigate = useNavigate();
  const { setIsSidebarTourOpen, setIsGlossaryOpen } = useWorkspace();
  const [isLiveBackend, setIsLiveBackend] = useState<boolean>(false);

  // Dropdown states
  const [isNotificationsOpen, setIsNotificationsOpen] = useState(false);
  const [isProfileOpen, setIsProfileOpen] = useState(false);
  const [notificationTab, setNotificationTab] = useState<'all' | 'unread'>('all');

  const notificationsRef = useRef<HTMLDivElement>(null);
  const profileRef = useRef<HTMLDivElement>(null);

  // Notification items state
  const [notifications, setNotifications] = useState<NotificationItem[]>([
    {
      id: 'notif-1',
      title: 'ETL Pipeline Completed',
      message: 'Batch run #978e3c5f loaded 9 staging tables and transformed Star Schema.',
      timestamp: '5 mins ago',
      type: 'success',
      read: false,
    },
    {
      id: 'notif-2',
      title: 'Data Quality Certified',
      message: 'Reliability composite score: 99.6% (Grade A+). 27/28 automated rules passed.',
      timestamp: '15 mins ago',
      type: 'info',
      read: false,
    },
    {
      id: 'notif-3',
      title: 'PostgreSQL Warehouse Active',
      message: 'DirectQuery & Asyncpg connection pool healthy (0.8ms latency).',
      timestamp: '1 hr ago',
      type: 'system',
      read: true,
    },
    {
      id: 'notif-4',
      title: 'Quarantine Anomaly Detected',
      message: '1 duplicate customer record safely quarantined in data/rejected/.',
      timestamp: '3 hrs ago',
      type: 'warning',
      read: true,
    },
  ]);

  const unreadCount = notifications.filter((n) => !n.read).length;

  // Close dropdowns on outside click
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (notificationsRef.current && !notificationsRef.current.contains(event.target as Node)) {
        setIsNotificationsOpen(false);
      }
      if (profileRef.current && !profileRef.current.contains(event.target as Node)) {
        setIsProfileOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  useEffect(() => {
    // Check if FastAPI backend is reachable
    fetch('/api/v1/health')
      .then((res) => {
        if (res.ok) setIsLiveBackend(true);
      })
      .catch(() => {
        setIsLiveBackend(false);
      });
  }, []);

  const markAllAsRead = () => {
    setNotifications((prev) => prev.map((n) => ({ ...n, read: true })));
  };

  const clearAllNotifications = () => {
    setNotifications([]);
  };

  const toggleReadStatus = (id: string) => {
    setNotifications((prev) =>
      prev.map((n) => (n.id === id ? { ...n, read: !n.read } : n))
    );
  };

  const filteredNotifications = notifications.filter((n) =>
    notificationTab === 'unread' ? !n.read : true
  );

  const routeNames: Record<string, string> = {
    '/': 'Executive Overview',
    '/welcome': 'How InsightIQ Works',
    '/pipeline-3d': 'Interactive 3D Pipeline Visualizer',
    '/workspace/datasets': 'My Datasets Workspace',
    '/workspace/activity': 'Recent Activity Timeline',
    '/workspace/analyses': 'Saved Analyses & Insights',
    '/workspace/reports': 'Saved Reports Workspace',
    '/workspace/conversations': 'Saved AI Conversations',
    '/workspace/roadmaps': 'Analytics Roadmaps',
    '/workspace/archived': 'Archived Datasets',
    '/data-sources': 'Data Sources Registry',
    '/data-ingestion': 'Data Ingestion & Upload',
    '/data-discovery': 'AI Data Discovery Hub',
    '/dataset-explorer': 'Dataset Explorer & Schema',
    '/data-profiling': 'Data Profiling & Quality Engine',
    '/etl-pipeline': 'ETL Pipeline Engine',
    '/data-quality': 'Data Quality Governance',
    '/data-warehouse': 'Data Warehouse Explorer',
    '/business-analytics': 'Business Analytics Hub',
    '/geographic-analytics': 'Geographic Analytics',
    '/sql-analytics': 'SQL Analytics Marts',
    '/kpi-explorer': 'Standardized KPI Explorer',
    '/customer-analytics': 'Customer Intelligence',
    '/product-analytics': 'Product Catalog & Performance',
    '/sales-analytics': 'Sales & Revenue Analytics',
    '/operational-analytics': 'Operational Logistics & Delivery SLA',
    '/reports': 'Report Center & Data Export',
    '/pipeline-monitoring': 'Pipeline Telemetry & Monitoring',
    '/settings': 'System Settings',
  };

  const pageTitle = routeNames[location.pathname] || 'Analytics Intelligence Platform';

  return (
    <header
      className={cn(
        'h-16 border-b px-4 sm:px-6 flex items-center justify-between z-20 sticky top-0 backdrop-blur-md transition-colors',
        'bg-white/85 dark:bg-charcoal-950/85 border-slate-200 dark:border-charcoal-800',
        className
      )}
    >
      {/* Page Title & Breadcrumb */}
      <div className="flex items-center gap-3">
        <div className="flex flex-col">
          <span className="text-2xs font-semibold uppercase tracking-wider text-slate-400 dark:text-slate-500">
            Analytics Intelligence
          </span>
          <h1 className="text-sm font-bold text-slate-900 dark:text-slate-100 leading-tight">
            {pageTitle}
          </h1>
        </div>
      </div>

      {/* Global Controls & Actions */}
      <div className="flex items-center gap-3">
        {/* Dataset Selector */}
        <div className="hidden md:block">
          <DatasetSelector value={dataset} onChange={onDatasetChange} />
        </div>

        {/* Global Date Filter */}
        <div className="hidden sm:block">
          <DateRangeFilter value={dateRange} onChange={onDateRangeChange} />
        </div>

        {/* Dynamic Live vs Demo Mode Indicator */}
        {isLiveBackend ? (
          <div
            title="FastAPI backend connected on port 8000"
            className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-full text-2xs font-medium border bg-emerald-50 text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800/40"
          >
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
            <span>Warehouse Live Sync</span>
          </div>
        ) : (
          <div
            title="FastAPI backend offline on port 8000. Displaying deterministic Olist baseline dataset."
            className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-full text-2xs font-medium border bg-violet-50 text-violet-700 dark:bg-violet-950/40 dark:text-violet-300 border-violet-200 dark:border-violet-800/40"
          >
            <span className="w-1.5 h-1.5 rounded-full bg-violet-500" />
            <span>Demo Baseline Mode</span>
          </div>
        )}

        {/* Refresh Button & Timestamp */}
        <div className="flex items-center gap-1.5 text-2xs text-slate-400 border-l pl-3 border-slate-200 dark:border-charcoal-800">
          <button
            onClick={onRefresh}
            disabled={isRefreshing}
            className="p-1.5 rounded-lg text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-charcoal-800 transition-colors disabled:opacity-50"
            title="Refresh dashboard metrics"
          >
            <RotateCw className={cn('w-3.5 h-3.5', isRefreshing && 'animate-spin text-blue-500')} />
          </button>
          <span className="hidden xl:inline">{lastRefreshed}</span>
        </div>

        {/* Guided Tour & Glossary Buttons */}
        <div className="flex items-center gap-1 border-l pl-2 border-slate-200 dark:border-charcoal-800">
          <button
            onClick={() => setIsSidebarTourOpen(true)}
            aria-label="Start Interactive Guided Tour"
            className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs font-medium text-blue-600 dark:text-blue-400 hover:bg-blue-50 dark:hover:bg-blue-900/20 transition-colors"
            title="Start Interactive Guided Tour"
          >
            <Compass className="w-3.5 h-3.5" />
            <span className="hidden lg:inline">Tour</span>
          </button>
          <button
            onClick={() => setIsGlossaryOpen(true)}
            aria-label="Open Analytics Glossary"
            className="p-2 rounded-lg text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-charcoal-800 transition-colors"
            title="Analytics Glossary & Help"
          >
            <BookOpen className="w-4 h-4" />
          </button>
        </div>

        {/* Theme Toggle Button */}
        <button
          onClick={onToggleTheme}
          aria-label="Toggle Theme"
          className="p-2 rounded-lg text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-charcoal-800 transition-colors"
          title={`Switch to ${theme === 'dark' ? 'Light' : 'Dark'} Mode`}
        >
          {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-slate-600" />}
        </button>

        {/* ------------------------------------------------------------------ */}
        {/* Interactive Notification Bell & Popover Menu                      */}
        {/* ------------------------------------------------------------------ */}
        <div className="relative" ref={notificationsRef}>
          <button
            onClick={() => {
              setIsNotificationsOpen((prev) => !prev);
              setIsProfileOpen(false);
            }}
            aria-label="Notifications"
            className={cn(
              'relative p-2 rounded-lg transition-colors',
              isNotificationsOpen
                ? 'bg-blue-50 dark:bg-charcoal-800 text-blue-600 dark:text-blue-400'
                : 'text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-charcoal-800'
            )}
            title="Open Notification Center"
          >
            <Bell className="w-4 h-4" />
            {unreadCount > 0 && (
              <span className="absolute top-1 right-1 min-w-[16px] h-4 px-1 rounded-full bg-blue-600 text-white text-[9px] font-bold flex items-center justify-center border-2 border-white dark:border-charcoal-950">
                {unreadCount}
              </span>
            )}
          </button>

          {/* Notifications Dropdown Panel */}
          {isNotificationsOpen && (
            <div className="absolute right-0 mt-2 w-80 sm:w-96 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-xl z-50 overflow-hidden animate-in fade-in slide-in-from-top-2 duration-150">
              {/* Header */}
              <div className="p-3.5 border-b border-slate-100 dark:border-charcoal-800 flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Bell className="w-4 h-4 text-blue-500" />
                  <span className="text-xs font-bold text-slate-900 dark:text-slate-100">
                    Notifications
                  </span>
                  {unreadCount > 0 && (
                    <span className="px-1.5 py-0.2 rounded-full text-2xs font-semibold bg-blue-100 text-blue-700 dark:bg-blue-950/60 dark:text-blue-300">
                      {unreadCount} new
                    </span>
                  )}
                </div>

                <div className="flex items-center gap-2">
                  {unreadCount > 0 && (
                    <button
                      onClick={markAllAsRead}
                      className="text-2xs text-blue-600 dark:text-blue-400 hover:underline flex items-center gap-1 font-medium"
                      title="Mark all notifications as read"
                    >
                      <Check className="w-3 h-3" /> Mark all read
                    </button>
                  )}
                  <button
                    onClick={() => setIsNotificationsOpen(false)}
                    className="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>

              {/* Filter Tabs */}
              <div className="flex border-b border-slate-100 dark:border-charcoal-800 bg-slate-50/50 dark:bg-charcoal-950/40 text-2xs font-medium px-3 pt-2">
                <button
                  onClick={() => setNotificationTab('all')}
                  className={cn(
                    'pb-2 px-2.5 border-b-2 font-semibold transition-all',
                    notificationTab === 'all'
                      ? 'border-blue-600 text-blue-600 dark:text-blue-400'
                      : 'border-transparent text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'
                  )}
                >
                  All ({notifications.length})
                </button>
                <button
                  onClick={() => setNotificationTab('unread')}
                  className={cn(
                    'pb-2 px-2.5 border-b-2 font-semibold transition-all',
                    notificationTab === 'unread'
                      ? 'border-blue-600 text-blue-600 dark:text-blue-400'
                      : 'border-transparent text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'
                  )}
                >
                  Unread ({unreadCount})
                </button>
              </div>

              {/* Notification List */}
              <div className="max-h-72 overflow-y-auto divide-y divide-slate-100 dark:divide-charcoal-800/60">
                {filteredNotifications.length === 0 ? (
                  <div className="p-6 text-center text-slate-400 text-xs">
                    No {notificationTab === 'unread' ? 'unread' : ''} notifications.
                  </div>
                ) : (
                  filteredNotifications.map((notif) => (
                    <div
                      key={notif.id}
                      onClick={() => toggleReadStatus(notif.id)}
                      className={cn(
                        'p-3 text-left transition-colors cursor-pointer flex gap-3 items-start hover:bg-slate-50 dark:hover:bg-charcoal-800/40',
                        !notif.read && 'bg-blue-50/30 dark:bg-blue-950/10'
                      )}
                    >
                      <div className="shrink-0 mt-0.5">
                        {notif.type === 'success' && (
                          <div className="w-6 h-6 rounded-full bg-emerald-100 dark:bg-emerald-950/60 text-emerald-600 dark:text-emerald-400 flex items-center justify-center">
                            <CheckCircle2 className="w-3.5 h-3.5" />
                          </div>
                        )}
                        {notif.type === 'info' && (
                          <div className="w-6 h-6 rounded-full bg-blue-100 dark:bg-blue-950/60 text-blue-600 dark:text-blue-400 flex items-center justify-center">
                            <Sparkles className="w-3.5 h-3.5" />
                          </div>
                        )}
                        {notif.type === 'system' && (
                          <div className="w-6 h-6 rounded-full bg-violet-100 dark:bg-violet-950/60 text-violet-600 dark:text-violet-400 flex items-center justify-center">
                            <Database className="w-3.5 h-3.5" />
                          </div>
                        )}
                        {notif.type === 'warning' && (
                          <div className="w-6 h-6 rounded-full bg-amber-100 dark:bg-amber-950/60 text-amber-600 dark:text-amber-400 flex items-center justify-center">
                            <Activity className="w-3.5 h-3.5" />
                          </div>
                        )}
                      </div>

                      <div className="flex-1 min-w-0">
                        <div className="flex items-center justify-between gap-1">
                          <p className={cn('text-xs font-semibold leading-tight text-slate-900 dark:text-slate-100', !notif.read && 'text-blue-950 dark:text-blue-200')}>
                            {notif.title}
                          </p>
                          <span className="text-[10px] text-slate-400 whitespace-nowrap">
                            {notif.timestamp}
                          </span>
                        </div>
                        <p className="text-2xs text-slate-600 dark:text-slate-400 mt-0.5 leading-snug">
                          {notif.message}
                        </p>
                      </div>

                      {!notif.read && (
                        <span className="w-1.5 h-1.5 rounded-full bg-blue-500 shrink-0 mt-1.5" />
                      )}
                    </div>
                  ))
                )}
              </div>

              {/* Footer */}
              <div className="p-2.5 border-t border-slate-100 dark:border-charcoal-800 bg-slate-50/70 dark:bg-charcoal-950/70 flex items-center justify-between">
                <button
                  onClick={clearAllNotifications}
                  className="text-2xs text-slate-400 hover:text-rose-500 dark:hover:text-rose-400 transition-colors flex items-center gap-1"
                >
                  <Trash2 className="w-3 h-3" /> Clear list
                </button>
                <button
                  onClick={() => {
                    setIsNotificationsOpen(false);
                    navigate('/pipeline-monitoring');
                  }}
                  className="text-2xs font-semibold text-blue-600 dark:text-blue-400 hover:underline flex items-center gap-1"
                >
                  Telemetry Logs <ExternalLink className="w-3 h-3" />
                </button>
              </div>
            </div>
          )}
        </div>

        {/* ------------------------------------------------------------------ */}
        {/* Interactive User Profile Button & Dropdown Menu                   */}
        {/* ------------------------------------------------------------------ */}
        <div className="relative" ref={profileRef}>
          <button
            onClick={() => {
              setIsProfileOpen((prev) => !prev);
              setIsNotificationsOpen(false);
            }}
            className={cn(
              'flex items-center gap-2 pl-2 border-l border-slate-200 dark:border-charcoal-800 py-1 rounded-lg transition-colors group',
              isProfileOpen && 'bg-slate-100 dark:bg-charcoal-800'
            )}
            title="Open User Profile & Settings"
          >
            <div className="w-7 h-7 rounded-full bg-gradient-to-tr from-blue-600 to-violet-600 text-white font-semibold text-2xs flex items-center justify-center shadow-sm ring-2 ring-transparent group-hover:ring-blue-400/40 transition-all">
              BA
            </div>
            <div className="hidden 2xl:flex flex-col text-left">
              <span className="text-xs font-semibold text-slate-800 dark:text-slate-200 leading-tight">
                Abhay
              </span>
              <span className="text-2xs text-slate-400">Lead Analyst</span>
            </div>
            <ChevronDown className={cn('w-3.5 h-3.5 text-slate-400 transition-transform duration-150', isProfileOpen && 'rotate-180')} />
          </button>

          {/* User Profile Dropdown Menu */}
          {isProfileOpen && (
            <div className="absolute right-0 mt-2 w-72 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-xl z-50 overflow-hidden animate-in fade-in slide-in-from-top-2 duration-150">
              {/* Profile Card Header */}
              <div className="p-4 border-b border-slate-100 dark:border-charcoal-800 bg-gradient-to-br from-slate-50 to-blue-50/30 dark:from-charcoal-900 dark:to-charcoal-950">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-blue-600 to-violet-600 text-white font-bold text-sm flex items-center justify-center shadow-md">
                    BA
                  </div>
                  <div className="min-w-0">
                    <p className="text-sm font-bold text-slate-900 dark:text-slate-100 leading-tight truncate">
                      Abhay
                    </p>
                    <p className="text-2xs text-slate-500 dark:text-slate-400 truncate">
                      lead.analyst@company.internal
                    </p>
                    <span className="inline-block mt-1 px-1.5 py-0.5 rounded text-[10px] font-bold bg-emerald-100 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-400">
                      Enterprise Admin
                    </span>
                  </div>
                </div>
              </div>

              {/* Navigation Menu Options */}
              <div className="p-2 space-y-0.5 text-xs text-slate-700 dark:text-slate-300">
                <button
                  onClick={() => {
                    setIsProfileOpen(false);
                    navigate('/settings');
                  }}
                  className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg hover:bg-slate-100 dark:hover:bg-charcoal-800 transition-colors text-left"
                >
                  <Settings className="w-4 h-4 text-slate-400" />
                  <span>Warehouse & App Settings</span>
                </button>

                <button
                  onClick={() => {
                    setIsProfileOpen(false);
                    navigate('/pipeline-monitoring');
                  }}
                  className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg hover:bg-slate-100 dark:hover:bg-charcoal-800 transition-colors text-left"
                >
                  <Activity className="w-4 h-4 text-blue-500" />
                  <span>Pipeline Telemetry & Logs</span>
                </button>

                <button
                  onClick={() => {
                    setIsProfileOpen(false);
                    navigate('/data-quality');
                  }}
                  className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg hover:bg-slate-100 dark:hover:bg-charcoal-800 transition-colors text-left"
                >
                  <ShieldCheck className="w-4 h-4 text-emerald-500" />
                  <span>Data Quality Governance</span>
                </button>

                <button
                  onClick={() => {
                    setIsProfileOpen(false);
                    navigate('/data-warehouse');
                  }}
                  className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg hover:bg-slate-100 dark:hover:bg-charcoal-800 transition-colors text-left"
                >
                  <Database className="w-4 h-4 text-violet-500" />
                  <span>Kimball Star Schema Dictionary</span>
                </button>

                <div className="my-1.5 border-t border-slate-100 dark:border-charcoal-800" />

                <button
                  onClick={onToggleTheme}
                  className="w-full flex items-center justify-between px-3 py-2 rounded-lg hover:bg-slate-100 dark:hover:bg-charcoal-800 transition-colors text-left"
                >
                  <div className="flex items-center gap-2.5">
                    {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-slate-500" />}
                    <span>Theme Mode</span>
                  </div>
                  <span className="text-2xs text-slate-400 capitalize">{theme}</span>
                </button>

                <div className="my-1.5 border-t border-slate-100 dark:border-charcoal-800" />

                <button
                  onClick={() => {
                    setIsProfileOpen(false);
                    alert('Session reset: Active workspace is Enterprise Analytics (Olist E-Commerce).');
                  }}
                  className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg hover:bg-rose-50 dark:hover:bg-rose-950/20 text-rose-600 dark:text-rose-400 transition-colors text-left"
                >
                  <LogOut className="w-4 h-4" />
                  <span>Switch Workspace / Reset</span>
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
