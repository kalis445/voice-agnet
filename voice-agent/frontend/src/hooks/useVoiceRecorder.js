import { useState, useRef, useCallback, useEffect } from 'react';

const API_BASE_URL = 'http://localhost:8000';
const HISTORY_KEY = 'voice_agent_history';

export function useVoiceRecorder() {
  const [isRecording, setIsRecording] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [agentResponse, setAgentResponse] = useState('');
  const [lastIntent, setLastIntent] = useState('');
  const [chatHistory, setChatHistory] = useState(() => {
    const saved = localStorage.getItem(HISTORY_KEY);
    return saved ? JSON.parse(saved) : [
      { role: 'assistant', content: 'Hello! I am your voice-powered AI assistant. How can I help you today?', timestamp: new Date().toISOString() }
    ];
  });
  const [error, setError] = useState(null);
  
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);
  const audioRef = useRef(null);

  // Save history to localStorage
  useEffect(() => {
    localStorage.setItem(HISTORY_KEY, JSON.stringify(chatHistory.slice(-20)));
  }, [chatHistory]);

  const startRecording = useCallback(async () => {
    setError(null);
    setTranscript('');
    setAgentResponse('');
    chunksRef.current = [];
    
    if (audioRef.current) {
      audioRef.current.pause();
      setIsPlaying(false);
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const options = { mimeType: 'audio/webm' };
      if (!MediaRecorder.isTypeSupported(options.mimeType)) {
        options.mimeType = 'audio/ogg';
      }

      const mediaRecorder = new MediaRecorder(stream, options);
      mediaRecorderRef.current = mediaRecorder;

      mediaRecorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(chunksRef.current, { type: options.mimeType });
        await processVoiceFlow(audioBlob);
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorder.start();
      setIsRecording(true);
    } catch (err) {
      console.error('Failed to start recording:', err);
      setError(err.name === 'NotAllowedError' ? 'Microphone permission denied.' : 'Could not access microphone.');
    }
  }, [chatHistory]);

  const stopRecording = useCallback(() => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  }, []);

  // Keyboard shortcut
  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.code === 'Space' && !['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) {
        e.preventDefault();
        if (isRecording) {
          stopRecording();
        } else if (!isTranscribing && !isPlaying) {
          startRecording();
        }
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isRecording, isTranscribing, isPlaying, startRecording, stopRecording]);

  const processVoiceFlow = async (blob) => {
    setIsTranscribing(true);
    setError(null);

    const formData = new FormData();
    formData.append('audio', blob, 'recording.webm');

    try {
      const transcribeRes = await fetch(`${API_BASE_URL}/transcribe`, { method: 'POST', body: formData });
      if (!transcribeRes.ok) throw new Error('Transcription failed');
      const transcribeData = await transcribeRes.json();
      const userText = transcribeData.text;
      
      if (!userText) {
        setIsTranscribing(false);
        return;
      }
      setTranscript(userText);

      const strippedHistory = chatHistory.map(({ role, content }) => ({ role, content }));

      const chatRes = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: userText, history: strippedHistory }),
      });

      if (!chatRes.ok) throw new Error('Agent failed to respond');
      const chatData = await chatRes.json();
      
      setAgentResponse(chatData.response);
      setLastIntent(chatData.intent);
      
      const newMessage = { 
        role: 'assistant', 
        content: chatData.response, 
        intent: chatData.intent,
        timestamp: new Date().toISOString()
      };

      setChatHistory(prev => [
        ...prev, 
        { role: 'user', content: userText, timestamp: new Date().toISOString() },
        newMessage
      ]);

      if (chatData.audio_base64) {
        playBase64Audio(chatData.audio_base64);
      }
    } catch (err) {
      console.error('Voice flow error:', err);
      setError(err.message || 'Error processing voice command.');
    } finally {
      setIsTranscribing(false);
    }
  };

  const playBase64Audio = (base64) => {
    try {
      const byteArray = new Uint8Array(atob(base64).split('').map(c => c.charCodeAt(0)));
      const url = URL.createObjectURL(new Blob([byteArray], { type: 'audio/mpeg' }));
      const audio = new Audio(url);
      audioRef.current = audio;
      audio.onplay = () => setIsPlaying(true);
      audio.onended = () => { setIsPlaying(false); URL.revokeObjectURL(url); };
      audio.play();
    } catch (err) {
      console.error('Playback error:', err);
    }
  };

  return {
    isRecording,
    isTranscribing,
    isPlaying,
    transcript,
    agentResponse,
    lastIntent,
    chatHistory,
    error,
    startRecording,
    stopRecording,
  };
}
