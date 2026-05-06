import { useState, useRef, useEffect } from 'react';

const useVoiceInput = () => {
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [error, setError] = useState(null);
  const recognitionRef = useRef(null);
  const isSupportedRef = useRef(false);

  useEffect(() => {
    // Check if browser supports Web Speech API
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    
    if (!SpeechRecognition) {
      setError('Your browser does not support voice input. Please use Chrome, Edge, or Safari.');
      isSupportedRef.current = false;
      return;
    }

    isSupportedRef.current = true;

    // Cleanup function
    return () => {
      if (recognitionRef.current) {
        try {
          recognitionRef.current.stop();
        } catch (e) {
          // Ignore errors during cleanup
        }
        recognitionRef.current = null;
      }
    };
  }, []);

  const createRecognition = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) return null;

    const recognition = new SpeechRecognition();
    
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = 'en-US';
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      setIsListening(true);
      setError(null);
      console.log('Voice recognition started');
    };

    recognition.onresult = (event) => {
      let interimTranscript = '';
      let finalTranscript = '';

      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript;
        if (event.results[i].isFinal) {
          finalTranscript += transcript + ' ';
        } else {
          interimTranscript += transcript;
        }
      }

      const currentTranscript = finalTranscript || interimTranscript;
      if (currentTranscript) {
        setTranscript(currentTranscript.trim());
      }
    };

    recognition.onerror = (event) => {
      console.error('Speech recognition error:', event.error);
      setIsListening(false);
      
      // Don't show error for 'no-speech' as it's common
      if (event.error === 'no-speech') {
        setError(null);
        // Auto-restart if stopped due to no speech
        setTimeout(() => {
          if (recognitionRef.current && !isListening) {
            try {
              recognitionRef.current.start();
            } catch (e) {
              // Already started or other error
            }
          }
        }, 100);
      } else if (event.error === 'audio-capture') {
        setError('No microphone found. Please check your microphone settings.');
      } else if (event.error === 'not-allowed') {
        setError('Microphone permission denied. Please enable microphone access in your browser settings.');
      } else if (event.error === 'aborted') {
        // User stopped manually, don't show error
        setError(null);
      } else {
        setError(`Voice input error: ${event.error}`);
      }
    };

    recognition.onend = () => {
      setIsListening(false);
      console.log('Voice recognition ended');
      
      // Auto-restart if we're still supposed to be listening
      // This handles cases where recognition stops unexpectedly
      if (recognitionRef.current && recognitionRef.current === recognition) {
        // Don't auto-restart, let user control it
      }
    };

    return recognition;
  };

  const startListening = () => {
    if (!isSupportedRef.current) {
      setError('Voice input not supported in this browser');
      return;
    }

    // Stop any existing recognition
    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop();
      } catch (e) {
        // Ignore
      }
    }

    // Create new recognition instance
    const recognition = createRecognition();
    if (!recognition) {
      setError('Failed to initialize voice recognition');
      return;
    }

    recognitionRef.current = recognition;
    setTranscript('');
    setError(null);

    try {
      recognition.start();
    } catch (err) {
      console.error('Error starting recognition:', err);
      setError('Failed to start voice recognition. Please try again.');
      setIsListening(false);
    }
  };

  const stopListening = () => {
    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop();
        recognitionRef.current = null;
      } catch (e) {
        console.error('Error stopping recognition:', e);
      }
      setIsListening(false);
    }
  };

  const clearTranscript = () => {
    setTranscript('');
  };

  return {
    isListening,
    transcript,
    error,
    startListening,
    stopListening,
    clearTranscript,
    isSupported: isSupportedRef.current,
  };
};

export default useVoiceInput;
