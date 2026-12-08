import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  BarChart,
  Bar,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';
import {
  Send,
  Sparkles,
  Plus,
  Trash2,
  Database,
  Code,
  Copy,
  Check,
  ThumbsUp,
  ThumbsDown,
  MessageSquare,
  ChevronDown,
  ChevronUp,
} from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { PageHelpButton } from '@/components/onboarding/PageHelpButton';
import {
  aiService,
  type ChartSpecification,
} from '@/services/aiService';
import { useWorkspace, type ChatTurn } from '@/context/WorkspaceContext';

const SUGGESTED_QUESTIONS = [
  'Why did our sales decrease last month, and what will happen next month?',
  'Which five product categories generated the highest revenue?',
  'What is the predicted revenue for the next 30 days?',
  'Which regions have the highest late deliveries?',
  'Compare monthly sales across the warehouse history.',
];

const DynamicAIChart: React.FC<{ spec: ChartSpecification }> = ({ spec }) => {
  if (!spec || !spec.data || spec.data.length === 0) return null;
  const colors = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b'];

  return (
    <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-slate-50/60 dark:bg-charcoal-950/60 space-y-2">
      <div className="flex items-center justify-between">
        <h4 className="text-xs font-bold text-slate-800 dark:text-slate-200">{spec.title}</h4>
        <Badge variant="default" size="sm">{spec.chart_type.toUpperCase()}</Badge>
      </div>
      <div className="h-60 w-full">
        <ResponsiveContainer width="100%" height="100%">
          {spec.chart_type === 'bar' ? (
            <BarChart data={spec.data}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
              <XAxis dataKey={spec.x_key} tick={{ fontSize: 10 }} />
              <YAxis tick={{ fontSize: 10 }} />
              <Tooltip />
              <Legend />
              {spec.y_keys.map((k, i) => (
                <Bar key={k} dataKey={k} fill={colors[i % colors.length]} radius={[4, 4, 0, 0]} />
              ))}
            </BarChart>
          ) : spec.chart_type === 'area' ? (
            <AreaChart data={spec.data}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
              <XAxis dataKey={spec.x_key} tick={{ fontSize: 10 }} />
              <YAxis tick={{ fontSize: 10 }} />
              <Tooltip />
              {spec.y_keys.map((k, i) => (
                <Area key={k} type="monotone" dataKey={k} stroke={colors[i % colors.length]} fill={colors[i % colors.length]} fillOpacity={0.2} />
              ))}
            </AreaChart>
          ) : (
            <LineChart data={spec.data}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
              <XAxis dataKey={spec.x_key} tick={{ fontSize: 10 }} minTickGap={20} />
              <YAxis tick={{ fontSize: 10 }} />
              <Tooltip />
              <Legend />
              {spec.y_keys.map((k, i) => (
                <Line
                  key={k}
                  type="monotone"
                  dataKey={k}
                  stroke={colors[i % colors.length]}
                  strokeWidth={2}
                  strokeDasharray={k === 'predicted' ? '5 4' : undefined}
                  dot={false}
                  connectNulls={false}
                />
              ))}
            </LineChart>
          )}
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export const AICopilotPage: React.FC = () => {
  const {
    conversations,
    activeConvId,
    turns,
    copilotInput: input,
    setCopilotInput: setInput,
    isStreaming,
    liveSteps,
    copilotError: error,
    loadConversations,
    selectConversation: handleSelectConversation,
    startNewConversation,
    deleteConversation,
    sendCopilotMessage: handleSend,
  } = useWorkspace();

  const [expandedSql, setExpandedSql] = useState<Record<string, boolean>>({});
  const [copiedId, setCopiedId] = useState<string | null>(null);

  useEffect(() => {
    loadConversations();
  }, []);

  const handleDeleteConversation = async (convId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    await deleteConversation(convId);
  };

  const handleCopy = (turn: ChatTurn) => {
    const text = turn.structured
      ? `${turn.content}\n\nSources: ${turn.structured.data_sources.join(', ')}\nSQL: ${turn.structured.validated_sql || 'N/A'}`
      : turn.content;
    navigator.clipboard.writeText(text);
    setCopiedId(turn.id);
    setTimeout(() => setCopiedId(null), 1500);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="grid grid-cols-1 lg:grid-cols-12 gap-5 min-h-[calc(100vh-8rem)]"
    >
      {/* Left Conversation History Sidebar */}
      <div className="lg:col-span-3 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 p-4 flex flex-col gap-3">
        <Button
          size="sm"
          variant="primary"
          leftIcon={<Plus className="w-3.5 h-3.5" />}
          onClick={startNewConversation}
        >
          New Analysis Session
        </Button>

        <div className="text-2xs font-bold uppercase tracking-wider text-slate-400 pt-1">
          Saved Sessions
        </div>

        <div className="flex-1 overflow-y-auto space-y-1.5 max-h-[540px]">
          {conversations.map((c) => (
            <div
              key={c.conversation_id}
              onClick={() => handleSelectConversation(c.conversation_id)}
              className={`p-2.5 rounded-lg border text-xs cursor-pointer flex items-center justify-between gap-2 transition-colors ${
                activeConvId === c.conversation_id
                  ? 'border-blue-500 bg-blue-50/50 dark:bg-blue-950/30 text-blue-700 dark:text-blue-300'
                  : 'border-slate-100 dark:border-charcoal-800 hover:border-slate-300 text-slate-700 dark:text-slate-300'
              }`}
            >
              <div className="min-w-0 flex items-center gap-2">
                <MessageSquare className="w-3.5 h-3.5 shrink-0 opacity-60" />
                <span className="truncate font-medium">{c.title}</span>
              </div>
              <button
                onClick={(e) => handleDeleteConversation(c.conversation_id, e)}
                className="text-slate-400 hover:text-rose-500 p-0.5"
                title="Delete session"
              >
                <Trash2 className="w-3.5 h-3.5" />
              </button>
            </div>
          ))}
          {conversations.length === 0 && (
            <p className="text-2xs text-slate-400 py-4 text-center">No prior sessions yet.</p>
          )}
        </div>
      </div>

      {/* Main Copilot Chat Pane */}
      <div className="lg:col-span-9 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 flex flex-col overflow-hidden">
        <div className="px-5 py-3.5 border-b border-slate-200 dark:border-charcoal-800 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-violet-500" />
            <h2 className="text-sm font-bold text-slate-900 dark:text-slate-100">
              InsightIQ Agentic AI Business Copilot
            </h2>
            <Badge variant="violet" size="sm">LangGraph + FAISS RAG + SQLGlot</Badge>
          </div>
          <PageHelpButton pageId="ai-copilot" />
        </div>

        <div className="flex-1 overflow-y-auto p-5 space-y-5 max-h-[600px]">
          {turns.length === 0 && (
            <div className="py-8 space-y-5 text-center max-w-2xl mx-auto">
              <Sparkles className="w-8 h-8 text-violet-500 mx-auto" />
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-slate-100">
                  Ask Anything About Your Warehouse KPIs, Forecasts, or Anomalies
                </h3>
                <p className="text-xs text-slate-500 mt-1">
                  Every answer is grounded in validated read-only SQL queries, FAISS schema documentation, and trained ML models.
                </p>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-left">
                {SUGGESTED_QUESTIONS.map((q) => (
                  <button
                    key={q}
                    onClick={() => handleSend(q)}
                    className="p-3 rounded-lg border border-slate-200 dark:border-charcoal-800 hover:border-blue-500 text-xs text-slate-700 dark:text-slate-300 transition-colors"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}

          {turns.map((turn) => (
            <div key={turn.id} className={`flex ${turn.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              {turn.role === 'user' ? (
                <div className="max-w-xl px-4 py-2.5 rounded-2xl bg-blue-600 text-white text-xs font-medium shadow-sm">
                  {turn.content}
                </div>
              ) : (
                <div className="w-full space-y-3 p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-slate-50/40 dark:bg-charcoal-950/40">
                  {/* Concise execution steps */}
                  {turn.steps && turn.steps.length > 0 && (
                    <div className="flex flex-wrap gap-1.5">
                      {turn.steps.map((s, idx) => (
                        <span key={idx} className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-violet-100 dark:bg-violet-950/40 text-violet-700 dark:text-violet-300">
                          ✓ {s}
                        </span>
                      ))}
                    </div>
                  )}

                  <p className="text-xs text-slate-800 dark:text-slate-200 leading-relaxed whitespace-pre-line">
                    {turn.content}
                  </p>

                  {/* Supporting Metrics Grid */}
                  {turn.structured?.supporting_metrics && turn.structured.supporting_metrics.length > 0 && (
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
                      {turn.structured.supporting_metrics.map((m, i) => (
                        <div key={i} className="p-3 rounded-lg border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900">
                          <span className="text-2xs text-slate-400">{m.label}</span>
                          <div className="flex items-baseline justify-between mt-0.5">
                            <span className="text-sm font-bold text-slate-900 dark:text-slate-100">{m.value}</span>
                            {m.delta && (
                              <span className={`text-2xs font-mono font-semibold ${m.delta.startsWith('-') ? 'text-rose-500' : 'text-emerald-500'}`}>
                                {m.delta}
                              </span>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}

                  {/* Dynamic Validated Chart */}
                  {turn.structured?.chart_specification && (
                    <DynamicAIChart spec={turn.structured.chart_specification} />
                  )}

                  {/* Recommendations */}
                  {turn.structured?.recommendations && turn.structured.recommendations.length > 0 && (
                    <div className="space-y-1.5">
                      <span className="text-2xs font-bold uppercase tracking-wider text-slate-500">
                        Recommended Actions
                      </span>
                      {turn.structured.recommendations.map((rec) => (
                        <div key={rec.recommendation_id} className="p-2.5 rounded-lg border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 text-xs flex items-start justify-between gap-3">
                          <div>
                            <p className="font-semibold text-slate-800 dark:text-slate-200">{rec.recommended_action}</p>
                            <p className="text-2xs text-slate-400 mt-0.5">{rec.uncertainty_limitation}</p>
                          </div>
                          <Badge variant={rec.priority === 'High' || rec.priority === 'Urgent' ? 'warning' : 'info'} size="sm">
                            {rec.priority}
                          </Badge>
                        </div>
                      ))}
                    </div>
                  )}

                  {/* Validated SQL & Sources Footer */}
                  <div className="pt-2 border-t border-slate-200 dark:border-charcoal-800 flex flex-wrap items-center justify-between gap-2 text-2xs text-slate-400">
                    <div className="flex items-center gap-2 flex-wrap">
                      <Database className="w-3 h-3" />
                      <span>Evidence: {turn.structured?.data_sources.join(' • ') || 'Verified Tools'}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      {turn.structured?.validated_sql && (
                        <button
                          onClick={() => setExpandedSql((p) => ({ ...p, [turn.id]: !p[turn.id] }))}
                          className="flex items-center gap-1 text-blue-500 hover:underline"
                        >
                          <Code className="w-3 h-3" />
                          {expandedSql[turn.id] ? 'Hide SQL' : 'View SQL'}
                          {expandedSql[turn.id] ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                        </button>
                      )}
                      <button onClick={() => handleCopy(turn)} className="hover:text-slate-600 flex items-center gap-1">
                        {copiedId === turn.id ? <Check className="w-3 h-3 text-emerald-500" /> : <Copy className="w-3 h-3" />}
                        Copy
                      </button>
                      <button
                        onClick={() => aiService.submitFeedback({ conversation_id: activeConvId, message_id: turn.id, rating: 5, is_helpful: true })}
                        className="hover:text-emerald-500"
                        title="Helpful"
                      >
                        <ThumbsUp className="w-3 h-3" />
                      </button>
                      <button
                        onClick={() => aiService.submitFeedback({ conversation_id: activeConvId, message_id: turn.id, rating: 2, is_helpful: false })}
                        className="hover:text-rose-500"
                        title="Needs improvement"
                      >
                        <ThumbsDown className="w-3 h-3" />
                      </button>
                    </div>
                  </div>

                  {expandedSql[turn.id] && turn.structured?.validated_sql && (
                    <pre className="p-3 rounded-lg bg-slate-900 text-slate-100 font-mono text-2xs overflow-x-auto">
                      {turn.structured.validated_sql}
                    </pre>
                  )}

                  {/* Follow-up suggestions */}
                  {turn.structured?.follow_up_questions && turn.structured.follow_up_questions.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {turn.structured.follow_up_questions.map((fq) => (
                        <button
                          key={fq}
                          onClick={() => handleSend(fq)}
                          className="text-2xs px-2.5 py-1 rounded-full border border-slate-200 dark:border-charcoal-700 hover:border-blue-500 text-slate-600 dark:text-slate-300"
                        >
                          {fq}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}

          {isStreaming && (
            <div className="p-3 rounded-lg border border-blue-200 dark:border-blue-900 bg-blue-50/40 dark:bg-blue-950/20 text-xs space-y-1">
              <p className="font-semibold text-blue-600 dark:text-blue-300">Agent workflow executing...</p>
              {liveSteps.map((s, i) => (
                <p key={i} className="text-2xs font-mono text-slate-500">• {s}</p>
              ))}
            </div>
          )}

          {error && (
            <div className="p-3 rounded-lg border border-rose-300 bg-rose-50 dark:bg-rose-950/30 text-xs text-rose-700 dark:text-rose-300">
              {error}
            </div>
          )}
        </div>

        {/* Input Form */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSend();
          }}
          className="p-4 border-t border-slate-200 dark:border-charcoal-800 flex items-center gap-2"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a business intelligence, forecasting, or anomaly investigation question..."
            className="flex-1 px-3.5 py-2 rounded-lg border border-slate-200 dark:border-charcoal-700 bg-slate-50 dark:bg-charcoal-950 text-xs focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <Button type="submit" size="sm" variant="primary" leftIcon={<Send className="w-3.5 h-3.5" />} isLoading={isStreaming}>
            Ask Copilot
          </Button>
        </form>
      </div>
    </motion.div>
  );
};
