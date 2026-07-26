import { motion } from 'framer-motion';
import {
  Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer,
} from 'recharts';
import { Sparkles } from 'lucide-react';
import { card } from '../shared';
import { PRODUCT_DNA_RADAR } from '../data/mockData';
import CircularGauge from '../components/CircularGauge';

interface Props {
  dashboard?: any;
}

export default function BrandOracleView({ dashboard }: Props) {
  const cap = dashboard?.capabilities?.[0];
  const dna = cap?.productDna;

  const radarData = dna ? [
    { dimension: 'Technical Readiness', value: dna.technicalReadiness ?? 88, fullMark: 100 },
    { dimension: 'Business Value', value: dna.businessValue ?? 92, fullMark: 100 },
    { dimension: 'Security', value: dna.security ?? 85, fullMark: 100 },
    { dimension: 'Maintainability', value: dna.maintainability ?? 78, fullMark: 100 },
    { dimension: 'Reusability', value: dna.reusability ?? 91, fullMark: 100 },
    { dimension: 'Scalability', value: dna.scalability ?? 84, fullMark: 100 },
    { dimension: 'Extraction Effort', value: dna.extractionEffort ?? 35, fullMark: 100 },
    { dimension: 'Market Opportunity', value: dna.marketOpportunity ?? 89, fullMark: 100 },
  ] : PRODUCT_DNA_RADAR;

  const titleProduct = dna?.recommendedProduct || (cap ? `${cap.name} Service` : 'Authentication-as-a-Service');
  const avgConfidence = Math.round(radarData.reduce((a, d) => a + d.value, 0) / radarData.length);

  return (
    <div className="flex-1 flex flex-col gap-6">
      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight">Product DNA</h2>
          <p className="text-white/40 text-sm mt-1">Multi-dimensional assessment of transformation readiness.</p>
        </div>
        <motion.span
          initial={{ scale: 0.9, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          className="bg-indigo-500/10 border border-indigo-500/25 text-indigo-300 text-sm px-4 py-2 rounded-lg font-medium flex items-center gap-2"
        >
          <Sparkles size={14} />
          {titleProduct}
        </motion.span>
      </div>

      <div className="grid grid-cols-3 gap-4">
        <div className={`${card} col-span-2 p-6 min-h-[400px] flex flex-col`}>
          <p className="text-xs text-white/40 uppercase tracking-wider mb-2">Capability Radar</p>
          <div className="flex-1 min-h-0">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData} cx="50%" cy="50%" outerRadius="75%">
                <PolarGrid stroke="rgba(255,255,255,0.06)" />
                <PolarAngleAxis dataKey="dimension" tick={{ fill: 'rgba(255,255,255,0.45)', fontSize: 10 }} />
                <PolarRadiusAxis angle={90} domain={[0, 100]} tick={{ fill: 'rgba(255,255,255,0.2)', fontSize: 9 }} />
                <Radar
                  name="Score" dataKey="value"
                  stroke="#6366f1" fill="#6366f1" fillOpacity={0.2}
                  strokeWidth={2} dot={{ fill: '#6366f1', r: 3 }}
                />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className={`${card} p-6 flex flex-col items-center justify-center gap-6`}>
          <CircularGauge value={avgConfidence} label="Overall Confidence" color="#6366f1" size={140} />
          <div className="w-full space-y-3">
            <div>
              <div className="flex justify-between text-xs mb-1">
                <span className="text-white/40">Confidence Level</span>
                <span className="text-emerald-400 font-medium">{avgConfidence}%</span>
              </div>
              <div className="h-1.5 bg-white/[0.04] rounded-full overflow-hidden">
                <motion.div
                  className="h-full bg-gradient-to-r from-indigo-500 to-emerald-400 rounded-full"
                  initial={{ width: 0 }}
                  animate={{ width: `${avgConfidence}%` }}
                  transition={{ duration: 1 }}
                />
              </div>
            </div>
            <p className="text-[10px] text-white/30 leading-relaxed">
              High confidence based on AST evidence files, clean service isolation, and production-grade pattern scoring.
            </p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-4 gap-4">
        {radarData.slice(0, 4).map((d, i) => (
          <motion.div key={d.dimension} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.08 }}
            className={`${card} p-4 flex justify-center`}>
            <CircularGauge
              value={d.value}
              label={d.dimension}
              color={['#6366f1', '#22d3ee', '#10b981', '#a855f7'][i]}
              size={100}
            />
          </motion.div>
        ))}
      </div>
    </div>
  );
}
