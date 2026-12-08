import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Database,
  Sparkles,
  Download,
  Archive,
  Trash2,
  RefreshCw,
  Edit3,
  Clock,
  Bookmark,
  MessageSquare,
  Compass,
  RotateCcw,
  FileSpreadsheet,
  Search,
} from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { useWorkspace } from '@/context/WorkspaceContext';
import { workspaceService, type WorkspaceDataset } from '@/services/workspaceService';

export const MyDatasetsPage: React.FC = () => {
  const navigate = useNavigate();
  const { workspaceDatasets, activeDatasetId, selectActiveDataset, refreshWorkspace, seedSampleDataset } = useWorkspace();
  const [viewMode, setViewMode] = useState<'cards' | 'table'>('cards');
  const [search, setSearch] = useState('');
  const [renamingId, setRenamingId] = useState<string | null>(null);
  const [renameText, setRenameText] = useState('');

  const filtered = workspaceDatasets.filter(
    (d) =>
      d.dataset_name.toLowerCase().includes(search.toLowerCase()) ||
      d.original_filename.toLowerCase().includes(search.toLowerCase()) ||
      d.detected_domain.toLowerCase().includes(search.toLowerCase())
  );

  const handleRename = async (ds: WorkspaceDataset) => {
    if (!renameText.trim()) return;
    await workspaceService.patchDataset(ds.dataset_id, { dataset_name: renameText.trim() });
    setRenamingId(null);
    await refreshWorkspace();
  };

  return (
    <motion.div initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 dark:text-slate-100">My Datasets (Persistent Workspace)</h2>
          <p className="text-xs text-slate-500 mt-1">
            All uploaded datasets & documents are stored durably on the backend and persist across reloads and restarts.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button size="sm" variant="outline" onClick={() => setViewMode(viewMode === 'cards' ? 'table' : 'cards')}>
            {viewMode === 'cards' ? 'Table View' : 'Card View'}
          </Button>
          <Button size="sm" variant="primary" onClick={() => navigate('/data-ingestion')}>
            Upload New File
          </Button>
        </div>
      </div>

      <div className="flex items-center gap-3">
        <div className="relative flex-1 max-w-md">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filter by dataset name, filename, or domain..."
            className="w-full pl-9 pr-3 py-2 text-xs rounded-lg border border-slate-200 dark:border-charcoal-700 bg-white dark:bg-charcoal-900"
          />
        </div>
      </div>

      {filtered.length === 0 ? (
        <div className="p-10 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 text-center space-y-3">
          <Database className="w-8 h-8 text-slate-400 mx-auto" />
          <p className="text-sm font-semibold text-slate-800 dark:text-slate-200">No datasets in your workspace yet.</p>
          <div className="flex justify-center gap-2">
            <Button size="sm" variant="primary" onClick={() => navigate('/data-ingestion')}>Upload File</Button>
            <Button size="sm" variant="outline" onClick={seedSampleDataset}>Load Sample Retail Dataset</Button>
          </div>
        </div>
      ) : viewMode === 'cards' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {filtered.map((ds) => (
            <div
              key={ds.dataset_id}
              className={`p-5 rounded-xl border bg-white dark:bg-charcoal-900 shadow-sm space-y-3 ${
                ds.dataset_id === activeDatasetId ? 'border-blue-500' : 'border-slate-200 dark:border-charcoal-800'
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <div>
                  {renamingId === ds.dataset_id ? (
                    <div className="flex items-center gap-1.5">
                      <input
                        value={renameText}
                        onChange={(e) => setRenameText(e.target.value)}
                        className="px-2 py-1 text-xs border rounded bg-slate-50 dark:bg-charcoal-950"
                      />
                      <Button size="sm" variant="primary" onClick={() => handleRename(ds)}>Save</Button>
                    </div>
                  ) : (
                    <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">{ds.dataset_name}</h3>
                  )}
                  <p className="text-2xs font-mono text-slate-400">{ds.original_filename} • v{ds.dataset_version} • {ds.file_format} ({ds.size_formatted})</p>
                </div>
                <div className="flex items-center gap-1">
                  <Badge variant="success" size="sm">{ds.processing_status}</Badge>
                  <Badge variant="violet" size="sm">{ds.detected_domain}</Badge>
                </div>
              </div>

              <p className="text-2xs text-slate-500">
                {ds.row_count.toLocaleString()} rows × {ds.column_count} cols • Quality: {ds.data_quality_score ?? '—'}% • Uploaded: {new Date(ds.upload_timestamp).toLocaleString()}
              </p>

              <div className="flex flex-wrap gap-1.5 pt-2 border-t border-slate-100 dark:border-charcoal-800">
                <Button size="sm" variant="primary" leftIcon={<Sparkles className="w-3 h-3" />} onClick={async () => { await selectActiveDataset(ds.dataset_id); navigate('/data-discovery'); }}>
                  AI Discovery
                </Button>
                <Button size="sm" variant="outline" onClick={async () => { await selectActiveDataset(ds.dataset_id); navigate('/ai-copilot'); }}>
                  Ask Copilot
                </Button>
                <Button size="sm" variant="ghost" leftIcon={<Edit3 className="w-3 h-3" />} onClick={() => { setRenamingId(ds.dataset_id); setRenameText(ds.dataset_name); }}>
                  Rename
                </Button>
                <a href={workspaceService.getDownloadUrl(ds.dataset_id)} className="inline-flex items-center gap-1 px-2 py-1 text-xs text-slate-500 hover:text-slate-800">
                  <Download className="w-3 h-3" /> Download
                </a>
                <button onClick={async () => { await workspaceService.reprocessDataset(ds.dataset_id); refreshWorkspace(); }} className="inline-flex items-center gap-1 px-2 py-1 text-xs text-slate-500 hover:text-blue-500">
                  <RefreshCw className="w-3 h-3" /> Reprocess
                </button>
                <button onClick={async () => { await workspaceService.archiveDataset(ds.dataset_id); refreshWorkspace(); }} className="inline-flex items-center gap-1 px-2 py-1 text-xs text-slate-500 hover:text-amber-500">
                  <Archive className="w-3 h-3" /> Archive
                </button>
                <button onClick={async () => { await workspaceService.deleteDataset(ds.dataset_id); refreshWorkspace(); }} className="inline-flex items-center gap-1 px-2 py-1 text-xs text-rose-500 hover:underline">
                  <Trash2 className="w-3 h-3" /> Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-50 dark:bg-charcoal-950 text-2xs uppercase text-slate-500">
              <tr>
                <th className="p-3">Dataset</th>
                <th className="p-3">Format</th>
                <th className="p-3">Rows × Cols</th>
                <th className="p-3">Domain</th>
                <th className="p-3">Quality</th>
                <th className="p-3">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-charcoal-800">
              {filtered.map((ds) => (
                <tr key={ds.dataset_id}>
                  <td className="p-3 font-semibold">{ds.dataset_name}</td>
                  <td className="p-3 font-mono">{ds.file_format} ({ds.size_formatted})</td>
                  <td className="p-3 font-mono">{ds.row_count} × {ds.column_count}</td>
                  <td className="p-3">{ds.detected_domain}</td>
                  <td className="p-3">{ds.data_quality_score ?? '—'}%</td>
                  <td className="p-3 flex gap-2">
                    <button onClick={async () => { await selectActiveDataset(ds.dataset_id); navigate('/data-discovery'); }} className="text-blue-500 hover:underline">Open</button>
                    <button onClick={async () => { await workspaceService.archiveDataset(ds.dataset_id); refreshWorkspace(); }} className="text-amber-500 hover:underline">Archive</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </motion.div>
  );
};

export const RecentActivityPage: React.FC = () => {
  const { activityLog } = useWorkspace();
  return (
    <div className="space-y-4">
      <h2 className="text-xl font-bold text-slate-900 dark:text-slate-100">Workspace Activity Timeline</h2>
      <div className="space-y-2.5">
        {activityLog.map((act) => (
          <div key={act.activity_id} className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 flex items-center justify-between gap-4">
            <div className="flex items-start gap-3">
              <Clock className="w-4 h-4 text-blue-500 mt-0.5" />
              <div>
                <p className="text-xs font-bold text-slate-900 dark:text-slate-100">{act.title}</p>
                <p className="text-2xs text-slate-500">{act.description}</p>
              </div>
            </div>
            <span className="text-2xs font-mono text-slate-400">{new Date(act.created_at).toLocaleString()}</span>
          </div>
        ))}
        {activityLog.length === 0 && <p className="text-xs text-slate-400">No workspace events logged yet.</p>}
      </div>
    </div>
  );
};

export const SavedAnalysesPage: React.FC = () => {
  const { savedCharts, savedAnalyses } = useWorkspace();
  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold text-slate-900 dark:text-slate-100">Saved Charts & Analyses</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {savedCharts.map((c) => (
          <div key={c.chart_id} className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-1">
            <div className="flex items-center gap-2">
              <Bookmark className="w-4 h-4 text-blue-500" />
              <h3 className="text-sm font-bold">{c.title}</h3>
            </div>
            <p className="text-2xs text-slate-400 font-mono">Saved: {new Date(c.created_at).toLocaleString()} • {c.chart_spec.chart_type}</p>
          </div>
        ))}
        {savedAnalyses.map((a) => (
          <div key={a.analysis_id} className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-1">
            <h3 className="text-sm font-bold">{a.title}</h3>
            <p className="text-2xs text-slate-400">{a.analysis_type} • {new Date(a.created_at).toLocaleString()}</p>
          </div>
        ))}
        {savedCharts.length === 0 && savedAnalyses.length === 0 && (
          <p className="text-xs text-slate-400">Save charts from AI Data Discovery to see them here.</p>
        )}
      </div>
    </div>
  );
};

export const SavedReportsWorkspacePage: React.FC = () => {
  const navigate = useNavigate();
  const { aiReports } = useWorkspace();
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-bold text-slate-900 dark:text-slate-100">Saved Workspace Reports</h2>
        <Button size="sm" variant="primary" leftIcon={<FileSpreadsheet className="w-3.5 h-3.5" />} onClick={() => navigate('/ai-reports')}>
          Generate New Report
        </Button>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {aiReports.map((r) => (
          <div key={r.report_id} className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-2">
            <h3 className="text-sm font-bold">{r.title}</h3>
            <p className="text-xs text-slate-500 line-clamp-3">{r.report_payload.executive_summary}</p>
            <Button size="sm" variant="outline" onClick={() => navigate('/ai-reports')}>Open in Report Center</Button>
          </div>
        ))}
        {aiReports.length === 0 && <p className="text-xs text-slate-400">No saved AI reports yet.</p>}
      </div>
    </div>
  );
};

export const AIConversationsWorkspacePage: React.FC = () => {
  const navigate = useNavigate();
  const { conversations, selectConversation } = useWorkspace();
  return (
    <div className="space-y-4">
      <h2 className="text-xl font-bold text-slate-900 dark:text-slate-100">Saved AI Copilot Conversations</h2>
      <div className="space-y-2.5">
        {conversations.map((c) => (
          <div
            key={c.conversation_id}
            onClick={async () => {
              await selectConversation(c.conversation_id);
              navigate('/ai-copilot');
            }}
            className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 hover:border-blue-500 cursor-pointer flex items-center justify-between"
          >
            <div className="flex items-center gap-3">
              <MessageSquare className="w-4 h-4 text-violet-500" />
              <div>
                <p className="text-xs font-bold">{c.title}</p>
                <p className="text-2xs text-slate-400">{c.message_count} messages</p>
              </div>
            </div>
            <Button size="sm" variant="outline">Resume Chat</Button>
          </div>
        ))}
        {conversations.length === 0 && <p className="text-xs text-slate-400">No saved Copilot sessions yet.</p>}
      </div>
    </div>
  );
};

export const AnalyticsRoadmapsWorkspacePage: React.FC = () => {
  const navigate = useNavigate();
  const { roadmaps, selectActiveDataset } = useWorkspace();
  return (
    <div className="space-y-4">
      <h2 className="text-xl font-bold text-slate-900 dark:text-slate-100">Saved Analytics Roadmaps</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {roadmaps.map((rm) => (
          <div key={rm.roadmap_id} className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Compass className="w-4 h-4 text-blue-500" />
                <h3 className="text-sm font-bold">{rm.dataset_name}</h3>
              </div>
              <Badge variant="violet" size="sm">{rm.completion_pct}% Complete</Badge>
            </div>
            <p className="text-2xs text-slate-400">Current Step: {rm.current_step_number} of {rm.steps.length} • Domain: {rm.detected_domain}</p>
            <Button size="sm" variant="primary" onClick={async () => { await selectActiveDataset(rm.dataset_id); navigate('/data-discovery'); }}>
              Continue Roadmap
            </Button>
          </div>
        ))}
        {roadmaps.length === 0 && <p className="text-xs text-slate-400">Upload a dataset to generate your personalized roadmap.</p>}
      </div>
    </div>
  );
};

export const ArchivedDatasetsPage: React.FC = () => {
  const { archivedDatasets, refreshWorkspace } = useWorkspace();
  return (
    <div className="space-y-4">
      <h2 className="text-xl font-bold text-slate-900 dark:text-slate-100">Archived Datasets</h2>
      <div className="space-y-2.5">
        {archivedDatasets.map((ds) => (
          <div key={ds.dataset_id} className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 flex items-center justify-between">
            <div>
              <p className="text-xs font-bold">{ds.dataset_name}</p>
              <p className="text-2xs text-slate-400">{ds.original_filename} • {ds.size_formatted}</p>
            </div>
            <div className="flex gap-2">
              <Button size="sm" variant="outline" leftIcon={<RotateCcw className="w-3.5 h-3.5" />} onClick={async () => { await workspaceService.restoreDataset(ds.dataset_id); refreshWorkspace(); }}>
                Restore
              </Button>
              <Button size="sm" variant="ghost" leftIcon={<Trash2 className="w-3.5 h-3.5 text-rose-500" />} onClick={async () => { await workspaceService.deleteDataset(ds.dataset_id); refreshWorkspace(); }}>
                Delete Forever
              </Button>
            </div>
          </div>
        ))}
        {archivedDatasets.length === 0 && <p className="text-xs text-slate-400">No archived datasets.</p>}
      </div>
    </div>
  );
};
