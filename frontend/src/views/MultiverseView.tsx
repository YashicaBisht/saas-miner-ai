import { motion } from 'framer-motion';
import { CheckCircle2, XCircle, AlertTriangle, Clock, Target } from 'lucide-react';
import { card } from '../shared';
import { DECISION_SCORECARD } from '../data/mockData';

function ScoreCard({ title, score, verdict, detail, icon: Icon, color }: {
  title: string; score: number; verdict: string; detail: string;
  icon: typeof CheckCircle2; color: string;
}) {
  return (
    <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}
      className={`${card} p-5`}>
      <div className="flex items-center gap-2 mb-3">
        <Icon size={16} className={color} />
        <h3 className="text-sm font-medium">{title}</h3>
      </div>
      <div className="flex items-baseline gap-2 mb-2">
        <span className="text-3xl font-bold tabular-nums">{score}</span>
        <span className="text-white/30 text-sm">/100</span>
        <span className={`ml-auto text-xs font-medium px-2 py-0.5 rounded border ${color.replace('text-', 'text-').replace('-400', '-300')} bg-white/[0.02]`}>
          {verdict}
        </span>
      </div>
      <p className="text-xs text-white/40 leading-relaxed">{detail}</p>
    </motion.div>
  );
}

interface Props {
  dashboard?: any;
}

export default function MultiverseView({ dashboard }: Props) {
  const primaryCap = dashboard?.capabilities?.[0];
  const decisions = primaryCap?.decisions;

  const d = decisions ? {
    canProductize: {
      score: primaryCap.confidence || 87,
      verdict: decisions.canBecomeProduct === 'Yes' ? 'Yes' : 'No',
      detail: decisions.whatIsThis || 'Capable of being decoupled into a standalone component.'
    },
    shouldProductize: {
      score: primaryCap.productScore || 92,
      verdict: decisions.shouldBecomeProduct === 'Yes' ? 'Strong Yes' : 'Review Required',
      detail: decisions.why || 'Extremely high market opportunity and reusability rating.'
    },
    why: decisions.why || DECISION_SCORECARD.why,
    bestFormFactor: decisions.bestProductForm || DECISION_SCORECARD.bestFormFactor,
    risks: decisions.risks?.length ? decisions.risks : DECISION_SCORECARD.risks,
    engineeringEffort: '2-4 weeks',
    timeline: 'Immediate implementation feasible',
  } : DECISION_SCORECARD;
  return (
    <div className="flex-1 flex flex-col gap-6">
      <div>
        <h2 className="text-2xl font-semibold tracking-tight">Decision Panel</h2>
        <p className="text-white/40 text-sm mt-1">Structured business and technical scorecards for productization decisions.</p>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <ScoreCard title="Can it productize?" score={d.canProductize.score} verdict={d.canProductize.verdict}
          detail={d.canProductize.detail} icon={CheckCircle2} color="text-emerald-400" />
        <ScoreCard title="Should it productize?" score={d.shouldProductize.score} verdict={d.shouldProductize.verdict}
          detail={d.shouldProductize.detail} icon={Target} color="text-indigo-400" />
      </div>

      <div className={`${card} p-5`}>
        <h3 className="text-sm font-medium mb-2 flex items-center gap-2">
          <CheckCircle2 size={14} className="text-indigo-400" /> Why?
        </h3>
        <p className="text-sm text-white/60 leading-relaxed">{d.why}</p>
      </div>

      <div className="grid grid-cols-3 gap-4">
        <div className={`${card} p-5`}>
          <p className="text-[10px] text-white/30 uppercase tracking-wider mb-2">Best Form Factor</p>
          <p className="text-sm font-medium text-indigo-300">{d.bestFormFactor}</p>
        </div>
        <div className={`${card} p-5`}>
          <p className="text-[10px] text-white/30 uppercase tracking-wider mb-2">Engineering Effort</p>
          <p className="text-sm font-medium flex items-center gap-2"><Clock size={14} className="text-white/40" />{d.engineeringEffort}</p>
        </div>
        <div className={`${card} p-5`}>
          <p className="text-[10px] text-white/30 uppercase tracking-wider mb-2">Timeline</p>
          <p className="text-sm font-medium">{d.timeline}</p>
        </div>
      </div>

      <div className={`${card} p-5`}>
        <h3 className="text-sm font-medium mb-3 flex items-center gap-2">
          <AlertTriangle size={14} className="text-amber-400" /> Risk Assessment
        </h3>
        <div className="space-y-2">
          {d.risks.map((risk: string, i: number) => (
            <div key={i} className="flex items-center gap-3 text-sm">
              <XCircle size={14} className="text-red-400/60 shrink-0" />
              <span className="text-white/60">{risk}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
