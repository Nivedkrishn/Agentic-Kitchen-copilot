import { useState, useRef, useEffect } from 'react';
import { Send, Loader2, Bot, User, Mic, MicOff, Volume2, VolumeX, MessageSquare } from 'lucide-react';
import { queryAPI } from '../services/api';
import RecipeCard from './RecipeCard';
import ShoppingCard from './ShoppingCard';
import HealthCard from './HealthCard';
import HealthAgentDisplay from './HealthAgentDisplay';
import InventoryCard from './InventoryCard';
import SubstitutionCard from './SubstitutionCard';
import useVoiceInput from '../hooks/useVoiceInput';
import useVoiceOutput from '../hooks/useVoiceOutput';

const ChatInterface = () => {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: '👋 Hello! I\'m Agentic Kitchen Copilot, your AI kitchen assistant. I can help you with recipes, inventory management, shopping, and nutrition! How can I assist you today?',
      timestamp: new Date(),
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [voiceEnabled, setVoiceEnabled] = useState(true); // Default to enabled
  const messagesEndRef = useRef(null);
  
  const {
    isListening,
    transcript,
    error: voiceError,
    startListening,
    stopListening,
    clearTranscript,
  } = useVoiceInput();

  const {
    isSpeaking,
    speak,
    stopSpeaking,
    currentLanguage,
  } = useVoiceOutput();

  // Stop speaking when component unmounts or tab changes
  useEffect(() => {
    return () => {
      stopSpeaking();
    };
  }, [stopSpeaking]);

  // Speak welcome message on mount (only once)
  useEffect(() => {
    if (voiceEnabled && speak) {
      const timer = setTimeout(() => {
        // Welcome message in English (can be customized)
        const welcomeText = "Hello! I'm Agentic Kitchen Copilot, your AI kitchen assistant. I can help you with recipes, inventory management, shopping, and nutrition! How can I assist you today?";
        console.log('Speaking welcome message');
        speak(welcomeText, {
          rate: 0.9,
          pitch: 1.0,
          volume: 1.0,
          lang: 'en', // Explicitly set to English for welcome
        });
      }, 1500);
      return () => clearTimeout(timer);
    }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  // Update input when transcript changes
  useEffect(() => {
    if (transcript) {
      setInput(transcript);
    }
  }, [transcript]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    const queryText = input.trim();
    if (!queryText || loading) return;

    const userMessage = {
      role: 'user',
      content: queryText,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    clearTranscript();
    setLoading(true);

    try {
      const response = await queryAPI(queryText);
      
      const assistantMessage = {
        role: 'assistant',
        content: response.response || 'I received your query but couldn\'t generate a response.',
        timestamp: new Date(),
        data: {
          recipe_data: response.recipe_data,
          shopping_data: response.shopping_data,
          health_data: response.health_data,
          inventory_data: response.inventory_data,
          substitutions: response.recipe_data?.substitutions || [],
        },
      };

      setMessages((prev) => [...prev, assistantMessage]);

      // Auto-speak the response if voice is enabled
      if (voiceEnabled && response.response) {
        // Wait a moment for message to render, then speak
        setTimeout(() => {
          // Keep the original response text (don't remove Unicode characters for Indian languages)
          // Only remove emojis but preserve Telugu, Tamil, Hindi characters
          let textToSpeak = response.response
            .replace(/[🍽🧺🛒🥗⏰⚠️✅❌🔄🎤🔊]/g, '')
            .replace(/\n+/g, '. ')
            .replace(/\s+/g, ' ')
            .trim();
          
          // Add context about structured data if present (only if text is English)
          if (response.recipe_data?.name && !/[^\x00-\x7F]/.test(textToSpeak)) {
            textToSpeak = `Here's a recipe for ${response.recipe_data.name}. ${textToSpeak}`;
          }
          
          // Don't remove Unicode characters - they're needed for Indian languages
          // Only clean up if it's English text
          if (/^[\x00-\x7F]*$/.test(textToSpeak)) {
            // Pure ASCII/English text - can clean up special chars
            textToSpeak = textToSpeak.replace(/[^\w\s.,!?;:()'-]/g, '');
          }
          
          // Limit length and speak (preserve full text for Indian languages)
          const finalText = textToSpeak.substring(0, 2000); // Increased limit for longer responses
          if (finalText) {
            console.log('Speaking response (preserving language):', finalText.substring(0, 100));
            // Language will be auto-detected from the text
            speak(finalText, { 
              rate: 0.9, 
              pitch: 1.0,
              volume: 1.0 
            });
          }
        }, 500);
      }
    } catch (error) {
      const errorMessage = {
        role: 'assistant',
        content: `❌ Error: ${error.response?.data?.detail || error.message || 'Failed to process your query. Please try again.'}`,
        timestamp: new Date(),
        isError: true,
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const toggleVoiceInput = () => {
    if (isListening) {
      stopListening();
    } else {
      startListening();
    }
  };

  const toggleVoiceOutput = () => {
    if (isSpeaking) {
      stopSpeaking();
    }
    setVoiceEnabled(!voiceEnabled);
  };

  return (
    <div className="flex flex-col h-[calc(100vh-280px)] glass-effect-strong rounded-3xl shadow-2xl overflow-hidden border-2 border-orange-100">
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4 bg-gradient-to-b from-white to-orange-50/30">
        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'} slide-in`}
          >
            <div
              className={`max-w-[85%] message-bubble ${
                message.role === 'user'
                  ? 'bg-gradient-to-br from-orange-500 via-orange-500 to-amber-500 text-white shadow-xl'
                  : message.isError
                  ? 'bg-red-50 text-red-800 border-2 border-red-200'
                  : 'bg-white text-gray-800 shadow-lg border border-gray-100'
              }`}
            >
              <div className="flex items-start space-x-3">
                {message.role === 'assistant' && !message.isError && (
                  <div className="flex-shrink-0 mt-0.5">
                    <div className="w-8 h-8 bg-gradient-to-br from-orange-400 to-amber-400 rounded-full flex items-center justify-center shadow-md">
                      <Bot className="w-5 h-5 text-white" />
                    </div>
                  </div>
                )}
                {message.role === 'user' && (
                  <div className="flex-shrink-0 mt-0.5">
                    <div className="w-8 h-8 bg-white/20 rounded-full flex items-center justify-center">
                      <User className="w-5 h-5 text-white" />
                    </div>
                  </div>
                )}
                <div className="flex-1 min-w-0">
                  <div className="whitespace-pre-wrap break-words text-sm leading-relaxed">
                    {message.content}
                  </div>
                  
                  {/* Structured Data Display */}
                  {message.data && (
                    <div className="mt-4 space-y-4">
                      {message.data.recipe_data && (
                        <RecipeCard recipeData={message.data.recipe_data} />
                      )}
                      {message.data.shopping_data && (
                        <ShoppingCard shoppingData={message.data.shopping_data} />
                      )}
                      {message.data.health_data && (
                        <HealthAgentDisplay 
                          healthData={message.data.health_data} 
                          recipeName={message.data.recipe_data?.name}
                        />
                      )}
                      {message.data.inventory_data && (
                        <InventoryCard inventoryData={message.data.inventory_data} />
                      )}
                      {message.data.recipe_data?.substitutions && (
                        <SubstitutionCard substitutions={message.data.recipe_data.substitutions} />
                      )}
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        ))}
        
        {loading && (
          <div className="flex justify-start slide-in">
            <div className="bg-white rounded-2xl p-4 shadow-lg border border-gray-100">
              <div className="flex items-center space-x-3 text-gray-600">
                <Loader2 className="w-5 h-5 animate-spin text-orange-500" />
                <span className="font-medium">Agentic Kitchen Copilot is thinking...</span>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Voice Error Display */}
      {voiceError && (
        <div className="mx-4 mb-2 bg-red-50 border border-red-200 rounded-lg p-3">
          <p className="text-sm text-red-700">{voiceError}</p>
        </div>
      )}

      {/* Input Area */}
      <div className="border-t-2 border-orange-100 p-4 bg-gradient-to-r from-white via-orange-50/50 to-white">
        <div className="flex items-end space-x-3">
          {/* Voice Input Button */}
          <button
            onClick={(e) => {
              e.preventDefault();
              toggleVoiceInput();
            }}
            disabled={loading}
            className={`p-3 rounded-xl transition-all duration-200 flex-shrink-0 relative ${
              isListening
                ? 'bg-red-500 text-white shadow-lg voice-recording hover:bg-red-600'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            } disabled:opacity-50 disabled:cursor-not-allowed`}
            title={isListening ? 'Stop recording (Click again)' : 'Start voice input (Click to speak)'}
            type="button"
          >
            {isListening ? (
              <>
                <MicOff className="w-5 h-5" />
                <div className="absolute -top-1 -right-1 w-3 h-3 bg-red-600 rounded-full pulse-animation"></div>
              </>
            ) : (
              <Mic className="w-5 h-5" />
            )}
          </button>

          {/* Text Input */}
          <div className="flex-1 relative">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder={isListening ? "🎤 Listening... Speak now!" : "Ask me anything about cooking, recipes, inventory, shopping, or nutrition..."}
              className="w-full px-4 py-3 pr-12 rounded-xl border-2 border-gray-200 focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-orange-500 transition-all duration-200 bg-white shadow-sm"
              disabled={loading || isListening}
            />
            {isListening && (
              <div className="absolute right-3 top-1/2 transform -translate-y-1/2">
                <div className="w-3 h-3 bg-red-500 rounded-full pulse-animation"></div>
              </div>
            )}
          </div>

          {/* Voice Output Toggle */}
          <button
            onClick={(e) => {
              e.preventDefault();
              toggleVoiceOutput();
            }}
            className={`p-3 rounded-xl transition-all duration-200 flex-shrink-0 relative ${
              voiceEnabled
                ? 'bg-gradient-to-br from-blue-500 to-blue-600 text-white shadow-lg hover:from-blue-600 hover:to-blue-700'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
            title={voiceEnabled ? 'Agentic Kitchen Copilot will speak responses (Click to disable)' : 'Enable Agentic Kitchen Copilot voice output'}
            type="button"
          >
            {voiceEnabled ? (
              <>
                <Volume2 className="w-5 h-5" />
                {isSpeaking && (
                  <div className="absolute -top-1 -right-1 w-3 h-3 bg-green-500 rounded-full pulse-animation"></div>
                )}
              </>
            ) : (
              <VolumeX className="w-5 h-5" />
            )}
          </button>

          {/* Send Button */}
          <button
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="px-6 py-3 gradient-bg gradient-bg-hover text-white rounded-xl disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 shadow-lg hover:shadow-xl flex items-center space-x-2 font-medium"
          >
            <Send className="w-5 h-5" />
            <span>Send</span>
          </button>
        </div>
        
        {/* Voice Status Indicators */}
        {isListening && (
          <div className="mt-2 flex items-center space-x-2 text-sm text-red-600 font-medium bg-red-50 p-2 rounded-lg">
            <div className="w-2 h-2 bg-red-500 rounded-full pulse-animation"></div>
            <span>🎤 Recording... Speak now! Click microphone again to stop</span>
          </div>
        )}
        {isSpeaking && voiceEnabled && (
          <div className="mt-2 flex items-center space-x-2 text-sm text-blue-600 font-medium bg-blue-50 p-2 rounded-lg">
            <div className="w-2 h-2 bg-blue-500 rounded-full pulse-animation"></div>
            <span>🔊 Agentic Kitchen Copilot is speaking {currentLanguage !== 'en' ? `(${currentLanguage.toUpperCase()})` : ''}...</span>
            <button
              onClick={(e) => {
                e.preventDefault();
                stopSpeaking();
              }}
              className="ml-2 text-xs bg-blue-200 hover:bg-blue-300 px-2 py-1 rounded"
            >
              Stop
            </button>
          </div>
        )}
        {voiceError && (
          <div className="mt-2 text-sm text-red-600 bg-red-50 p-2 rounded-lg">
            ⚠️ {voiceError}
          </div>
        )}
      </div>
    </div>
  );
};

export default ChatInterface;
