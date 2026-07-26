import { motion } from 'framer-motion';
import { Shield, CreditCard, Package, Bell, BarChart3, Wallet } from 'lucide-react';
import { card } from '../shared';
import { CAPABILITIES } from '../data/mockData';

const iconMap: Record<string, typeof Shield> = {
  shield: Shield, 'credit-card': CreditCard, package: Package,
  bell: Bell, 'bar-chart': BarChart3, wallet: Wallet,
};

const readinessColor: Record<string, string> = {
  Production: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20',
  Staging: 'text-amber-400 bg-amber-500/10 border-amber-500/20',
  Development: 'text-blue-400 bg-blue-500/10 border-blue-500/20',
};

const couplingColor: Record<string, string> = {
  Low: 'text-emerald-400', Medium: 'text-amber-400', High: 'text-red-400',
};

interface Props {
  dashboard?: any;
}

export default function OpportunitiesView({ dashboard }: Props) {
  const capabilitiesList = dashboard?.capabilities?.length
    ? dashboard.capabilities.map((c: any, index: number) => ({
        id: `scanned_${index}`,
        name: c.name,
        confidence: c.confidence,
        evidenceCount: c.evidenceCount || (c.evidence ? c.evidence.length : 1),
        businessValue: c.productDna?.businessValue >= 80 ? 'High' : c.productDna?.businessValue >= 50 ? 'Medium' : 'Low',
        readiness: c.productDna?.technicalReadiness >= 80 ? 'Production' : c.productDna?.technicalReadiness >= 60 ? 'Staging' : 'Development',
        coupling: c.productDna?.extractionEffort <= 40 ? 'Low' : c.productDna?.extractionEffort <= 70 ? 'Medium' : 'High',
        icon: 'shield'
      }))
    : CAPABILITIES;

  return (
    <div className="flex-1 flex flex-col gap-6">
      <div>
        <h2 className="text-2xl font-semibold tracking-tight">Capability Discovery</h2>
        <p className="text-white/40 text-sm mt-1">Productizable capabilities detected in your codebase.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {capabilitiesList.map((cap: any, i: number) => {
          const Icon = iconMap[cap.icon] || Shield;
          const confColor = cap.confidence >= 90 ? 'text-emerald-400' : cap.confidence >= 80 ? 'text-indigo-400' : 'text-amber-400';
          return (
            <motion.div
              key={cap.id}
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.06 }}
              whileHover={{ y: -2, borderColor: 'rgba(255,255,255,0.14)' }}
              className={`${card} p-5 cursor-default`}
            >
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center">
                    <Icon size={18} className="text-indigo-400" />
                  </div>
                  <div>
                    <h3 className="font-medium text-sm">{cap.name}</h3>
                    <p className="text-[10px] text-white/30">{cap.evidenceCount} evidence files</p>
                  </div>
                </div>
                <div className={`text-2xl font-bold tabular-nums ${confColor}`}>{cap.confidence}%</div>
              </div>

              <div className="grid grid-cols-3 gap-2 text-center">
                <div className="bg-white/[0.02] rounded-lg p-2">
                  <p className="text-[10px] text-white/30 uppercase">Business</p>
                  <p className="text-xs font-medium mt-0.5">{cap.businessValue}</p>
                </div>
                <div className="bg-white/[0.02] rounded-lg p-2">
                  <p className="text-[10px] text-white/30 uppercase">Readiness</p>
                  <span className={`text-[10px] font-medium mt-0.5 inline-block px-1.5 py-0.5 rounded border ${readinessColor[cap.readiness]}`}>
                    {cap.readiness}
                  </span>
                </div>
                <div className="bg-white/[0.02] rounded-lg p-2">
                  <p className="text-[10px] text-white/30 uppercase">Coupling</p>
                  <p className={`text-xs font-medium mt-0.5 ${couplingColor[cap.coupling]}`}>{cap.coupling}</p>
                </div>
              </div>

              <div className="mt-3 w-full h-1 bg-white/[0.04] rounded-full overflow-hidden">
                <motion.div
                  className="h-full bg-gradient-to-r from-indigo-500 to-cyan-400 rounded-full"
                  initial={{ width: 0 }}
                  animate={{ width: `${cap.confidence}%` }}
                  transition={{ duration: 0.8, delay: i * 0.06 }}
                />
              </div>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
