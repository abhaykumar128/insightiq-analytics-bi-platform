import React, { useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  UploadCloud,
  FileSpreadsheet,
  FileText,
  CheckCircle2,
  AlertCircle,
  Sparkles,
  Copy,
  Layers,
  Table as TableIcon,
  ArrowRight,
  X,
} from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { DataTable } from '@/components/ui/DataTable';
import { PageHelpButton } from '@/components/onboarding/PageHelpButton';
import { useWorkspace } from '@/context/WorkspaceContext';
import { workspaceService, type WorkspaceDataset } from '@/services/workspaceService';
import type { TableColumn } from '@/types';

const ACCEPTED_EXT = '.csv,.xlsx,.xls,.json,.jsonl,.parquet,.pdf,.docx,.txt';

export const DataIngestionPage: React.FC = () => {
  const navigate = useNavigate();
  const { refreshWorkspace, selectActiveDataset, activeUploadedDataset } = useWorkspace();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [isDragging, setIsDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [uploadedDataset, setUploadedDataset] = useState<WorkspaceDataset | null>(activeUploadedDataset);
  const [previewCols, setPreviewCols] = useState<string[]>([]);
  const [previewRows, setPreviewRows] = useState<Record<string, unknown>[]>([]);
  const [duplicateInfo, setDuplicateInfo] = useState<{ file: File; existing: WorkspaceDataset; message: string } | null>(null);
  const [selectedSheet, setSelectedSheet] = useState<string>('');

  const performUpload = async (
    file: File,
    conflictStrategy: 'prompt' | 'new_copy' | 'new_version' = 'prompt',
    sheetOverride?: string
  ) => {
    setSelectedFile(file);
    setUploading(true);
    setProgress(25);
    setErrorMsg(null);
    setDuplicateInfo(null);

    const progressTimer = setInterval(() => {
      setProgress((p) => (p < 85 ? p + 12 : p));
    }, 250);

    const res = await workspaceService.uploadFile(file, {
      conflictStrategy,
      selectedSheet: sheetOverride || undefined,
    });
    clearInterval(progressTimer);

    if (!res.ok || !res.data) {
      setUploading(false);
      setProgress(0);
      setErrorMsg(res.error || 'Upload failed.');
      return;
    }

    if (res.data.duplicate_detected) {
      setUploading(false);
      setProgress(0);
      setDuplicateInfo({
        file,
        existing: res.data.existing_dataset,
        message: res.data.message,
      });
      return;
    }

    const ds: WorkspaceDataset = res.data.dataset;
    const prev = res.data.preview;
    setUploadedDataset(ds);
    setPreviewCols(prev?.columns || []);
    setPreviewRows(prev?.rows || []);
    setSelectedSheet(ds.selected_sheet || '');
    setProgress(100);
    setUploading(false);

    await refreshWorkspace();
    await selectActiveDataset(ds.dataset_id);
  };

  const handleSheetChange = async (newSheet: string) => {
    if (!uploadedDataset) return;
    setSelectedSheet(newSheet);
    await workspaceService.patchDataset(uploadedDataset.dataset_id, { selected_sheet: newSheet });
    const prevRes = await workspaceService.getPreview(uploadedDataset.dataset_id, 20);
    if (prevRes.ok && prevRes.data) {
      setPreviewCols(prevRes.data.columns);
      setPreviewRows(prevRes.data.rows);
    }
    await refreshWorkspace();
  };

  const tableCols: TableColumn<Record<string, unknown>>[] = previewCols.map((c) => ({
    key: c,
    label: c,
    render: (val) => (
      <span className="font-mono text-2xs text-slate-700 dark:text-slate-300 max-w-[240px] truncate block">
        {val === null || val === undefined || val === '' ? '—' : String(val)}
      </span>
    ),
  }));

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
              Multi-Format Data & Document Ingestion
            </h2>
            <Badge variant="violet" size="sm" dot>Durable Workspace Storage</Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Upload structured datasets (CSV, XLSX, XLS, JSON, Parquet) or documents (PDF, DOCX, TXT). Stored permanently on backend volumes.
          </p>
        </div>

        <PageHelpButton pageId="data-ingestion" />
      </div>

      {/* Dropzone */}
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setIsDragging(false);
          const f = e.dataTransfer.files?.[0];
          if (f) performUpload(f, 'prompt');
        }}
        onClick={() => fileInputRef.current?.click()}
        className={`p-10 rounded-2xl border-2 border-dashed transition-all cursor-pointer text-center space-y-3 ${
          isDragging
            ? 'border-blue-500 bg-blue-50/40 dark:bg-blue-950/20'
            : 'border-slate-300 dark:border-charcoal-700 bg-white dark:bg-charcoal-900 hover:border-blue-400'
        }`}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept={ACCEPTED_EXT}
          className="hidden"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) performUpload(f, 'prompt');
            e.target.value = '';
          }}
        />
        <div className="w-12 h-12 rounded-2xl bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 flex items-center justify-center mx-auto">
          <UploadCloud className="w-6 h-6" />
        </div>
        <div>
          <p className="text-sm font-bold text-slate-900 dark:text-slate-100">
            Drop a dataset or business document here, or click to browse
          </p>
          <p className="text-xs text-slate-500 mt-1">
            Supported: CSV, XLSX, XLS, JSON, JSONL, Parquet, PDF, DOCX, TXT (Max 200 MB • SHA-256 duplicate protection)
          </p>
        </div>
      </div>

      {/* Upload Progress */}
      {uploading && selectedFile && (
        <div className="p-4 rounded-xl border border-blue-200 dark:border-blue-800 bg-blue-50/40 dark:bg-blue-950/20 space-y-2">
          <div className="flex items-center justify-between text-xs font-semibold text-blue-700 dark:text-blue-300">
            <span>Uploading, hashing & running AI Data Discovery for {selectedFile.name}...</span>
            <span>{progress}%</span>
          </div>
          <div className="w-full h-2 rounded-full bg-blue-100 dark:bg-charcoal-800 overflow-hidden">
            <div className="h-full bg-blue-600 transition-all duration-200" style={{ width: `${progress}%` }} />
          </div>
        </div>
      )}

      {/* Error State */}
      {errorMsg && (
        <div className="p-4 rounded-xl border border-rose-300 dark:border-rose-800 bg-rose-50 dark:bg-rose-950/30 flex items-center justify-between text-xs text-rose-700 dark:text-rose-200">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{errorMsg}</span>
          </div>
          <button onClick={() => setErrorMsg(null)}><X className="w-4 h-4" /></button>
        </div>
      )}

      {/* Duplicate Detection Dialog Banner */}
      {duplicateInfo && (
        <div className="p-5 rounded-xl border border-amber-300 dark:border-amber-700 bg-amber-50/70 dark:bg-amber-950/20 space-y-3">
          <div className="flex items-start gap-2.5">
            <Copy className="w-4 h-4 text-amber-600 mt-0.5 shrink-0" />
            <div>
              <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
                Duplicate File Detected (Matching SHA-256 Checksum)
              </h3>
              <p className="text-xs text-slate-600 dark:text-slate-300 mt-0.5">{duplicateInfo.message}</p>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Button
              size="sm"
              variant="primary"
              onClick={async () => {
                await selectActiveDataset(duplicateInfo.existing.dataset_id);
                setDuplicateInfo(null);
                navigate('/data-discovery');
              }}
            >
              Open Existing Dataset
            </Button>
            <Button
              size="sm"
              variant="outline"
              onClick={() => performUpload(duplicateInfo.file, 'new_version')}
            >
              Create New Version (v{duplicateInfo.existing.dataset_version + 1})
            </Button>
            <Button
              size="sm"
              variant="outline"
              onClick={() => performUpload(duplicateInfo.file, 'new_copy')}
            >
              Save as Separate Copy
            </Button>
          </div>
        </div>
      )}

      {/* Successful Upload Summary + Next Action CTA */}
      {uploadedDataset && (
        <div className="p-5 rounded-xl border border-emerald-200 dark:border-emerald-800/60 bg-emerald-50/40 dark:bg-emerald-950/15 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-start gap-3">
              <div className="w-10 h-10 rounded-xl bg-emerald-100 dark:bg-emerald-900/40 text-emerald-600 dark:text-emerald-400 flex items-center justify-center shrink-0">
                {uploadedDataset.file_classification === 'unstructured_text' ? <FileText className="w-5 h-5" /> : <FileSpreadsheet className="w-5 h-5" />}
              </div>
              <div>
                <div className="flex items-center gap-2 flex-wrap">
                  <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
                    {uploadedDataset.dataset_name}
                  </h3>
                  <Badge variant="success" size="sm" dot>{uploadedDataset.processing_status}</Badge>
                  <Badge variant="violet" size="sm">{uploadedDataset.file_classification.replace('_', ' ')}</Badge>
                  <Badge variant="default" size="sm">Domain: {uploadedDataset.detected_domain}</Badge>
                </div>
                <p className="text-2xs text-slate-500 mt-1 font-mono">
                  ID: {uploadedDataset.dataset_id} • {uploadedDataset.file_format} • {uploadedDataset.size_formatted} • {uploadedDataset.row_count.toLocaleString()} rows × {uploadedDataset.column_count} cols
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2 flex-wrap">
              <Button
                size="sm"
                variant="primary"
                leftIcon={<Sparkles className="w-3.5 h-3.5" />}
                onClick={() => navigate('/data-discovery')}
              >
                What Can I Do With This Data?
              </Button>
              <Button
                size="sm"
                variant="outline"
                rightIcon={<ArrowRight className="w-3.5 h-3.5" />}
                onClick={() => navigate('/workspace/datasets')}
              >
                My Datasets
              </Button>
            </div>
          </div>

          {/* Multi-sheet Excel selector */}
          {uploadedDataset.sheet_names && uploadedDataset.sheet_names.length > 1 && (
            <div className="flex items-center gap-2 text-xs pt-2 border-t border-emerald-200/50 dark:border-emerald-800/40">
              <Layers className="w-4 h-4 text-blue-500" />
              <span className="font-semibold">Excel Sheet:</span>
              <select
                value={selectedSheet}
                onChange={(e) => handleSheetChange(e.target.value)}
                className="px-2.5 py-1 rounded border border-slate-300 dark:border-charcoal-700 bg-white dark:bg-charcoal-900 text-xs"
              >
                {uploadedDataset.sheet_names.map((sh) => (
                  <option key={sh} value={sh}>{sh}</option>
                ))}
              </select>
            </div>
          )}
        </div>
      )}

      {/* Preview Table */}
      {previewRows.length > 0 && tableCols.length > 0 && (
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <TableIcon className="w-4 h-4 text-blue-500" />
            <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
              Extracted Data Preview ({previewRows.length} rows)
            </h3>
          </div>
          <DataTable columns={tableCols} data={previewRows} pageSize={10} striped />
        </div>
      )}
    </motion.div>
  );
};
