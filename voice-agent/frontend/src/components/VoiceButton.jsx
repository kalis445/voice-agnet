import React from 'react';
import { Mic, Square, Loader2, Volume2 } from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';

export default function VoiceButton({ 
  isRecording, 
  isTranscribing, 
  isPlaying, 
  startRecording, 
  stopRecording 
}) {
  return (
    <div className="relative group">
      {/* Pulse Ring for Recording */}
      <AnimatePresence>
        {isRecording && (
          <div className="absolute inset-0 rounded-full bg-red-500 animate-pulse-ring" />
        )}
      </AnimatePresence>

      <motion.button
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        onClick={isRecording ? stopRecording : startRecording}
        disabled={isTranscribing || isPlaying}
        className={`relative z-10 w-20 h-20 rounded-full flex items-center justify-center transition-all duration-300 shadow-2xl border ${
          isRecording 
            ? 'bg-red-500 border-red-400' 
            : isTranscribing
            ? 'bg-[#1a1a1a] border-blue-500/50 cursor-wait'
            : isPlaying
            ? 'bg-green-500 border-green-400 animate-speaking-glow'
            : 'bg-[#2a2a2a] border-white/5 hover:border-white/20'
        }`}
      >
        <AnimatePresence mode="wait">
          {isTranscribing ? (
            <motion.div
              key="loader"
              initial={{ opacity: 0, scale: 0.5 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.5 }}
            >
              <Loader2 className="animate-spin text-blue-500" size={32} />
            </motion.div>
          ) : isPlaying ? (
            <motion.div
              key="speaker"
              initial={{ scale: 0.5, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.5, opacity: 0 }}
            >
              <Volume2 className="text-white" size={32} />
            </motion.div>
          ) : isRecording ? (
            <motion.div
              key="stop"
              initial={{ scale: 0.5, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.5, opacity: 0 }}
            >
              <Square fill="white" className="text-white" size={28} />
            </motion.div>
          ) : (
            <motion.div
              key="mic"
              initial={{ scale: 0.5, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.5, opacity: 0 }}
            >
              <Mic className="text-white" size={32} />
            </motion.div>
          )}
        </AnimatePresence>
      
        {/* Spinner Ring for Transcribing */}
        {isTranscribing && (
          <div className="absolute inset-0 border-2 border-transparent border-t-blue-500 rounded-full animate-spin" />
        )}
      </motion.button>

      {/* State Text Label */}
      <div className="absolute -bottom-10 left-1/2 -translate-x-1/2 whitespace-nowrap">
         <span className={`text-[10px] font-bold uppercase tracking-[0.2em] transition-colors duration-300 ${
           isRecording ? 'text-red-500' : isTranscribing ? 'text-blue-500' : isPlaying ? 'text-green-500' : 'text-slate-500'
         }`}>
           {isRecording ? 'Listening' : isTranscribing ? 'Thinking' : isPlaying ? 'Speaking' : 'Tap to speak'}
         </span>
      </div>
    </div>
  );
}
