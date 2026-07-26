import { motion, AnimatePresence } from 'framer-motion';
import { Bell, X, CheckCircle, Sparkles } from 'lucide-react';

export interface Notification {
  id: string;
  title: string;
  message: string;
  type: 'success' | 'info' | 'opportunity';
  time: string;
}

interface Props {
  open: boolean;
  onClose: () => void;
  notifications: Notification[];
  onDismiss: (id: string) => void;
}

export default function NotificationPanel({ open, onClose, notifications, onDismiss }: Props) {
  return (
    <AnimatePresence>
      {open && (
        <>
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className="fixed inset-0 z-40" onClick={onClose} />
          <motion.div
            initial={{ x: 300, opacity: 0 }} animate={{ x: 0, opacity: 1 }} exit={{ x: 300, opacity: 0 }}
            transition={{ type: 'spring', stiffness: 300, damping: 30 }}
            className="fixed top-16 right-4 w-80 z-50 bg-[#18181B] border border-white/[0.08] rounded-xl shadow-2xl overflow-hidden"
          >
            <div className="flex items-center justify-between px-4 py-3 border-b border-white/[0.06]">
              <div className="flex items-center gap-2">
                <Bell size={14} className="text-white/50" />
                <span className="text-sm font-medium">Notifications</span>
              </div>
              <button onClick={onClose} className="text-white/30 hover:text-white/60 transition-colors">
                <X size={14} />
              </button>
            </div>
            <div className="max-h-80 overflow-y-auto">
              {notifications.length === 0 ? (
                <p className="text-white/30 text-sm text-center py-8">No notifications</p>
              ) : (
                notifications.map(n => (
                  <div key={n.id} className="px-4 py-3 border-b border-white/[0.04] hover:bg-white/[0.02] transition-colors group">
                    <div className="flex items-start gap-3">
                      {n.type === 'success' ? (
                        <CheckCircle size={14} className="text-emerald-400 mt-0.5 shrink-0" />
                      ) : (
                        <Sparkles size={14} className="text-indigo-400 mt-0.5 shrink-0" />
                      )}
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-white/90">{n.title}</p>
                        <p className="text-xs text-white/40 mt-0.5">{n.message}</p>
                        <p className="text-[10px] text-white/25 mt-1">{n.time}</p>
                      </div>
                      <button onClick={() => onDismiss(n.id)}
                        className="opacity-0 group-hover:opacity-100 text-white/20 hover:text-white/50 transition-all">
                        <X size={12} />
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}
