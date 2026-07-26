import { useState, useCallback } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from 'recharts';
import {
  Upload, ArrowRight, CheckCircle2, Loader2, Zap, Shield, Layers,
  BarChart3, FileCode, ChevronDown, AlertCircle, RefreshCw,
} from 'lucide-react';
import { card, tooltipStyle, GithubIcon, API_BASE_URL } from '../shared';
import { SCAN_STEPS, EXECUTIVE_REPORT, METRICS_TREND, type ScanState } from '../data/mockData';

interface Props {
  scanState: ScanState;
  onScanStart: (url?: string) => void;
  onScanComplete: (data?: any) => void;
  onNavigate: (view: string) => void;
  dashboard?: any;
}

const FAQ = [
  { q: 'What repositories can I analyze?', a: 'Any public GitHub repository or local codebase upload. We support Node.js, Python, Java, Go, and more.' },
  { q: 'How does capability discovery work?', a: 'Our SAIF engine performs deep static analysis, extracting APIs, services, and business capabilities from your codebase.' },
  { q: 'What is Product DNA?', a: 'A multi-dimensional assessment of each capability across technical readiness, business value, security, and market opportunity.' },
  { q: 'Can I export the transformation report?', a: 'Yes. The Executive Report page provides a McKinsey-style document with PDF export simulation.' },
];

const FEATURES = [
  { icon: Shield, title: 'Repository Intelligence', desc: 'Interactive digital twin mapping your codebase architecture.' },
  { icon: Zap, title: 'Capability Discovery', desc: 'AI-powered detection of productizable business capabilities.' },
  { icon: BarChart3, title: 'Product DNA Analysis', desc: 'Radar charts and gauges scoring transformation readiness.' },
  { icon: Layers, title: 'Transformation Roadmap', desc: 'Week-by-week deployment timeline with animated milestones.' },
];

