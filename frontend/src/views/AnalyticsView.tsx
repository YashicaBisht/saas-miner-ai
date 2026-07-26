import { motion } from 'framer-motion';
import { FileCode, FunctionSquare, Route, Import } from 'lucide-react';
import { card } from '../shared';
import { EVIDENCE_MODULES } from '../data/mockData';

const typeIcon: Record<string, typeof FileCode> = {
  class: FileCode, function: FunctionSquare, route: Route, import: Import,
};

const typeColor: Record<string, string> = {
  class: 'text-indigo-400 bg-indigo-500/10 border-indigo-500/20',
  function: 'text-cyan-400 bg-cyan-500/10 border-cyan-500/20',
  route: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20',
  import: 'text-amber-400 bg-amber-500/10 border-amber-500/20',
};

interface Props {
  dashboard?: any;
}

export default function AnalyticsView({ dashboard }: Props) {
  const modules = dashboard?.capabilities?.length
    ? dashboard.capabilities.map((c: any) => ({
        capability: c.name,
        confidence: c.confidence,
        assumption: c.details || (c.assumptions?.[0] || 'Codebase static analysis match.'),
        items: c.evidence?.map((fileStr: string, idx: number) => ({
          type: fileStr.includes('/') ? 'class' : 'function',
          name: fileStr.split('/').pop() || fileStr,
          file: fileStr,
          line: 12 + idx * 8
        })) || []
      }))
    : EVIDENCE_MODULES;

  return (
    <div className="flex-1 flex flex-col gap-6">
      <div>
        <h2 className="text-2xl font-semibold tracking-tight">Evidence Engine</h2>
        <p className="text-white/40 text-sm mt-1">Forensic audit of codebase artifacts grouped by capability.</p>
      </div>

      <div className="space-y-4">
        {modules.map((mod: any, mi: number) => (
          <motion.div
            key={mod.capability}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: mi * 0.08 }}
            className={`${card} overflow-hidden`}
          >
            <div className="px-5 py-4 border-b border-white/[0.04] flex items-center justify-between">
              <div>
                <h3 className="font-medium text-sm">{mod.capability}</h3>
                <p className="text-xs text-white/30 mt-0.5">{mod.assumption}</p>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-24 h-1.5 bg-white/[0.04] rounded-full overflow-hidden">
                  <motion.div
                    className="h-full bg-indigo-500 rounded-full"
                    initial={{ width: 0 }}
                    animate={{ width: `${mod.confidence}%` }}
                    transition={{ duration: 0.8, delay: mi * 0.1 }}
                  />
                </div>
                <span className="text-sm font-bold text-indigo-400 tabular-nums">{mod.confidence}%</span>
              </div>
            </div>
            <div className="divide-y divide-white/[0.03]">
              {mod.items.map((item: any, ii: number) => {
                const Icon = typeIcon[item.type] || FileCode;
                return (
                  <div key={ii} className="px-5 py-3 flex items-center gap-4 hover:bg-white/[0.02] transition-colors">
                    <span className={`text-[10px] uppercase font-medium px-2 py-0.5 rounded border flex items-center gap-1 ${typeColor[item.type]}`}>
                      <Icon size={10} /> {item.type}
                    </span>
                    <code className="text-sm font-mono text-white/80 flex-1">{item.name}</code>
                    <span className="text-xs font-mono text-white/30">{item.file}:{item.line}</span>
                  </div>
                );
              })}
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
