import { useState, useEffect, useMemo, useCallback } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LayoutDashboard, GitBranch, Lightbulb, Dna, FileSearch, Scale,
  Map, FileText, Settings, Bell, Command, Search, Box,
} from 'lucide-react';
import DashboardView from './views/DashboardView';
import AudienceView from './views/AudienceView';
import OpportunitiesView from './views/OpportunitiesView';
import BrandOracleView from './views/BrandOracleView';
import AnalyticsView from './views/AnalyticsView';
import MultiverseView from './views/MultiverseView';
import PitchDeckView from './views/PitchDeckView';
import SettingsView from './views/SettingsView';
import CommandPalette, { type CommandItem } from './components/CommandPalette';
import StatusBar from './components/StatusBar';
import NotificationPanel, { type Notification } from './components/NotificationPanel';
import FloatingAIAssistant from './components/FloatingAIAssistant';
import type { ScanState } from './data/mockData';

import { API_BASE_URL } from './shared';

type View = 'dashboard' | 'repositories' | 'capabilities' | 'productDna' | 'evidence' | 'decisions' | 'roadmap' | 'report' | 'settings';

const navItems: { id: View; label: string; icon: typeof LayoutDashboard }[] = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'repositories', label: 'Repositories', icon: GitBranch },
  { id: 'capabilities', label: 'Capabilities', icon: Lightbulb },
  { id: 'productDna', label: 'Product DNA', icon: Dna },
  { id: 'evidence', label: 'Evidence', icon: FileSearch },
  { id: 'decisions', label: 'Decisions', icon: Scale },
  { id: 'roadmap', label: 'Roadmap', icon: Map },
  { id: 'report', label: 'Report', icon: FileText },
  { id: 'settings', label: 'Settings', icon: Settings },
];

const INITIAL_NOTIFICATIONS: Notification[] = [
  { id: '1', title: 'Analysis Complete', message: 'Capabilities discovered in repository', type: 'success', time: '2 min ago' },
  { id: '2', title: 'Opportunity Found', message: 'Core capability scores high technical readiness', type: 'opportunity', time: '5 min ago' },
];

