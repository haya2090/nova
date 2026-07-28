'use client';

import { useState, useRef, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Mic, RotateCcw } from 'lucide-react';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

type ListeningState = 'idle' | 'listening-for-wake' | 'listening-for-command' | 'processing';

export default function ChatInterface() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [listeningState, setListeningState] = useState<ListeningState>('listening-for-wake');
  const [speaking, setSpeaking] = useState(false);
  const [commandTranscript, setCommandTranscript] = useState('');
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const recognitionRef = useRef<any>(null);
  const wakeRecognitionRef = useRef<any>(null);
  const audioRef = useRef<HTMLAudioElement>(null);
  const sendMessageRef = useRef<(msg: string) => Promise<void>>();

  const WAKE_WORD = 'nova';

  // Check if transcript contains wake word
  const containsWakeWord = (transcript: string): boolean => {
    const words = transcript.toLowerCase().split(/\s+/);
    return words.some(word => 
      word.includes(WAKE_WORD) || 
      WAKE_WORD.includes(word.slice(0, WAKE_WORD.length))
    );
  };

  // Initialize continuous speech recognition for wake word detection
  useEffect(() => {
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    
    if (!SpeechRecognition) {
      console.error('[v0] Speech Recognition not supported');
      return;
    }

    let wakeRecognition: any;
    let commandRecognition: any;

    try {
      // Wake word listener - always listening
      wakeRecognition = new SpeechRecognition();
      wakeRecognition.continuous = true;
      wakeRecognition.interimResults = true;
      wakeRecognition.lang = 'en-US';

      wakeRecognition.onstart = () => {
        setListeningState('listening-for-wake');
      };

      wakeRecognition.onresult = (event: any) => {
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript;
          
          if (event.results[i].isFinal && containsWakeWord(transcript)) {
            wakeRecognition?.stop();
            commandRecognition?.start();
          }
        }
      };

      wakeRecognition.onerror = (event: any) => {
        if (event.error !== 'no-speech' && event.error !== 'not-allowed') {
          console.error('[v0] Wake word error:', event.error);
        }
      };

      wakeRecognition.onend = () => {
        if (listeningState === 'listening-for-wake') {
          try {
            wakeRecognition?.start();
          } catch (e) {
            // Already started
          }
        }
      };

      wakeRecognitionRef.current = wakeRecognition;

      // Command listener - activated after wake word
      commandRecognition = new SpeechRecognition();
      commandRecognition.continuous = false;
      commandRecognition.interimResults = false;
      commandRecognition.lang = 'en-US';

      commandRecognition.onstart = () => {
        setListeningState('listening-for-command');
      };

      commandRecognition.onresult = (event: any) => {
        let finalTranscript = '';
        
        for (let i = event.resultIndex; i < event.results.length; i++) {
          if (event.results[i].isFinal) {
            finalTranscript += event.results[i][0].transcript;
          }
        }
        
        if (finalTranscript.trim()) {
          setCommandTranscript(finalTranscript);
          setListeningState('processing');
          
          if (sendMessageRef.current) {
            sendMessageRef.current(finalTranscript);
          }
        }
      };

      commandRecognition.onerror = (event: any) => {
        if (event.error !== 'no-speech' && event.error !== 'not-allowed') {
          console.error('[v0] Command error:', event.error);
        }
        setListeningState('listening-for-wake');
        try {
          wakeRecognition?.start();
        } catch (e) {
          // Already started
        }
      };

      commandRecognition.onend = () => {
        setListeningState('listening-for-wake');
        try {
          wakeRecognition?.start();
        } catch (e) {
          // Already started
        }
      };

      recognitionRef.current = commandRecognition;

      // Start listening for wake word
      wakeRecognition.start();
    } catch (error) {
      console.error('[v0] Speech recognition setup error:', error);
    }

    return () => {
      try {
        wakeRecognition?.stop();
        commandRecognition?.stop();
      } catch (e) {
        // Already stopped
      }
    };
  }, []);



  // Scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const playAudio = async (text: string) => {
    try {
      setSpeaking(true);
      const response = await fetch('/api/tts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      });
      const data = await response.json();
      if (audioRef.current) {
        audioRef.current.src = data.audio;
        audioRef.current.onended = () => {
          setSpeaking(false);
          setListeningState('listening-for-wake');
          wakeRecognitionRef.current?.start();
        };
        audioRef.current.play();
      }
    } catch (error) {
      console.error('[v0] Error playing audio:', error);
      setSpeaking(false);
      setListeningState('listening-for-wake');
      wakeRecognitionRef.current?.start();
    }
  };

  const sendMessage = async (userMessage: string) => {
    if (!userMessage.trim()) {
      setListeningState('listening-for-wake');
      wakeRecognitionRef.current?.start();
      return;
    }

    // Add user message
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userMessage }),
      });

      const data = await response.json();
      if (data.response) {
        setMessages(prev => [...prev, { role: 'assistant', content: data.response }]);
        // Auto-play assistant response
        await playAudio(data.response);
      }
    } catch (error) {
      console.error('[v0] Error sending message:', error);
      setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, I encountered an error. Please try again.' }]);
      setListeningState('listening-for-wake');
      wakeRecognitionRef.current?.start();
    }
  };

  // Store sendMessage in ref for use in voice recognition handler
  useEffect(() => {
    sendMessageRef.current = sendMessage;
  }, [messages]);

  const clearHistory = () => {
    setMessages([]);
    setListeningState('listening-for-wake');
    wakeRecognitionRef.current?.start();
  };

  return (
    <div className="flex flex-col h-screen bg-gradient-to-b from-slate-900 via-slate-800 to-slate-900">
      {/* Header */}
      <div className="bg-slate-950 border-b border-slate-700 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3 flex-1">
            <div className={`w-10 h-10 rounded-full bg-gradient-to-r from-blue-500 to-cyan-500 flex items-center justify-center ${
              listeningState === 'listening-for-wake' ? 'animate-pulse' : ''
            }`}>
              <span className="text-white font-bold text-lg">N</span>
            </div>
            <div>
              <h1 className="text-xl font-bold text-white">NOVA</h1>
              <p className="text-xs text-slate-400">
                {listeningState === 'listening-for-wake' && 'Listening... Say "Nova"'}
                {listeningState === 'listening-for-command' && 'Listening for your command...'}
                {listeningState === 'processing' && 'Processing...'}
                {listeningState === 'idle' && 'Ready'}
              </p>
            </div>
          </div>
          <Button
            onClick={clearHistory}
            variant="ghost"
            size="sm"
            className="text-slate-400 hover:text-white hover:bg-slate-700"
          >
            <RotateCcw className="w-4 h-4" />
          </Button>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-6 py-8 space-y-6">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <div className={`w-16 h-16 rounded-full bg-gradient-to-r from-blue-500 to-cyan-500 flex items-center justify-center mb-4 ${
              listeningState === 'listening-for-wake' ? 'animate-pulse' : ''
            }`}>
              <Mic className="w-8 h-8 text-white" />
            </div>
            <h2 className="text-4xl font-bold text-white mb-2">NOVA</h2>
            <p className="text-xl text-blue-400 mb-6 font-semibold">
              {listeningState === 'listening-for-wake' ? 'Always Listening' : 'Ready'}
            </p>
            <p className="text-slate-300 max-w-md mb-3 text-lg">
              Your intelligent AI assistant
            </p>
            <p className="text-slate-400 max-w-md">
              Just say &quot;<span className="text-blue-400 font-semibold">Nova</span>&quot; to wake me up, then ask me anything. I&apos;ll listen and respond instantly.
            </p>
          </div>
        )}

        {messages.map((msg, idx) => (
          <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div
              className={`max-w-md lg:max-w-lg px-4 py-3 rounded-lg ${
                msg.role === 'user'
                  ? 'bg-blue-600 text-white rounded-br-none'
                  : 'bg-slate-700 text-slate-100 rounded-bl-none'
              }`}
            >
              <p className="text-sm leading-relaxed">{msg.content}</p>
              {msg.role === 'assistant' && (
                <button
                  onClick={() => playAudio(msg.content)}
                  disabled={speaking}
                  className="mt-2 text-xs flex items-center gap-1 hover:opacity-70 transition-opacity"
                >
                  <Volume2 className="w-3 h-3" />
                  Speak
                </button>
              )}
            </div>
          </div>
        ))}

        {listeningState === 'processing' && (
          <div className="flex justify-start">
            <div className="bg-slate-700 text-slate-100 px-4 py-3 rounded-lg rounded-bl-none">
              <div className="flex gap-2">
                <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" />
                <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce delay-100" />
                <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce delay-200" />
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Status Footer */}
      <div className="bg-slate-950 border-t border-slate-700 px-6 py-3">
        <p className="text-center text-xs text-slate-500">
          {listeningState === 'listening-for-wake' && '🎤 Waiting for wake word "Nova"...'}
          {listeningState === 'listening-for-command' && '🎤 Recording your command...'}
          {listeningState === 'processing' && '⏳ Processing your request...'}
        </p>
      </div>

      <audio ref={audioRef} className="hidden" />
    </div>
  );
}
