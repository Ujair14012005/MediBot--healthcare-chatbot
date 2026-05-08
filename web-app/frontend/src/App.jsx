import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { Send, Loader2, FileDown, CheckCircle } from 'lucide-react';
import Sidebar from './components/Sidebar';
import ChatMessage from './components/ChatMessage';
import DiagnosisResult from './components/DiagnosisResult';

const API_BASE = '/api';

const WELCOME_MESSAGE = `Hello! 👋 I'm **MediBot AI**, your intelligent health assistant.

🔬 I use **NLP** and **Deep Learning** to analyze your symptoms and suggest possible conditions.

**How to use me:**
1. Describe your symptoms naturally
2. I'll identify and analyze them
3. Get possible conditions, medicines & precautions

💬 **Try saying:** "I have headache, fever and body pain"

⚠️ *Remember: This is for educational purposes only!*`;

const QUICK_PROMPTS = [
  "I have headache and fever",
  "Itchy skin with rashes",
  "Chest pain and breathing difficulty",
  "Joint pain and fatigue",
  "Stomach pain and nausea",
  "Continuous sneezing and runny nose"
];

function App() {
  const [messages, setMessages] = useState([
    { role: 'assistant', type: 'text', content: WELCOME_MESSAGE }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [settings, setSettings] = useState({
    topK: 3,
    numMedicines: 3,
    showImages: true
  });

  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Handle sending message
  const handleSend = async (text = input) => {
    if (!text.trim() || isLoading) return;

    const userMessage = text.trim();
    setInput('');

    // Add user message
    setMessages(prev => [...prev, { role: 'user', type: 'text', content: userMessage }]);
    setIsLoading(true);

    try {
      // Check for greetings or simple messages
      const lowerMsg = userMessage.toLowerCase();
      if (['hi', 'hello', 'hey'].some(g => lowerMsg === g || lowerMsg.startsWith(g + ' '))) {
        setMessages(prev => [...prev, {
          role: 'assistant',
          type: 'text',
          content: "Hello! 👋 How can I help you today?\n\nPlease describe your symptoms and I'll analyze them for you."
        }]);
        setIsLoading(false);
        return;
      }

      if (lowerMsg === 'help' || lowerMsg === '?') {
        setMessages(prev => [...prev, {
          role: 'assistant',
          type: 'text',
          content: `**How to use MediBot AI:**

1️⃣ **Describe your symptoms** - Tell me what you're feeling
   *Example: "I have itchy skin, rashes, and sneezing"*

2️⃣ **I'll analyze** - Using NLP & Deep Learning to identify symptoms

3️⃣ **Get results** - Possible conditions, medicines, and precautions

4️⃣ **Download report** - Get a PDF summary of your diagnosis

⚠️ **Remember:** This is for educational purposes only. Always consult a real doctor!`
        }]);
        setIsLoading(false);
        return;
      }

      if (['thanks', 'thank you', 'bye', 'goodbye'].some(w => lowerMsg.includes(w))) {
        setMessages(prev => [...prev, {
          role: 'assistant',
          type: 'text',
          content: "You're welcome! Take care and feel better soon! 🌟\n\nRemember to consult a healthcare professional for proper medical advice. Stay healthy! 💪"
        }]);
        setIsLoading(false);
        return;
      }

      // Call diagnosis API
      const response = await axios.post(`${API_BASE}/diagnose`, {
        symptoms: userMessage,
        top_k: settings.topK,
        num_medicines: settings.numMedicines
      });

      setMessages(prev => [...prev, {
        role: 'assistant',
        type: 'diagnosis',
        content: response.data,
        userInput: userMessage
      }]);

    } catch (error) {
      const errorMsg = error.response?.data?.detail || 'Failed to analyze symptoms. Please try again.';
      setMessages(prev => [...prev, {
        role: 'assistant',
        type: 'text',
        content: `❌ ${errorMsg}\n\n💡 **Tip:** Try describing your symptoms more clearly.\n\nExamples:\n- "headache, fever, and nausea"\n- "I have skin rash and itching"\n- "chest pain with difficulty breathing"`
      }]);
    } finally {
      setIsLoading(false);
      inputRef.current?.focus();
    }
  };

  // Handle PDF download
  const handleDownloadPDF = async (diagnosis, userInput) => {
    try {
      const response = await axios.post(`${API_BASE}/generate-pdf`,
        {
          symptoms: userInput,
          matched_symptoms: diagnosis.matched_symptoms,
          predictions: diagnosis.predictions
        },
        { responseType: 'blob' }
      );

      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `diagnosis_report_${Date.now()}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Failed to download PDF:', error);
    }
  };

  // Clear chat
  const handleClearChat = () => {
    setMessages([{ role: 'assistant', type: 'text', content: WELCOME_MESSAGE }]);
  };

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <Sidebar
        settings={settings}
        onSettingsChange={setSettings}
        quickPrompts={QUICK_PROMPTS}
        onQuickPrompt={(prompt) => handleSend(prompt)}
        onClearChat={handleClearChat}
      />

      {/* Main Chat Area */}
      <main className="flex-1 flex flex-col">
        {/* Header */}
        <header className="bg-white border-b border-gray-200 px-6 py-4">
          <div className="max-w-4xl mx-auto flex items-center justify-between">
            <div>
              <h2 className="text-lg font-semibold text-gray-800">Chat with MediBot</h2>
              <p className="text-sm text-gray-500">Describe your symptoms to get started</p>
            </div>
            <div className="flex items-center gap-2 text-sm text-emerald-600">
              <CheckCircle className="w-4 h-4" />
              <span>AI Ready</span>
            </div>
          </div>
        </header>

        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto p-6">
          <div className="max-w-4xl mx-auto space-y-6">
            {messages.map((msg, idx) => (
              <div key={idx}>
                {msg.type === 'text' ? (
                  <ChatMessage message={msg.content} isUser={msg.role === 'user'} />
                ) : msg.type === 'diagnosis' && (
                  <div className="space-y-4 animate-fade-in">
                    {/* Matched Symptoms */}
                    <div className="bg-white rounded-xl p-4 shadow-sm">
                      <h3 className="text-sm font-semibold text-gray-700 mb-3">
                        ✅ Identified Symptoms
                      </h3>
                      <div className="flex flex-wrap gap-2">
                        {msg.content.matched_symptoms.map((s, i) => (
                          <span key={i} className="symptom-chip">
                            {s.symptom} ({Math.round(s.confidence * 100)}%)
                          </span>
                        ))}
                      </div>
                    </div>

                    {/* PDF Download Button */}
                    <div className="flex justify-end">
                      <button
                        onClick={() => handleDownloadPDF(msg.content, msg.userInput)}
                        className="flex items-center gap-2 px-4 py-2 bg-primary-500 text-white rounded-lg
                                   hover:bg-primary-600 transition-colors text-sm"
                      >
                        <FileDown className="w-4 h-4" />
                        Download PDF Report
                      </button>
                    </div>

                    {/* Disease Predictions */}
                    <div className="space-y-4">
                      {msg.content.predictions.map((pred, i) => (
                        <DiagnosisResult
                          key={i}
                          prediction={pred}
                          medicines={msg.content.medicines[pred.disease] || []}
                          index={i}
                          showImages={settings.showImages}
                        />
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}

            {/* Loading indicator */}
            {isLoading && (
              <div className="flex items-center gap-3 animate-fade-in">
                <div className="w-10 h-10 rounded-full bg-gradient-to-r from-emerald-400 to-teal-500 flex items-center justify-center">
                  <Loader2 className="w-5 h-5 text-white animate-spin" />
                </div>
                <div className="chat-bubble-bot">
                  <p className="text-sm text-gray-500">Analyzing your symptoms...</p>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Input Area */}
        <div className="bg-white border-t border-gray-200 p-4">
          <div className="max-w-4xl mx-auto">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleSend();
              }}
              className="flex items-center gap-3"
            >
              <input
                ref={inputRef}
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Describe your symptoms... (e.g., 'I have headache and fever')"
                className="flex-1 px-4 py-3 bg-gray-50 rounded-xl border border-gray-200
                           focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent
                           text-gray-700 placeholder-gray-400"
                disabled={isLoading}
              />
              <button
                type="submit"
                disabled={isLoading || !input.trim()}
                className="btn-primary flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isLoading ? (
                  <Loader2 className="w-5 h-5 animate-spin" />
                ) : (
                  <Send className="w-5 h-5" />
                )}
                Send
              </button>
            </form>

            <p className="text-xs text-gray-400 text-center mt-3">
              🧠 Neural Network + 📝 TF-IDF NLP | NLP & Deep Learning Course Project
            </p>
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