export default function App() {
  const [view, setView] = useState<View>('dashboard');
  const [scanState, setScanState] = useState<ScanState>('idle');
  const [repoName, setRepoName] = useState<string | undefined>();
  const [dashboard, setDashboard] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [cmdOpen, setCmdOpen] = useState(false);
  const [cmdQuery, setCmdQuery] = useState('');
  const [notifOpen, setNotifOpen] = useState(false);
  const [notifications, setNotifications] = useState<Notification[]>(INITIAL_NOTIFICATIONS);

  useEffect(() => {
    axios.get(`${API_BASE_URL}/api/dashboard`)
      .then(r => setDashboard(r.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        setCmdOpen(o => !o);
      }
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, []);

  const navigate = useCallback((v: View) => setView(v), []);

  const commandItems: CommandItem[] = useMemo(() => [
    ...navItems.map(n => ({ id: n.id, label: n.label, group: 'Navigation', action: () => navigate(n.id) })),
    { id: 'scan', label: 'Trigger Repository Analysis', group: 'Actions', action: () => { setScanState('scanning'); setRepoName('target-repo'); setView('dashboard'); } },
    { id: 'export', label: 'Export Executive Report', group: 'Actions', action: () => navigate('report') },
    { id: 'auth', label: 'Authentication Capability', group: 'Capabilities', action: () => navigate('capabilities') },
    { id: 'billing', label: 'Billing Capability', group: 'Capabilities', action: () => navigate('capabilities') },
  ], [navigate]);

  const handleScanStart = useCallback((url?: string) => {
    setScanState('scanning');
    setRepoName(url || 'target-repo');
  }, []);

  const handleScanComplete = (data?: any) => {
    setScanState('complete');
    if (data) {
      setDashboard(data);
    }
    setNotifications(prev => [{
      id: Date.now().toString(),
      title: 'Scan Complete',
      message: `${data?.capabilities?.length || 6} capabilities discovered in software asset twin`,
      type: 'success',
      time: 'Just now',
    }, ...prev]);
  };

  const handleUpdateSettings = (newSettings: any) => {
    setDashboard((prev: any) => prev ? { ...prev, settings: newSettings } : prev);
  };

  const content = useMemo(() => {
    if (loading) {
      return (
        <div className="flex-1 flex items-center justify-center">
          <div className="space-y-3 text-center">
            <div className="w-8 h-8 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin mx-auto" />
            <p className="text-white/30 text-sm">Initializing SAIF engine...</p>
          </div>
        </div>
      );
    }
    switch (view) {
      case 'dashboard':
        return (
          <DashboardView
            scanState={scanState}
            onScanStart={handleScanStart}
            onScanComplete={handleScanComplete}
            onNavigate={v => setView(v as View)}
            dashboard={dashboard}
          />
        );
      case 'repositories': return <AudienceView dashboard={dashboard} />;
      case 'capabilities': return <OpportunitiesView dashboard={dashboard} />;
      case 'productDna': return <BrandOracleView dashboard={dashboard} />;
      case 'evidence': return <AnalyticsView dashboard={dashboard} />;
      case 'decisions': return <MultiverseView dashboard={dashboard} />;
      case 'roadmap':
      case 'report':
        return <PitchDeckView defaultTab={view === 'report' ? 'report' : 'roadmap'} dashboard={dashboard} />;
      case 'settings':
        return <SettingsView settings={dashboard?.settings} onUpdateSettings={handleUpdateSettings} />;
      default: return null;
    }
  }, [view, dashboard, loading, scanState]);

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white flex">
      {/* Sidebar */}
      <aside className="w-56 bg-[#111111] border-r border-white/[0.06] flex flex-col shrink-0 fixed inset-y-0 left-0 z-30">
        <div className="px-4 py-5 border-b border-white/[0.06]">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center">
              <Box size={16} />
            </div>
            <div>
              <p className="font-semibold text-sm leading-tight">Project2Product</p>
              <p className="text-[10px] text-white/30">Transform Software into Business Assets</p>
            </div>
          </div>
        </div>

        <nav className="flex-1 px-2 py-3 space-y-0.5 overflow-y-auto">
          {navItems.map(item => {
            const Icon = item.icon;
            const active = view === item.id || (item.id === 'roadmap' && view === 'report');
            return (
              <button key={item.id} onClick={() => navigate(item.id)}
                className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] w-full text-left transition-all ${
                  active
                    ? 'bg-white/[0.06] text-white font-medium'
                    : 'text-white/40 hover:text-white/70 hover:bg-white/[0.03]'
                }`}>
                <Icon size={15} className={active ? 'text-indigo-400' : ''} />
                {item.label}
              </button>
            );
          })}
        </nav>

        <div className="px-3 py-3 border-t border-white/[0.06]">
          <button onClick={() => setCmdOpen(true)}
            className="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-xs text-white/30 bg-white/[0.03] border border-white/[0.06] hover:border-white/[0.1] transition-colors">
            <Search size={12} />
            <span className="flex-1 text-left">Search...</span>
            <kbd className="flex items-center gap-0.5 text-[9px] bg-white/[0.04] px-1 py-0.5 rounded">
              <Command size={8} />K
            </kbd>
          </button>
        </div>
      </aside>

      {/* Main */}
      <div className="flex-1 ml-56 flex flex-col min-h-screen">
        <header className="h-12 border-b border-white/[0.06] bg-[#0A0A0A]/80 backdrop-blur-md flex items-center justify-between px-6 sticky top-0 z-20">
          <p className="text-xs text-white/30 font-mono">
            {navItems.find(n => n.id === view)?.label || 'Dashboard'}
          </p>
          <div className="flex items-center gap-2">
            <button onClick={() => setNotifOpen(true)} className="relative p-2 rounded-lg hover:bg-white/[0.04] transition-colors">
              <Bell size={15} className="text-white/40" />
              {notifications.length > 0 && (
                <span className="absolute top-1.5 right-1.5 w-1.5 h-1.5 bg-indigo-500 rounded-full" />
              )}
            </button>
          </div>
        </header>

        <main className="flex-1 p-6 overflow-y-auto">
          <AnimatePresence mode="wait">
            <motion.div
              key={view}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.15 }}
              className="max-w-6xl mx-auto"
            >
              {content}
            </motion.div>
          </AnimatePresence>
        </main>
      </div>

      <CommandPalette open={cmdOpen} onClose={() => { setCmdOpen(false); setCmdQuery(''); }}
        items={commandItems} query={cmdQuery} onQueryChange={setCmdQuery} />
      <NotificationPanel open={notifOpen} onClose={() => setNotifOpen(false)}
        notifications={notifications} onDismiss={id => setNotifications(n => n.filter(x => x.id !== id))} />
      <StatusBar engineHealth={scanState === 'complete' ? 96 : scanState === 'scanning' ? 72 : 100}
        connected={!loading} repoName={repoName} />
      <FloatingAIAssistant />
    </div>
  );
}
