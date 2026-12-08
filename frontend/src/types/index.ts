export type { Theme, ThemeContextValue } from './theme';

export interface KPIData {
  label: string;
  value: string | number;
  change?: number;
  changeLabel?: string;
  trend?: 'up' | 'down' | 'neutral';
  icon?: string;
  prefix?: string;
  suffix?: string;
}

export interface NavItem {
  label: string;
  path: string;
  icon: string;
  badge?: string | number;
  children?: NavItem[];
}

export interface TableColumn<T = any> {
  key: keyof T | string;
  label: string;
  sortable?: boolean;
  width?: string;
  align?: 'left' | 'center' | 'right';
  render?: (value: any, row: T) => React.ReactNode;
}

export interface PaginationState {
  page: number;
  pageSize: number;
  total: number;
}

export interface ToastMessage {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  title: string;
  description?: string;
  duration?: number;
}

export interface DatasetInfo {
  id: string;
  name: string;
  fileName: string;
  rowCount: number;
  columnCount: number;
  fileSize: string;
  uploadedAt: string;
  status: 'pending' | 'profiled' | 'loaded' | 'error';
}

export interface PipelineRun {
  id: string;
  status: 'running' | 'completed' | 'failed' | 'cancelled';
  startedAt: string;
  completedAt?: string;
  duration?: string;
  recordsProcessed: number;
  recordsRejected: number;
  errorMessage?: string;
}
