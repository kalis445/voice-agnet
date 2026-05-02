import React from 'react';
import { motion, AnimatePresence } from 'motion/react';
import { Search, FileText, Mail, Calendar, MessageCircle } from 'lucide-react';

const INTENT_CONFIG = {
  web_search: { label: 'Searching web', icon: Search, color: 'bg-blue-500' },
  doc_qa: { label: 'Reading docs', icon: FileText, color: 'bg-purple-500' },
  send_email: { label: 'Sending email', icon: Mail, color: 'bg-green-500' },
  book_meeting: { label: 'Booking meeting', icon: Calendar, color: 'bg-yellow-500' },
  general_chat: { label: 'Chatting', icon: MessageCircle, color: 'bg-slate-500' },
};

export default function IntentBadge({ intent }) {
  if (!intent || !INTENT_CONFIG[intent]) return null;

  const config = INTENT_CONFIG[intent];
  const Icon = config.icon;

  return (
    <motion.div
      initial={{ y: -50, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      exit={{ y: -50, opacity: 0 }}
      className={`fixed top-20 left-1/2 -translate-x-1/2 z-50 flex items-center gap-2 px-4 py-2 rounded-full shadow-lg border border-white/10 text-white font-medium ${config.color}`}
    >
      <Icon size={18} />
      <span className="text-sm">{config.label}</span>
    </motion.div>
  );
}
