import React from 'react';
import { motion } from 'motion/react';
import { Mic, Sparkles, Search, FileText, Mail, Calendar, MessageCircle } from 'lucide-react';

const INTENT_LABELS = {
  web_search: { label: 'Web search', color: 'bg-blue-900/50 text-blue-300' },
  doc_qa: { label: 'Doc QA', color: 'bg-purple-900/50 text-purple-300' },
  send_email: { label: 'Email', color: 'bg-green-900/50 text-green-300' },
  book_meeting: { label: 'Meeting', color: 'bg-yellow-900/50 text-yellow-300' },
  general_chat: { label: 'Chat', color: 'bg-slate-800 text-slate-400' },
};

export default function ChatBubble({ role, content, intent, timestamp }) {
  const isUser = role === 'user';
  const time = timestamp ? new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : '';

  return (
    <motion.div
      initial={{ opacity: 0, y: 10, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      className={`flex flex-col ${isUser ? 'items-end' : 'items-start'} w-full mb-6`}
    >
      <div className={`flex items-end gap-2 max-w-[85%] ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
        {/* Avatar/Icon */}
        <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${isUser ? 'bg-slate-800' : 'bg-blue-900'}`}>
          {isUser ? <Mic size={14} className="text-slate-400" /> : <Sparkles size={14} className="text-blue-400" />}
        </div>

        {/* Bubble */}
        <div 
          className={`px-4 py-3 shadow-sm ${
            isUser 
              ? 'bg-[#1e1e1e] text-white rounded-2xl rounded-tr-none border border-white/5' 
              : 'bg-[#0d1f3c] text-blue-100 rounded-2xl rounded-tl-none border border-blue-900/50'
          }`}
        >
          <p className="text-sm leading-relaxed whitespace-pre-wrap">{content}</p>
        </div>
      </div>

      {/* Info Line */}
      <div className={`mt-1 flex items-center gap-2 ${isUser ? 'mr-10' : 'ml-10'}`}>
        <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">{time}</span>
        
        {!isUser && intent && INTENT_LABELS[intent] && (
          <div className={`px-2 py-0.5 rounded-full text-[9px] font-bold uppercase tracking-tighter ${INTENT_LABELS[intent].color}`}>
            {INTENT_LABELS[intent].label}
          </div>
        )}
      </div>
    </motion.div>
  );
}
