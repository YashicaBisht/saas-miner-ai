import { motion } from 'framer-motion';
import { Activity, Wifi, Cpu } from 'lucide-react';

interface Props {
  engineHealth: number;
  connected: boolean;
  repoName?: string;
}

export default function StatusBar({ engineHealth, connected, repoName }: Props) {
  return (
    <motion.div
      initial={{ y: 20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      className="fixed bottom-4 left-1/2 -translate-x-1/2 z-40 flex items-center gap-4 bg-[#18181B]/95 backdrop-blur-md border border-white/[0.08] rounded-full px-5 py-2 shadow-lg"
    >
      <div className="flex items-center gap-2 text-xs">
        <Cpu size={12} className="text-indigo-400" />
        <span className="text-white/50">Engine</span>
        <span className={`font-medium ${engineHealth >= 80 ? 'text-emerald-400' : 'text-amber-400'}`}>
          {engineHealth}%
        </span>
      </div>
      <div className="w-px h-3 bg-white/10" />
      <div className="flex items-center gap-2 text-xs">
        <Wifi size={12} className={connected ? 'text-emerald-400' : 'text-red-400'} />
        <span className="text-white/50">{connected ? 'Connected' : 'Offline'}</span>
      </div>
      {repoName && (
        <>
          <div className="w-px h-3 bg-white/10" />
          <div className="flex items-center gap-2 text-xs">
            <Activity size={12} className="text-indigo-400" />
            <span className="text-white/70 font-mono truncate max-w-[160px]">{repoName}</span>
          </div>
        </>
      )}
    </motion.div>
  );
}
