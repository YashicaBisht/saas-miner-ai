import { motion, AnimatePresence } from 'framer-motion';
import { Search, Command, ArrowRight } from 'lucide-react';

export interface CommandItem {
  id: string;
  label: string;
  group: string;
  action: () => void;
}

interface Props {
  open: boolean;
  onClose: () => void;
  items: CommandItem[];
  query: string;
  onQueryChange: (q: string) => void;
}

export default function CommandPalette({ open, onClose, items, query, onQueryChange }: Props) {
  const filtered = items.filter(i =>
    i.label.toLowerCase().includes(query.toLowerCase()) ||
    i.group.toLowerCase().includes(query.toLowerCase())
  );

  return (
    <AnimatePresence>
      {open && (
        <>
          <motion.div
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50"
            onClick={onClose}
          />
          <motion.div
            initial={{ opacity: 0, scale: 0.96, y: -20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.96, y: -20 }}
            transition={{ duration: 0.15 }}
            className="fixed top-[20%] left-1/2 -translate-x-1/2 w-full max-w-lg z-50"
          >
            <div className="bg-[#18181B] border border-white/10 rounded-xl shadow-2xl overflow-hidden">
              <div className="flex items-center gap-3 px-4 py-3 border-b border-white/[0.06]">
                <Search size={16} className="text-white/40 shrink-0" />
                <input
                  autoFocus
                  value={query}
                  onChange={e => onQueryChange(e.target.value)}
                  placeholder="Search capabilities, trigger analysis, switch views..."
                  className="flex-1 bg-transparent text-sm text-white placeholder-white/30 outline-none"
                />
                <kbd className="hidden sm:flex items-center gap-0.5 text-[10px] text-white/30 bg-white/5 px-1.5 py-0.5 rounded border border-white/10">
                  <Command size={10} />K
                </kbd>
              </div>
              <div className="max-h-72 overflow-y-auto py-2">
                {filtered.length === 0 ? (
                  <p className="text-white/30 text-sm text-center py-6">No results found</p>
                ) : (
                  filtered.map(item => (
                    <button
                      key={item.id}
                      onClick={() => { item.action(); onClose(); }}
                      className="w-full flex items-center justify-between px-4 py-2.5 text-sm hover:bg-white/[0.04] transition-colors text-left"
                    >
                      <div>
                        <span className="text-white/90">{item.label}</span>
                        <span className="text-white/30 text-xs ml-2">{item.group}</span>
                      </div>
                      <ArrowRight size={14} className="text-white/20" />
                    </button>
                  ))
                )}
              </div>
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}
