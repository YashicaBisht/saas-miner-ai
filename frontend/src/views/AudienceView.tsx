import { useState } from 'react';
import { motion } from 'framer-motion';
import { Database, GitBranch, Settings, Server, FileCode } from 'lucide-react';
import { card } from '../shared';
import { REPO_NODES, REPO_EDGES } from '../data/mockData';

interface Props {
  dashboard?: any;
}

export default function AudienceView({ dashboard }: Props) {
  const [hovered, setHovered] = useState<string | null>(null);
  const active = REPO_NODES.find(n => n.id === hovered);
  const repo = dashboard?.repoIntelligence;

  // Compute dynamic metrics from scanned repo
  const langValues = repo?.languages ? Object.values(repo.languages as Record<string, number>) : [];
  const totalFiles = langValues.length > 0 ? langValues.reduce((a: number, b: number) => a + b, 0) : 1243;
  const totalDeps = repo?.dependencies ? Object.keys(repo.dependencies).length : 47;
  const servicesCount = repo?.services_count ?? 9;
  const ormDriver = repo?.orm || 'SQLAlchemy / SQLite';

  // Build dynamic nodes from scanned folder structure if available
  const folderNodes = repo?.folder_structure?.map((folder: string, idx: number) => ({
    id: `folder_${idx}`,
    label: folder.split('/').pop() || folder,
    x: 15 + (idx % 5) * 18,
    y: 15 + Math.floor(idx / 5) * 20,
    deps: [],
    consumers: [],
    evidence: [],
    productForm: 'Code Module'
  })) || [];

  const graphNodes = folderNodes.length >= 4 ? folderNodes : REPO_NODES;
  const graphEdges = folderNodes.length >= 4 ? [] : REPO_EDGES;

  return (
    <div className="flex-1 flex flex-col gap-6">
      <div>
        <h2 className="text-2xl font-semibold tracking-tight">Repository Intelligence</h2>
        <p className="text-white/40 text-sm mt-1">Interactive digital twin of your codebase architecture.</p>
      </div>

      <div className="grid grid-cols-4 gap-3">
        {[
          { label: 'Total Files', value: totalFiles.toLocaleString(), icon: FileCode },
          { label: 'Dependencies', value: totalDeps.toString(), icon: GitBranch },
          { label: 'Services', value: servicesCount.toString(), icon: Server },
          { label: 'ORM Driver', value: ormDriver, icon: Database },
        ].map(s => {
          const Icon = s.icon;
          return (
            <div key={s.label} className={`${card} p-4 flex items-center gap-3`}>
              <Icon size={16} className="text-indigo-400" />
              <div>
                <p className="text-[10px] text-white/40 uppercase tracking-wider">{s.label}</p>
                <p className="text-lg font-semibold">{s.value}</p>
              </div>
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-3 gap-4 flex-1 min-h-0">
        <div className={`${card} col-span-2 p-4 relative min-h-[420px]`}>
          <p className="text-xs text-white/40 uppercase tracking-wider mb-3">Repository Digital Twin</p>
          <svg viewBox="0 0 100 100" className="w-full h-full" style={{ minHeight: '360px' }}>
            {graphEdges.map((edge: any, i: number) => {
              const from = graphNodes.find((n: any) => n.id === edge.from);
              const to = graphNodes.find((n: any) => n.id === edge.to);
              if (!from || !to) return null;
              const highlighted = hovered === edge.from || hovered === edge.to;
              return (
                <line key={i}
                  x1={from.x} y1={from.y} x2={to.x} y2={to.y}
                  stroke={highlighted ? '#6366f1' : 'rgba(255,255,255,0.08)'}
                  strokeWidth={highlighted ? 0.6 : 0.3}
                  strokeDasharray={highlighted ? undefined : '1 1'}
                />
              );
            })}
            {graphNodes.map((node: any) => {
              const isHovered = hovered === node.id;
              const isConnected = hovered && graphEdges.some((e: any) =>
                (e.from === hovered && e.to === node.id) || (e.to === hovered && e.from === node.id)
              );
              return (
                <g key={node.id}
                  onMouseEnter={() => setHovered(node.id)}
                  onMouseLeave={() => setHovered(null)}
                  className="cursor-pointer"
                >
                  <motion.circle
                    cx={node.x} cy={node.y} r={isHovered ? 5 : 4}
                    fill={isHovered ? '#6366f1' : isConnected ? '#818cf8' : '#27272A'}
                    stroke={isHovered ? '#818cf8' : 'rgba(255,255,255,0.15)'}
                    strokeWidth={0.4}
                    animate={{ r: isHovered ? 5 : 4 }}
                    transition={{ duration: 0.2 }}
                  />
                  <text x={node.x} y={node.y - 6} textAnchor="middle"
                    fill={isHovered ? '#fff' : 'rgba(255,255,255,0.5)'}
                    fontSize="3.2" fontWeight={isHovered ? '600' : '400'}>
                    {node.label}
                  </text>
                </g>
              );
            })}
          </svg>
        </div>

        <div className="space-y-4">
          <div className={`${card} p-4 flex-1`}>
            <p className="text-xs text-white/40 uppercase tracking-wider mb-3">
              {active ? active.label : 'Select a node'}
            </p>
            {active ? (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-4">
                <div>
                  <p className="text-[10px] text-white/30 uppercase mb-1">Recommended Product</p>
                  <span className="bg-indigo-500/10 border border-indigo-500/20 text-indigo-300 text-xs px-2 py-1 rounded-md">
                    {active.productForm}
                  </span>
                </div>
                <div>
                  <p className="text-[10px] text-white/30 uppercase mb-1">Evidence Files</p>
                  <div className="space-y-1">
                    {active.evidence.map((f: string) => (
                      <p key={f} className="text-xs font-mono text-white/50">{f}</p>
                    ))}
                  </div>
                </div>
                <div>
                  <p className="text-[10px] text-white/30 uppercase mb-1">Dependencies</p>
                  <div className="flex flex-wrap gap-1">
                    {active.deps.map((d: string) => (
                      <span key={d} className="text-[10px] bg-white/[0.04] border border-white/[0.06] px-1.5 py-0.5 rounded">{d}</span>
                    ))}
                  </div>
                </div>
              </motion.div>
            ) : (
              <p className="text-xs text-white/30">Hover over a node to inspect dependencies, evidence, and recommended product form.</p>
            )}
          </div>

          <div className={`${card} p-4`}>
            <div className="flex items-center gap-2 mb-3">
              <Settings size={14} className="text-white/40" />
              <p className="text-xs text-white/40 uppercase tracking-wider">Configurations Detected</p>
            </div>
            <div className="space-y-1.5 text-xs font-mono text-white/50">
              {repo?.configuration?.length ? repo.configuration.map((c: string) => (
                <p key={c}>{c}</p>
              )) : (
                <>
                  <p>docker-compose.yml</p>
                  <p>.env.example (12 vars)</p>
                  <p>prisma/schema.prisma</p>
                  <p>tsconfig.json</p>
                </>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}