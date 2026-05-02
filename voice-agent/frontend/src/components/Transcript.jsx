import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'motion/react';

export default function Transcript({ transcript, isRecording, isTranscribing }) {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    if (isRecording || isTranscribing || transcript) {
      setVisible(true);
    } else {
      const timer = setTimeout(() => setVisible(false), 3000);
      return () => clearTimeout(timer);
    }
  }, [isRecording, isTranscribing, transcript]);

  if (!visible) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, scale: 0.95 }}
      className="flex flex-col items-center gap-3 w-full max-w-md mx-auto mb-4"
    >
      {/* Visual Feedback */}
      <div className="flex items-center gap-1.5 h-6">
        {isRecording && (
          <div className="flex items-center gap-1">
            {[0, 1, 2, 3, 4].map((i) => (
              <div
                key={i}
                className="w-1 bg-red-500 rounded-full animate-wave-bar"
                style={{ animationDelay: `${i * 0.1}s` }}
              />
            ))}
          </div>
        )}
        
        {isTranscribing && (
          <div className="flex items-center gap-1 text-blue-500 font-bold text-xs uppercase tracking-widest">
            <span>Transcribing</span>
            <span className="animate-dot-pulse">.</span>
            <span className="animate-dot-pulse" style={{ animationDelay: '0.2s' }}>.</span>
            <span className="animate-dot-pulse" style={{ animationDelay: '0.4s' }}>.</span>
          </div>
        )}
      </div>

      {/* Transcript Text */}
      <AnimatePresence mode="wait">
        {transcript && (
          <motion.div
            key="transcript"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="text-center"
          >
            <p className="text-slate-400 italic text-sm line-clamp-2 px-4 font-medium">
              "{transcript}"
            </p>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
