import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts';
import {
  Sparkles,
  CheckCircle2,
  Compass,
  BarChart2,
  Cpu,
  MessageSquare,
  Bookmark,
  ArrowRight,
  UploadCloud,
  AlertTriangle,
  FileText,
} from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { PageHelpButton } from '@/components/onboarding/PageHelpButton';
import { useWorkspace } from '@/context/WorkspaceContext';
import { workspaceService } from '@/services/workspaceService';

const CHART_COLORS = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b', '#ec4899', '#06b6d4'];

export const AIDataDiscoveryPage: React.FC = () => {
  const navigate = useNavigate();
  const {
    activeUploadedDataset,
    activeDiscovery,
    setActiveDiscovery,
    refreshWorkspace,
    seedSampleDataset,
    sendCopilotMessage,
  } = useWorkspace();

  const [tab, setTab] = useState<'summary' | 'use_cases' | 'roadmap' | 'charts' | 'ml' | 'columns'>('use_cases');
  const [savingMsg, setSavingMsg] = useState<string | null>(null);
  const [domainOverride, setDomainOverride] = useState<string>('');

  if (!activeUploadedDataset || !activeDiscovery) {
    return (
      <div className="p-10 rounded-2xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 text-center space-y-4 max-w-2xl mx-auto my-8">
        <Sparkles className="w-10 h-10 text-violet-500 mx-auto" />
        <h2 className="text-lg font-bold text-slate-900 dark:text-slate-100">
          AI Data Discovery & Guided Analytics
        </h2>
        <p className="text-xs text-slate-500 leading-relaxed">
          Upload any dataset (CSV, Excel, JSON, Parquet) or business document (PDF, DOCX, TXT) to unlock automated profiling,
          domain understanding, "What Can I Do With This Data?", AI-recommended charts, ML advice, and your personalized step-by-step roadmap.
        </p>
        <div className="flex items-center justify-center gap-3 pt-2">
          <Button size="sm" variant="primary" leftIcon={<UploadCloud className="w-4 h-4" />} onClick={() => navigate('/data-ingestion')}>
            Upload Dataset / Document
          </Button>
          <Button size="sm" variant="outline" onClick={seedSampleDataset}>
            Load Sample Retail Dataset
          </Button>
        </div>
      </div>
    );
  }

  const { dataset, discovery, roadmap } = activeDiscovery;
  const summary = discovery.ai_summary || {};
  const steps = roadmap?.steps || discovery.roadmap_steps || [];

  const handleStepAction = async (stepNumber: number, status: 'completed' | 'skipped' | 'in_progress') => {
    const res = await workspaceService.updateRoadmapStep(dataset.dataset_id, stepNumber, status);
    if (res.ok && res.data) {
      setActiveDiscovery((prev) => (prev ? { ...prev, roadmap: res.data as any } : prev));
      await refreshWorkspace();
    }
  };

  const handleSaveChart = async (title: string, spec: Record<string, any>) => {
    const res = await workspaceService.saveChart(dataset.dataset_id, title, spec);
    if (res.ok) {
      setSavingMsg(`Saved chart "${title}" to My Workspace -> Saved Analyses`);
      await refreshWorkspace();
      setTimeout(() => setSavingMsg(null), 3000);
    }
  };

  const handleDomainCorrection = async (newDomain: string) => {
    setDomainOverride(newDomain);
    await workspaceService.patchDataset(dataset.dataset_id, { detected_domain: newDomain });
    const discRes = await workspaceService.getDiscovery(dataset.dataset_id);
    if (discRes.ok && discRes.data) setActiveDiscovery(discRes.data);
    await refreshWorkspace();
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
              AI Data Discovery: {dataset.dataset_name}
            </h2>
            <Badge variant="violet" size="sm">{discovery.domain_analysis?.detected_domain}</Badge>
            <Badge variant="success" size="sm">Quality {dataset.data_quality_score ?? '—'}%</Badge>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            {dataset.original_filename} • {dataset.file_format} • {dataset.row_count.toLocaleString()} rows × {dataset.column_count} cols
          </p>
        </div>
        <div className="flex items-center gap-2">
          <PageHelpButton pageId="data-discovery" />
          <Button
            size="sm"
            variant="primary"
            leftIcon={<MessageSquare className="w-3.5 h-3.5" />}
            onClick={() => navigate('/ai-copilot')}
          >
            Ask AI Copilot
          </Button>
        </div>
      </div>

      {savingMsg && (
        <div className="p-3 rounded-xl border border-emerald-300 bg-emerald-50 dark:bg-emerald-950/30 text-xs text-emerald-700 dark:text-emerald-300">
          {savingMsg}
        </div>
      )}

      {/* Sub-Navigation Tabs */}
      <div className="flex flex-wrap gap-1.5 border-b border-slate-200 dark:border-charcoal-800 pb-2">
        {[
          { id: 'use_cases', label: `What Can I Do With This Data? (${discovery.use_cases.length})` },
          { id: 'roadmap', label: `Personalized Roadmap (${roadmap?.completion_pct ?? 0}%)` },
          { id: 'summary', label: 'AI Dataset Summary' },
          { id: 'charts', label: `Recommended Charts (${discovery.chart_recommendations.length})` },
          { id: 'ml', label: `ML Model Advisor (${discovery.ml_recommendations.length})` },
          { id: 'columns', label: `Columns & Semantics (${discovery.semantic_columns.length})` },
        ].map((t) => (
          <button
            key={t.id}
            onClick={() => setTab(t.id as any)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
              tab === t.id
                ? 'bg-blue-600 text-white'
                : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-charcoal-800'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* 1. What Can I Do With This Data? */}
      {tab === 'use_cases' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {discovery.use_cases.map((uc) => (
            <div key={uc.use_case_id} className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm flex flex-col justify-between space-y-3">
              <div className="space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <Badge
                    variant={
                      uc.readiness_status === 'Ready to use'
                        ? 'success'
                        : uc.readiness_status === 'Requires data cleaning'
                        ? 'warning'
                        : 'error'
                    }
                    size="sm"
                  >
                    {uc.readiness_status}
                  </Badge>
                  <Badge variant="default" size="sm">{uc.difficulty_level}</Badge>
                </div>
                <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">{uc.name}</h3>
                <p className="text-xs text-slate-600 dark:text-slate-300">{uc.simple_explanation}</p>
                <div className="text-2xs text-slate-400 space-y-0.5 pt-1">
                  <p><strong>Solves:</strong> {uc.business_problem_solved}</p>
                  <p><strong>Method / Chart:</strong> {uc.recommended_method} • {uc.recommended_chart}</p>
                  <p><strong>Columns used:</strong> {uc.available_columns.join(', ') || 'None'}</p>
                  {uc.missing_requirements.length > 0 && (
                    <p className="text-amber-500"><strong>Missing:</strong> {uc.missing_requirements.join(', ')}</p>
                  )}
                </div>
              </div>
              <div className="pt-2 border-t border-slate-100 dark:border-charcoal-800 flex justify-end">
                <Button size="sm" variant="outline" rightIcon={<ArrowRight className="w-3.5 h-3.5" />} onClick={() => navigate(uc.relevant_page)}>
                  Explore Feature
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* 2. Personalized Analytics Roadmap */}
      {tab === 'roadmap' && (
        <div className="space-y-3">
          {steps.map((st) => (
            <div
              key={st.step_number}
              className={`p-4 rounded-xl border transition-all ${
                st.status === 'completed'
                  ? 'border-emerald-200 dark:border-emerald-900/50 bg-emerald-50/30 dark:bg-emerald-950/10'
                  : 'border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900'
              }`}
            >
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-mono font-bold text-blue-600">Step {st.step_number}</span>
                    <h4 className="text-sm font-bold text-slate-900 dark:text-slate-100">{st.title}</h4>
                    <Badge variant={st.status === 'completed' ? 'success' : st.status === 'skipped' ? 'default' : 'violet'} size="sm">
                      {st.status}
                    </Badge>
                    {st.optional && <Badge variant="default" size="sm">Optional</Badge>}
                  </div>
                  <p className="text-xs text-slate-600 dark:text-slate-300">{st.simple_explanation}</p>
                  <p className="text-2xs text-slate-400">
                    <strong>Action:</strong> {st.recommended_action} • <strong>Expected:</strong> {st.expected_output}
                  </p>
                </div>

                <div className="flex items-center gap-2 shrink-0">
                  <Button size="sm" variant="outline" onClick={() => navigate(st.destination_page)}>
                    Open Page
                  </Button>
                  {st.status !== 'completed' && (
                    <Button size="sm" variant="primary" leftIcon={<CheckCircle2 className="w-3.5 h-3.5" />} onClick={() => handleStepAction(st.step_number, 'completed')}>
                      Complete
                    </Button>
                  )}
                  {st.optional && st.status === 'pending' && (
                    <Button size="sm" variant="ghost" onClick={() => handleStepAction(st.step_number, 'skipped')}>
                      Skip
                    </Button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* 3. Plain-English Dataset Summary & Suggested Copilot Questions */}
      {tab === 'summary' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <div className="lg:col-span-2 p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-3">
            <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">Plain-English Dataset Explanation</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
              {[
                ['What is this about?', summary.what_is_it_about],
                ['What does 1 row represent?', summary.one_row_represents],
                ['What does it contain?', summary.what_it_contains],
                ['Time period covered', summary.time_period],
                ['Relationships detected', summary.relationships],
                ['Data quality check', summary.data_quality_issues],
                ['Supported decisions', summary.supported_decisions],
                ['What cannot be determined', summary.cannot_be_determined],
              ].map(([k, v]) => (
                <div key={String(k)} className="p-3 rounded-lg bg-slate-50 dark:bg-charcoal-950 border border-slate-100 dark:border-charcoal-800">
                  <p className="text-2xs font-bold text-slate-400 uppercase">{k}</p>
                  <p className="text-xs text-slate-700 dark:text-slate-200 mt-1">{String(v || '—')}</p>
                </div>
              ))}
            </div>

            {discovery.document_analysis && (
              <div className="p-4 rounded-xl border border-amber-200 dark:border-amber-900/40 bg-amber-50/40 dark:bg-amber-950/15 space-y-2">
                <div className="flex items-center gap-2 text-xs font-bold text-slate-900 dark:text-slate-100">
                  <FileText className="w-4 h-4 text-amber-500" />
                  <span>Extracted Document Signals ({discovery.document_analysis.page_count} pages, {discovery.document_analysis.word_count} words)</span>
                </div>
                {discovery.document_analysis.identified_risks?.map((rk: any, idx: number) => (
                  <p key={idx} className="text-2xs text-slate-600 dark:text-slate-300">
                    <strong>Page {rk.page}:</strong> {rk.excerpt}
                  </p>
                ))}
              </div>
            )}
          </div>

          <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-4">
            <div>
              <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">Confirm Business Domain</h3>
              <p className="text-2xs text-slate-400 mt-0.5">Detected: {discovery.domain_analysis.detected_domain} ({Math.round(discovery.domain_analysis.confidence * 100)}%)</p>
              <select
                value={domainOverride || discovery.domain_analysis.detected_domain}
                onChange={(e) => handleDomainCorrection(e.target.value)}
                className="w-full mt-2 px-3 py-1.5 rounded-lg border border-slate-200 dark:border-charcoal-700 bg-slate-50 dark:bg-charcoal-950 text-xs"
              >
                {['retail', 'ecommerce', 'banking', 'finance', 'healthcare', 'human_resources', 'education', 'marketing', 'logistics', 'manufacturing', 'customer_service', 'real_estate', 'general_business', 'unknown'].map((d) => (
                  <option key={d} value={d}>{d.replace('_', ' ')}</option>
                ))}
              </select>
            </div>

            <div className="space-y-2">
              <h4 className="text-xs font-bold text-slate-700 dark:text-slate-200">Dataset-Specific AI Questions</h4>
              {discovery.suggested_questions.map((sq) => (
                <button
                  key={sq}
                  onClick={() => {
                    navigate('/ai-copilot');
                    sendCopilotMessage(sq);
                  }}
                  className="w-full text-left p-2.5 rounded-lg border border-slate-200 dark:border-charcoal-800 hover:border-blue-500 text-xs text-slate-700 dark:text-slate-300"
                >
                  {sq}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* 4. AI-Recommended Charts */}
      {tab === 'charts' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          {discovery.chart_recommendations.map((cr) => {
            const spec = cr.chart_spec;
            const yKey = spec.y_keys?.[0] || 'value';
            return (
              <div key={cr.chart_id} className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-3">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">{cr.title}</h3>
                    <p className="text-2xs text-slate-500">{cr.question_answered}</p>
                  </div>
                  <Button size="sm" variant="outline" leftIcon={<Bookmark className="w-3.5 h-3.5" />} onClick={() => handleSaveChart(cr.title, spec)}>
                    Save Chart
                  </Button>
                </div>

                <div className="h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    {cr.chart_type === 'bar' ? (
                      <BarChart data={spec.data}>
                        <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
                        <XAxis dataKey={spec.x_key} tick={{ fontSize: 10 }} />
                        <YAxis tick={{ fontSize: 10 }} />
                        <Tooltip />
                        <Bar dataKey={yKey} fill="#3b82f6" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    ) : cr.chart_type === 'pie' ? (
                      <PieChart>
                        <Pie data={spec.data} dataKey={yKey} nameKey={spec.x_key} outerRadius={80}>
                          {(spec.data || []).map((_: any, i: number) => (
                            <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                          ))}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    ) : cr.chart_type === 'scatter' ? (
                      <ScatterChart>
                        <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
                        <XAxis dataKey={spec.x_key} name={spec.x_key} tick={{ fontSize: 10 }} />
                        <YAxis dataKey={yKey} name={yKey} tick={{ fontSize: 10 }} />
                        <Tooltip />
                        <Scatter data={spec.data} fill="#8b5cf6" />
                      </ScatterChart>
                    ) : (
                      <LineChart data={spec.data}>
                        <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
                        <XAxis dataKey={spec.x_key} tick={{ fontSize: 10 }} />
                        <YAxis tick={{ fontSize: 10 }} />
                        <Tooltip />
                        <Line type="monotone" dataKey={yKey} stroke="#3b82f6" strokeWidth={2} dot={false} />
                      </LineChart>
                    )}
                  </ResponsiveContainer>
                </div>

                <p className="text-2xs text-slate-400">
                  <strong>Why suitable:</strong> {cr.why_suitable} • <strong>Limitation:</strong> {cr.limitations}
                </p>
              </div>
            );
          })}
          {discovery.chart_recommendations.length === 0 && (
            <div className="p-8 rounded-xl border border-slate-200 dark:border-charcoal-800 text-xs text-slate-400 col-span-2 text-center">
              No tabular chart specifications apply to this unstructured document.
            </div>
          )}
        </div>
      )}

      {/* 5. AI ML Model Advisor */}
      {tab === 'ml' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {discovery.ml_recommendations.map((ml) => (
            <div key={ml.task_family} className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-2.5">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Cpu className="w-4 h-4 text-violet-500" />
                  <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">{ml.task_family}</h3>
                </div>
                <Badge variant={ml.readiness_status === 'Ready to use' ? 'success' : 'warning'} size="sm">
                  {ml.readiness_status}
                </Badge>
              </div>
              <p className="text-xs text-slate-600 dark:text-slate-300">{ml.what_it_does}</p>
              <p className="text-2xs text-slate-500"><strong>Models:</strong> {ml.model_names.join(', ')}</p>
              <p className="text-2xs text-slate-500"><strong>Required features:</strong> {ml.required_features.join(', ')}</p>
              {ml.candidate_target && (
                <p className="text-2xs text-blue-500"><strong>Candidate Target (confirm before training):</strong> {ml.candidate_target}</p>
              )}
              <p className="text-2xs text-amber-600 dark:text-amber-400"><strong>Limitations:</strong> {ml.limitations}</p>
            </div>
          ))}
        </div>
      )}

      {/* 6. Columns & Semantic Roles */}
      {tab === 'columns' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {discovery.semantic_columns.map((col) => (
            <div key={col.column_name} className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-1.5">
              <div className="flex items-center justify-between gap-2">
                <span className="font-mono text-xs font-bold text-slate-900 dark:text-slate-100">{col.column_name}</span>
                <div className="flex items-center gap-1.5">
                  <Badge variant="info" size="sm">{col.semantic_role}</Badge>
                  {col.is_ambiguous && <Badge variant="warning" size="sm">Ambiguous</Badge>}
                </div>
              </div>
              <p className="text-2xs text-slate-500">{col.explanation}</p>
              <p className="text-2xs font-mono text-slate-400">
                Type: {col.dtype} • Uniques: {col.unique_count.toLocaleString()} • Missing: {col.missing_pct}%
              </p>
            </div>
          ))}
        </div>
      )}
    </motion.div>
  );
};