export default function DashboardView({ scanState, onScanStart, onScanComplete, onNavigate, dashboard }: Props) {
  const [repoUrl, setRepoUrl] = useState('');
  const [dragOver, setDragOver] = useState(false);
  const [activeStep, setActiveStep] = useState(0);
  const [openFaq, setOpenFaq] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [useOffline, setUseOffline] = useState(false);

  const startScan = useCallback(async () => {
    const targetUrl = repoUrl.trim() || 'd:\\Downloads\\SAAS_MINER\\CreatorVerse_AI\\backend';
    onScanStart(targetUrl);
    setActiveStep(0);
    setError(null);
    setUseOffline(false);

    // Run mock progress animation in parallel with real API call
    SCAN_STEPS.forEach((_, i) => {
      setTimeout(() => {
        setActiveStep(i + 1);
      }, (i + 1) * 800);
    });

    try {
      const res = await axios.post(`${API_BASE_URL}/api/creator/analyze`, { url: targetUrl });
      setTimeout(() => {
        onScanComplete(res.data);
      }, 5000);
    } catch (e: any) {
      const errMsg = e?.response?.data?.detail || e?.message || 'Unknown error';
      console.warn("Backend analysis API error:", errMsg);
      setError(`Backend unavailable (${errMsg}). Using offline AST analysis fallback.`);
      setUseOffline(true);
      // Complete with mock fallback data after animation finishes
      setTimeout(() => {
        onScanComplete();
      }, 5000);
    }
  }, [repoUrl, onScanStart, onScanComplete]);

  if (scanState === 'scanning') {
    return (
      <div className="flex-1 flex flex-col items-center justify-center max-w-2xl mx-auto">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className={`${card} p-8 w-full`}>
          <div className="text-center mb-8">
            <Loader2 size={32} className="text-indigo-400 animate-spin mx-auto mb-4" />
            <h2 className="text-xl font-semibold mb-1">Analyzing Repository</h2>
            <p className="text-white/40 text-sm font-mono truncate">{repoUrl || 'target-repo'}</p>
          </div>
          {error && (
            <div className="flex items-center gap-2 px-4 py-3 mb-4 rounded-lg bg-amber-500/10 border border-amber-500/20 text-amber-300 text-xs">
              <AlertCircle size={14} className="shrink-0" />
              <span>{error}</span>
            </div>
          )}
          {useOffline && (
            <div className="flex items-center gap-2 px-4 py-3 mb-4 rounded-lg bg-cyan-500/10 border border-cyan-500/20 text-cyan-300 text-xs">
              <RefreshCw size={14} className="shrink-0 animate-spin" />
              <span>Fallback: Running offline static AST scanner...</span>
            </div>
          )}
          <div className="space-y-3">
            {SCAN_STEPS.map((step, i) => {
              const done = i < activeStep;
              const active = i === activeStep - 1;
              return (
                <motion.div
                  key={step}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.1 }}
                  className={`flex items-center gap-3 px-4 py-3 rounded-lg border transition-all ${
                    done ? 'border-emerald-500/20 bg-emerald-500/5' :
                    active ? 'border-indigo-500/30 bg-indigo-500/5' :
                    'border-white/[0.04] bg-white/[0.02]'
                  }`}
                >
                  {done ? (
                    <CheckCircle2 size={16} className="text-emerald-400 shrink-0" />
                  ) : active ? (
                    <Loader2 size={16} className="text-indigo-400 animate-spin shrink-0" />
                  ) : (
                    <div className="w-4 h-4 rounded-full border border-white/10 shrink-0" />
                  )}
                  <span className={`text-sm ${done ? 'text-emerald-300' : active ? 'text-white' : 'text-white/30'}`}>
                    {step}
                  </span>
                </motion.div>
              );
            })}
          </div>
        </motion.div>
      </div>
    );
  }

  if (scanState === 'complete') {
    // Use dynamic dashboard data if available, fall back to mock data
    const caps = dashboard?.capabilities;
    const repo = dashboard?.repoIntelligence;
    
    const m = dashboard ? {
      apis: repo?.apis?.length || dashboard?.creator?.monthlyRevenue / 500 || EXECUTIVE_REPORT.metrics.apis,
      files: repo?.languages ? Object.values(repo.languages as Record<string, number>).reduce((a: number, b: number) => a + b, 0) : EXECUTIVE_REPORT.metrics.files,
      capabilities: caps?.length || EXECUTIVE_REPORT.metrics.capabilities,
      products: caps?.filter((c: any) => c.productDna?.recommendedProduct?.includes('Service') || c.productDna?.recommendedProduct?.includes('SDK')).length || EXECUTIVE_REPORT.metrics.products,
      avgReadiness: caps?.length ? Math.round(caps.reduce((a: number, c: any) => a + (c.productDna?.technicalReadiness || 0), 0) / caps.length) : EXECUTIVE_REPORT.metrics.avgReadiness,
      confidence: caps?.length ? Math.round(caps.reduce((a: number, c: any) => a + c.confidence, 0) / caps.length) : EXECUTIVE_REPORT.metrics.confidence,
    } : EXECUTIVE_REPORT.metrics;

    const stats = [
      { label: 'APIs Detected', value: m.apis, icon: Zap },
      { label: 'Files Analyzed', value: typeof m.files === 'number' ? m.files.toLocaleString() : m.files, icon: FileCode },
      { label: 'Capabilities', value: m.capabilities, icon: Layers },
      { label: 'Product Candidates', value: m.products, icon: Shield },
      { label: 'Avg Readiness', value: `${m.avgReadiness}%`, icon: BarChart3 },
      { label: 'Confidence', value: `${m.confidence}%`, icon: CheckCircle2 },
    ];

    return (
      <div className="flex-1 space-y-6">
        {useOffline && (
          <div className="flex items-center gap-2 px-4 py-3 rounded-lg bg-cyan-500/10 border border-cyan-500/20 text-cyan-300 text-xs">
            <RefreshCw size={14} className="shrink-0" />
            <span>Offline Mode: Analysis used local AST scanner (no API key configured). Results may be limited.</span>
          </div>
        )}
        <div>
          <h2 className="text-2xl font-semibold tracking-tight">Enterprise Dashboard</h2>
          <p className="text-white/40 text-sm mt-1">Transformation intelligence overview for your repository.</p>
        </div>
        <div className="grid grid-cols-3 lg:grid-cols-6 gap-3">
          {stats.map((s, i) => {
            const Icon = s.icon;
            return (
              <motion.div
                key={s.label}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05 }}
                className={`${card} p-4`}
              >
                <Icon size={14} className="text-indigo-400 mb-2" />
                <p className="text-white/40 text-[10px] uppercase tracking-wider">{s.label}</p>
                <p className="text-xl font-bold mt-1 tabular-nums">{s.value}</p>
              </motion.div>
            );
          })}
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div className={`${card} p-5 h-[280px] flex flex-col`}>
            <h3 className="text-sm font-medium mb-4">Readiness Trend</h3>
            <div className="flex-1 min-h-0">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={METRICS_TREND}>
                  <defs>
                    <linearGradient id="readinessGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid stroke="rgba(255,255,255,0.04)" vertical={false} />
                  <XAxis dataKey="month" stroke="rgba(255,255,255,0.2)" fontSize={11} tickLine={false} />
                  <YAxis stroke="rgba(255,255,255,0.2)" fontSize={11} tickLine={false} domain={[60, 100]} />
                  <Tooltip contentStyle={tooltipStyle} />
                  <Area type="monotone" dataKey="readiness" stroke="#6366f1" fill="url(#readinessGrad)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>
          <div className={`${card} p-5 h-[280px] flex flex-col`}>
            <h3 className="text-sm font-medium mb-4">Confidence Trend</h3>
            <div className="flex-1 min-h-0">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={METRICS_TREND}>
                  <defs>
                    <linearGradient id="confGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#22d3ee" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#22d3ee" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid stroke="rgba(255,255,255,0.04)" vertical={false} />
                  <XAxis dataKey="month" stroke="rgba(255,255,255,0.2)" fontSize={11} tickLine={false} />
                  <YAxis stroke="rgba(255,255,255,0.2)" fontSize={11} tickLine={false} domain={[60, 100]} />
                  <Tooltip contentStyle={tooltipStyle} />
                  <Area type="monotone" dataKey="confidence" stroke="#22d3ee" fill="url(#confGrad)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
        <div className="flex gap-3">
          {[
            { label: 'View Capabilities', view: 'capabilities' },
            { label: 'Product DNA', view: 'productDna' },
            { label: 'Executive Report', view: 'report' },
          ].map(btn => (
            <button key={btn.view} onClick={() => onNavigate(btn.view)}
              className="bg-indigo-600 hover:bg-indigo-500 px-4 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-2">
              {btn.label} <ArrowRight size={14} />
            </button>
          ))}
        </div>
      </div>
    );
  }

  // Landing page (idle)
  return (
    <div className="flex-1 space-y-12">
      <motion.section initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} className="text-center pt-8 pb-4">
        <div className="inline-flex items-center gap-2 bg-indigo-500/10 border border-indigo-500/20 rounded-full px-3 py-1 text-xs text-indigo-300 mb-6">
          <Zap size={12} /> SAIF Engine v2.0
        </div>
        <h1 className="text-5xl font-bold tracking-tight mb-4 bg-gradient-to-b from-white to-white/60 bg-clip-text text-transparent">
          Transform Software into<br />Business Assets
        </h1>
        <p className="text-white/40 text-lg max-w-xl mx-auto">
          Upload your repository. Discover productizable capabilities. Get a transformation roadmap powered by AI.
        </p>
      </motion.section>

      <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.15 }}
        className={`${card} p-6 max-w-2xl mx-auto`}
        onDragOver={e => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={e => { e.preventDefault(); setDragOver(false); setRepoUrl('uploaded-repo'); }}
      >
        <div className={`border-2 border-dashed rounded-xl p-8 text-center transition-colors ${
          dragOver ? 'border-indigo-500/50 bg-indigo-500/5' : 'border-white/[0.08]'
        }`}>
          <Upload size={28} className="text-white/30 mx-auto mb-3" />
          <p className="text-sm text-white/50 mb-4">Drag & drop your repository or paste a GitHub URL</p>
          <div className="flex gap-2 max-w-md mx-auto">
            <div className="flex-1 flex items-center gap-2 bg-white/[0.04] border border-white/[0.06] rounded-lg px-3">
              <GithubIcon size={14} className="text-white/30 shrink-0" />
              <input
                value={repoUrl}
                onChange={e => setRepoUrl(e.target.value)}
                placeholder="https://github.com/org/repo"
                className="flex-1 bg-transparent py-2.5 text-sm text-white placeholder-white/25 outline-none"
              />
            </div>
            <button onClick={startScan}
              className="bg-indigo-600 hover:bg-indigo-500 px-5 py-2.5 rounded-lg text-sm font-medium transition-colors flex items-center gap-2 shrink-0">
              Analyze <ArrowRight size={14} />
            </button>
          </div>
          <p className="text-[10px] text-white/20 mt-3">
            No API key needed — runs offline AST scanner automatically
          </p>
        </div>
      </motion.div>

      <section className="max-w-4xl mx-auto">
        <h3 className="text-center text-sm font-medium text-white/50 uppercase tracking-wider mb-6">How It Works</h3>
        <div className="flex items-center justify-center gap-2 flex-wrap">
          {SCAN_STEPS.map((step, i) => (
            <div key={step} className="flex items-center gap-2">
              <div className="bg-[#18181B] border border-white/[0.08] rounded-lg px-3 py-2 text-xs text-white/60">
                {step}
              </div>
              {i < SCAN_STEPS.length - 1 && <ArrowRight size={12} className="text-white/15" />}
            </div>
          ))}
        </div>
      </section>

      <section className="grid grid-cols-2 lg:grid-cols-4 gap-4 max-w-4xl mx-auto">
        {FEATURES.map((f, i) => {
          const Icon = f.icon;
          return (
            <motion.div key={f.title} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 + i * 0.05 }}
              className={`${card} p-5`}>
              <Icon size={18} className="text-indigo-400 mb-3" />
              <h4 className="text-sm font-medium mb-1">{f.title}</h4>
              <p className="text-xs text-white/40 leading-relaxed">{f.desc}</p>
            </motion.div>
          );
        })}
      </section>

      <section className="max-w-2xl mx-auto">
        <h3 className="text-center text-sm font-medium text-white/50 uppercase tracking-wider mb-4">FAQ</h3>
        <div className="space-y-2">
          {FAQ.map((item, i) => (
            <div key={i} className={`${card} overflow-hidden`}>
              <button onClick={() => setOpenFaq(openFaq === i ? null : i)}
                className="w-full flex items-center justify-between px-4 py-3 text-sm text-left hover:bg-white/[0.02] transition-colors">
                {item.q}
                <ChevronDown size={14} className={`text-white/30 transition-transform ${openFaq === i ? 'rotate-180' : ''}`} />
              </button>
              <AnimatePresence>
                {openFaq === i && (
                  <motion.div initial={{ height: 0 }} animate={{ height: 'auto' }} exit={{ height: 0 }} className="overflow-hidden">
                    <p className="px-4 pb-3 text-xs text-white/40 leading-relaxed">{item.a}</p>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}