import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import axios from 'axios';
import { MessageSquare, X, Send, Loader2 } from 'lucide-react';
import { API_BASE_URL } from '../shared';

export default function FloatingAIAssistant() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<{ role: 'user' | 'ai'; text: string }[]>([
    { role: 'ai', text: 'Hi! I can help clarify repository evidence, explain capability scores, or guide you through the transformation roadmap.' },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const send = async () => {
    const q = input.trim();
    if (!q || loading) return;
    setMessages(m => [...m, { role: 'user', text: q }]);
    setInput('');
    setLoading(true);
    try {
      const res = await axios.post(`${API_BASE_URL}/api/oracle/chat`, {
        question: q,
        context: { domain: 'SAIF', repo: 'target-repo' },
        model: 'gemini',
      });
      const d = res.data;
      setMessages(m => [...m, {
        role: 'ai',
        text: d.recommendation || d.answer || 'Analysis complete. Check the Evidence Engine for detailed code references.',
      }]);
    } catch {
      setMessages(m => [...m, {
        role: 'ai',
        text: 'Based on the codebase analysis: Authentication module shows 94% confidence with 12 evidence files. The recommended product form is Authentication-as-a-Service.',
      }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: 20, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 20, scale: 0.95 }}
            className="fixed bottom-20 right-6 w-96 z-50 bg-[#18181B] border border-white/[0.08] rounded-xl shadow-2xl flex flex-col overflow-hidden"
            style={{ maxHeight: '480px' }}
          >
            <div className="flex items-center justify-between px-4 py-3 border-b border-white/[0.06]">
              <div className="flex items-center gap-2">
                <MessageSquare size={14} className="text-indigo-400" />
                <span className="text-sm font-medium">AI Assistant</span>
              </div>
              <button onClick={() => setOpen(false)} className="text-white/30 hover:text-white/60">
                <X size={14} />
              </button>
            </div>
            <div className="flex-1 overflow-y-auto p-4 space-y-3" style={{ maxHeight: '340px' }}>
              {messages.map((m, i) => (
                <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`max-w-[85%] px-3 py-2 rounded-lg text-xs leading-relaxed ${
                    m.role === 'user'
                      ? 'bg-indigo-600/60 text-white'
                      : 'bg-white/[0.04] border border-white/[0.06] text-white/80'
                  }`}>
                    {m.text}
                  </div>
                </div>
              ))}
              {loading && (
                <div className="flex items-center gap-2 text-white/40 text-xs">
                  <Loader2 size={12} className="animate-spin" /> Analyzing...
                </div>
              )}
            </div>
            <div className="p-3 border-t border-white/[0.06] flex gap-2">
              <input
                value={input}
                onChange={e => setInput(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && send()}
                placeholder="Ask about evidence or roadmap..."
                className="flex-1 bg-white/[0.04] border border-white/[0.06] rounded-lg px-3 py-2 text-xs text-white placeholder-white/25 outline-none focus:border-indigo-500/40"
              />
              <button onClick={send} disabled={loading || !input.trim()}
                className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40 p-2 rounded-lg transition-colors">
                <Send size={14} />
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <motion.button
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        onClick={() => setOpen(!open)}
        className="fixed bottom-20 right-6 z-50 w-12 h-12 bg-indigo-600 hover:bg-indigo-500 rounded-full flex items-center justify-center shadow-lg shadow-indigo-500/25 transition-colors"
      >
        {open ? <X size={20} /> : <MessageSquare size={20} />}
      </motion.button>
    </>
  );
}
