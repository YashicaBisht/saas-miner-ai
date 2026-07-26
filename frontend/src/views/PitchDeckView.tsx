import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { CheckCircle2, Circle, Loader2, Download, FileText, Map } from 'lucide-react';
import { card } from '../shared';
import { ROADMAP_WEEKS, EXECUTIVE_REPORT } from '../data/mockData';

type Tab = 'roadmap' | 'report';

interface Props {
  defaultTab?: Tab;
  dashboard?: any;
}

export default function PitchDeckView({ defaultTab = 'roadmap', dashboard }: Props) {
  const [tab, setTab] = useState<Tab>(defaultTab);
  const [downloading, setDownloading] = useState(false);

  useEffect(() => { setTab(defaultTab); }, [defaultTab]);

  const primaryCap = dashboard?.capabilities?.[0];
  const roadmapSteps = primaryCap?.roadmap;

  const weeksList = roadmapSteps?.length
    ? roadmapSteps.map((step: any, idx: number) => ({
        week: idx + 1,
        title: step.title || `Phase ${idx + 1}`,
        tasks: [step.timeline ? `Timeline: ${step.timeline}` : 'Decouple capability architecture', 'Generate API specifications'],
        status: idx === 0 ? ('active' as const) : ('pending' as const)
      }))
    : ROADMAP_WEEKS;

  const simulateDownload = () => {
    setDownloading(true);
    setTimeout(() => setDownloading(false), 2000);
  };

  return (
    <div className="flex-1 flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight">Transformation Roadmap & Report</h2>
          <p className="text-white/40 text-sm mt-1">Deployment timeline and executive transformation document.</p>
        </div>
        <div className="flex bg-[#111111] p-0.5 rounded-lg border border-white/[0.06]">
          {([
            { id: 'roadmap' as Tab, label: 'Roadmap', icon: Map },
            { id: 'report' as Tab, label: 'Executive Report', icon: FileText },
          ]).map(t => {
            const Icon = t.icon;
            return (
              <button key={t.id} onClick={() => setTab(t.id)}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium transition-all ${
                  tab === t.id ? 'bg-indigo-600 text-white' : 'text-white/40 hover:text-white/70'
                }`}>
                <Icon size={12} /> {t.label}
              </button>
            );
          })}
        </div>
      </div>

      <AnimatePresence mode="wait">
        {tab === 'roadmap' ? (
          <motion.div key="roadmap" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
            className="relative pl-8">
            <div className="absolute left-[15px] top-2 bottom-2 w-px bg-white/[0.06]" />
            <div className="space-y-4">
              {weeksList.map((week: any, i: number) => (
                <motion.div
                  key={week.week}
                  initial={{ opacity: 0, x: -12 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.1 }}
                  className={`${card} p-5 relative ml-4`}
                >
                  <div className="absolute -left-[25px] top-6">
                    {week.status === 'complete' ? (
                      <CheckCircle2 size={18} className="text-emerald-400 bg-[#0A0A0A] rounded-full" />
                    ) : week.status === 'active' ? (
                      <Loader2 size={18} className="text-indigo-400 animate-spin bg-[#0A0A0A] rounded-full" />
                    ) : (
                      <Circle size={18} className="text-white/20 bg-[#0A0A0A] rounded-full" />
                    )}
                  </div>
                  <div className="flex items-center gap-3 mb-3">
                    <span className="text-[10px] font-mono text-indigo-400 bg-indigo-500/10 px-2 py-0.5 rounded border border-indigo-500/20">
                      Week {week.week}
                    </span>
                    <h3 className="font-medium text-sm">{week.title}</h3>
                    {week.status === 'active' && (
                      <span className="text-[10px] text-indigo-300 bg-indigo-500/10 px-2 py-0.5 rounded animate-pulse">In Progress</span>
                    )}
                  </div>
                  <ul className="space-y-1.5">
                    {week.tasks.map((task: string) => (
                      <li key={task} className="text-xs text-white/50 flex items-center gap-2">
                        <div className="w-1 h-1 rounded-full bg-white/20" /> {task}
                      </li>
                    ))}
                  </ul>
                </motion.div>
              ))}
            </div>
          </motion.div>
        ) : (
          <motion.div key="report" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
            className={`${card} p-8 max-w-3xl mx-auto w-full`}>
            <div className="border-b border-white/[0.06] pb-6 mb-6">
              <p className="text-[10px] text-white/30 uppercase tracking-[0.2em] mb-2">Confidential — Executive Summary</p>
              <h3 className="text-2xl font-semibold tracking-tight">{EXECUTIVE_REPORT.title}</h3>
              <p className="text-indigo-300 text-sm mt-1">{EXECUTIVE_REPORT.subtitle}</p>
              <p className="text-white/30 text-xs mt-2">{EXECUTIVE_REPORT.date}</p>
            </div>

            <section className="mb-6">
              <h4 className="text-xs font-medium uppercase tracking-wider text-white/40 mb-2">Executive Summary</h4>
              <p className="text-sm text-white/70 leading-relaxed">{EXECUTIVE_REPORT.executiveSummary}</p>
            </section>

            <section className="mb-6">
              <h4 className="text-xs font-medium uppercase tracking-wider text-white/40 mb-3">Key Findings</h4>
              <ol className="space-y-2">
                {EXECUTIVE_REPORT.keyFindings.map((f, i) => (
                  <li key={i} className="text-sm text-white/60 flex gap-3">
                    <span className="text-indigo-400 font-mono text-xs shrink-0">{String(i + 1).padStart(2, '0')}</span>
                    {f}
                  </li>
                ))}
              </ol>
            </section>

            <section className="mb-8">
              <h4 className="text-xs font-medium uppercase tracking-wider text-white/40 mb-3">Recommendations</h4>
              <ul className="space-y-2">
                {EXECUTIVE_REPORT.recommendations.map((r, i) => (
                  <li key={i} className="text-sm text-white/60 flex items-start gap-2">
                    <CheckCircle2 size={14} className="text-emerald-400 mt-0.5 shrink-0" /> {r}
                  </li>
                ))}
              </ul>
            </section>

            <button onClick={simulateDownload} disabled={downloading}
              className="w-full bg-indigo-600 hover:bg-indigo-500 disabled:opacity-60 py-3 rounded-lg text-sm font-medium transition-colors flex items-center justify-center gap-2">
              {downloading ? (
                <><Loader2 size={14} className="animate-spin" /> Generating PDF...</>
              ) : (
                <><Download size={14} /> Download Executive Report (PDF)</>
              )}
            </button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
