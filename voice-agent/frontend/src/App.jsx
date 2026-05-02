import React, { useEffect, useRef } from 'react';
import { useVoiceRecorder } from './hooks/useVoiceRecorder';
import VoiceButton from './components/VoiceButton';
import ChatBubble from './components/ChatBubble';
import Transcript from './components/Transcript';
import IntentBadge from './components/IntentBadge';
import { AlertCircle } from 'lucide-react';

export default function App() {
  const {
    isRecording,
    isTranscribing,
    isPlaying,
    transcript,
    lastIntent,
    chatHistory,
    error,
    startRecording,
    stopRecording,
  } = useVoiceRecorder();

  const scrollRef = useRef(null);

  // Auto-scroll to bottom
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [chatHistory, isTranscribing, transcript]);

  return (
    <div className="flex flex-col h-screen bg-[#0f0f0f] text-white font-sans overflow-hidden">
      {/* Header */}
      <header className="flex items-center justify-center py-6 border-b border-white/5 bg-[#0f0f0f]/80 backdrop-blur-md z-40">
        <div className="flex items-center gap-2">
          <h1 className="text-lg font-bold tracking-tight uppercase">Voice Agent</h1>
          <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse shadow-[0_0_8px_rgba(34,197,94,0.6)]" />
        </div>
      </header>

      {/* Intent Overlay */}
      <IntentBadge intent={isTranscribing ? 'general_chat' : lastIntent} />

      {/* Chat Area */}
      <main 
        ref={scrollRef}
        className="flex-1 overflow-y-auto px-6 py-8 scroll-smooth"
      >
        <div className="max-w-2xl mx-auto flex flex-col">
          {chatHistory.map((msg, i) => (
            <ChatBubble 
              key={i}
              role={msg.role}
              content={msg.content}
              intent={msg.intent}
              timestamp={msg.timestamp}
            />
          ))}
          
          {/* Spacer for status indicator */}
          <div className="h-20" />
        </div>
      </main>

      {/* Footer Controls */}
      <footer className="relative flex flex-col items-center pb-12 pt-8 bg-gradient-to-t from-[#0f0f0f] via-[#0f0f0f] to-transparent z-40">
        {/* Error Message */}
        {error && (
          <div className="absolute top-0 flex items-center gap-2 text-red-400 bg-red-950/30 border border-red-900/50 px-4 py-2 rounded-full mb-4 animate-fade-slide-in">
            <AlertCircle size={14} />
            <span className="text-xs font-medium">{error}</span>
          </div>
        )}

        <Transcript 
          transcript={transcript}
          isRecording={isRecording}
          isTranscribing={isTranscribing}
        />

        <VoiceButton 
          isRecording={isRecording}
          isTranscribing={isTranscribing}
          isPlaying={isPlaying}
          startRecording={startRecording}
          stopRecording={stopRecording}
        />
      </footer>

      {/* Status Bar */}
      <div className="fixed bottom-0 left-0 w-full flex justify-center py-2 bg-[#0a0a0a] border-t border-white/5">
        <p className="text-[9px] text-slate-600 font-bold uppercase tracking-[0.3em]">
          {isRecording ? 'Capturing audio' : isTranscribing ? 'Processing intent' : isPlaying ? 'Generating response' : 'System ready'}
        </p>
      </div>
    </div>
  );
}
