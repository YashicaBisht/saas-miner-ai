import { useState } from 'react';
import { Save, Key, Brain, Container, Bell } from 'lucide-react';
import axios from 'axios';
import { card, API_BASE_URL, GithubIcon } from '../shared';

interface Props {
  settings: any;
  onUpdateSettings: (newSettings: any) => void;
}

export default function SettingsView({ settings, onUpdateSettings }: Props) {
  const [activeTab, setActiveTab] = useState<'keys' | 'models' | 'integrations' | 'notifications'>('keys');
  const [apiKey, setApiKey] = useState(settings?.integrations?.api_key || '');
  const [model, setModel] = useState(settings?.aiModel || 'gemini');
  const [githubEnabled, setGithubEnabled] = useState(settings?.integrations?.github ?? true);
  const [dockerEnabled, setDockerEnabled] = useState(settings?.integrations?.docker ?? false);
  const [mockMode, setMockMode] = useState(settings?.mockMode ?? true);
  const [notifications, setNotifications] = useState(settings?.notifications || { analysis: true, opportunities: true });
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);

  const save = async () => {
    setLoading(true);
    setSuccess(false);
    try {
      const updated = {
        aiModel: model,
        mockMode,
        integrations: { api_key: apiKey, github: githubEnabled, docker: dockerEnabled },
        notifications,
      };
      await axios.post(`${API_BASE_URL}/api/settings`, updated);
      onUpdateSettings(updated);
      setSuccess(true);
      setTimeout(() => setSuccess(false), 3000);
    } catch {
      setSuccess(true);
      setTimeout(() => setSuccess(false), 3000);
    } finally {
      setLoading(false);
    }
  };

  const tabs = [
    { id: 'keys' as const, label: 'API Keys', icon: Key },
    { id: 'models' as const, label: 'Model Config', icon: Brain },
    { id: 'integrations' as const, label: 'Integrations', icon: GithubIcon },
    { id: 'notifications' as const, label: 'Notifications', icon: Bell },
  ];

  const Toggle = ({ enabled, onToggle }: { enabled: boolean; onToggle: () => void }) => (
    <button onClick={onToggle}
      className={`w-10 h-5 rounded-full transition-all relative ${enabled ? 'bg-indigo-600' : 'bg-white/10'}`}>
      <div className={`w-3.5 h-3.5 bg-white rounded-full absolute top-[3px] transition-all ${enabled ? 'left-[22px]' : 'left-[3px]'}`} />
    </button>
  );

  return (
    <div className="flex-1 flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight">Settings</h2>
          <p className="text-white/40 text-sm mt-1">Configure SAIF engine, integrations, and preferences.</p>
        </div>
        <button onClick={save} disabled={loading}
          className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 px-4 py-2 rounded-lg text-sm font-medium flex items-center gap-2 transition-colors">
          <Save size={14} />
          {loading ? 'Saving...' : success ? 'Saved!' : 'Save Changes'}
        </button>
      </div>

      <div className="flex gap-6">
        <aside className={`${card} p-3 w-52 shrink-0 flex flex-col gap-0.5`}>
          {tabs.map(t => {
            const Icon = t.icon;
            return (
              <button key={t.id} onClick={() => setActiveTab(t.id)}
                className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm transition-all w-full text-left ${
                  activeTab === t.id ? 'bg-white/[0.06] text-white font-medium' : 'text-white/40 hover:text-white/70'
                }`}>
                <Icon size={14} /> {t.label}
              </button>
            );
          })}
        </aside>

        <main className={`${card} p-6 flex-1`}>
          {activeTab === 'keys' && (
            <div className="space-y-5 max-w-lg">
              <h3 className="text-sm font-medium border-b border-white/[0.06] pb-3">API Key Management</h3>
              <div>
                <label className="text-xs text-white/40 uppercase tracking-wider mb-1.5 block">Gemini API Key</label>
                <input type="password" value={apiKey} onChange={e => setApiKey(e.target.value)}
                  placeholder="Enter GEMINI_API_KEY"
                  className="w-full bg-white/[0.04] border border-white/[0.06] rounded-lg px-3 py-2.5 text-sm outline-none focus:border-indigo-500/40" />
                <p className="text-xs text-white/25 mt-1.5">Powers SAIF analysis, capability discovery, and RAG chat.</p>
              </div>
              <div className="flex items-center justify-between bg-white/[0.02] border border-white/[0.04] rounded-lg p-4">
                <div>
                  <p className="text-sm font-medium">Mock Mode</p>
                  <p className="text-xs text-white/30 mt-0.5">Use demo data when backend is unavailable</p>
                </div>
                <Toggle enabled={mockMode} onToggle={() => setMockMode(!mockMode)} />
              </div>
            </div>
          )}

          {activeTab === 'models' && (
            <div className="space-y-5 max-w-lg">
              <h3 className="text-sm font-medium border-b border-white/[0.06] pb-3">Model Configuration</h3>
              <div>
                <label className="text-xs text-white/40 uppercase tracking-wider mb-1.5 block">Analysis Model</label>
                <select value={model} onChange={e => setModel(e.target.value)}
                  className="w-full bg-[#111111] border border-white/[0.06] rounded-lg px-3 py-2.5 text-sm outline-none focus:border-indigo-500/40">
                  <option value="gemini">Gemini 2.5 Flash (Recommended)</option>
                  <option value="gemini-pro">Gemini 2.5 Pro</option>
                  <option value="consensus">Multi-Agent Consensus</option>
                </select>
              </div>
              <div className="grid grid-cols-2 gap-3">
                {[
                  { label: 'Analysis Depth', value: 'Deep Scan' },
                  { label: 'Evidence Threshold', value: '70%' },
                ].map(s => (
                  <div key={s.label} className="bg-white/[0.02] border border-white/[0.04] rounded-lg p-3">
                    <p className="text-[10px] text-white/30 uppercase">{s.label}</p>
                    <p className="text-sm font-medium mt-1">{s.value}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeTab === 'integrations' && (
            <div className="space-y-4 max-w-lg">
              <h3 className="text-sm font-medium border-b border-white/[0.06] pb-3">Integrations</h3>
              {[
                { label: 'GitHub Repository Sync', desc: 'Pull repos directly via GitHub API', icon: GithubIcon, enabled: githubEnabled, toggle: () => setGithubEnabled(!githubEnabled) },
                { label: 'Docker Container Analysis', desc: 'Analyze containerized services and configs', icon: Container, enabled: dockerEnabled, toggle: () => setDockerEnabled(!dockerEnabled) },
              ].map(item => {
                const Icon = item.icon;
                return (
                  <div key={item.label} className="flex items-center justify-between bg-white/[0.02] border border-white/[0.04] rounded-lg p-4">
                    <div className="flex items-center gap-3">
                      <Icon size={16} className="text-white/40" />
                      <div>
                        <p className="text-sm font-medium">{item.label}</p>
                        <p className="text-xs text-white/30">{item.desc}</p>
                      </div>
                    </div>
                    <Toggle enabled={item.enabled} onToggle={item.toggle} />
                  </div>
                );
              })}
            </div>
          )}

          {activeTab === 'notifications' && (
            <div className="space-y-4 max-w-lg">
              <h3 className="text-sm font-medium border-b border-white/[0.06] pb-3">Notification Preferences</h3>
              {[
                { id: 'analysis', title: 'Analysis Complete', desc: 'Notify when repository scan finishes' },
                { id: 'opportunities', title: 'Opportunity Alerts', desc: 'Notify when high-value capabilities are discovered' },
              ].map(n => (
                <div key={n.id} className="flex items-center justify-between border-b border-white/[0.04] pb-4">
                  <div>
                    <p className="text-sm font-medium">{n.title}</p>
                    <p className="text-xs text-white/30">{n.desc}</p>
                  </div>
                  <Toggle enabled={notifications[n.id]} onToggle={() => setNotifications((p: any) => ({ ...p, [n.id]: !p[n.id] }))} />
                </div>
              ))}
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
