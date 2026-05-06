import { useRef, useState, useEffect, useCallback } from 'react';
import { detectLanguage, getPreferredVoices, getLangTag } from '../utils/languageDetector';

const INDIAN_LANGS = ['hi', 'te', 'ta', 'kn', 'ml'];

const useVoiceOutput = () => {
  const [isSpeaking, setIsSpeaking] = useState(false);
  const synthRef = useRef(null);
  const voicesRef = useRef([]);
  const [voicesLoaded, setVoicesLoaded] = useState(false);
  const [currentLanguage, setCurrentLanguage] = useState('en');

  useEffect(() => {
    synthRef.current = window.speechSynthesis;

    const loadVoices = () => {
      const voices = synthRef.current.getVoices();
      voicesRef.current = voices;
      setVoicesLoaded(true);
      console.log('Voices loaded:', voices.length);
      console.log('Available voices:', voices.map(v => `${v.name} (${v.lang})`));
    };

    if (synthRef.current.getVoices().length > 0) {
      loadVoices();
    }

    synthRef.current.onvoiceschanged = loadVoices;

    return () => {
      if (synthRef.current) {
        synthRef.current.onvoiceschanged = null;
      }
    };
  }, []);

  /**
   * Returns a voice that actually supports the given language (voice.lang matches).
   * For Indian languages: do NOT return an English voice — we must use only
   * a matching-language voice so the engine speaks in that language.
   */
  const getBestVoice = useCallback((langCode = 'en') => {
    const voices = voicesRef.current.length > 0
      ? voicesRef.current
      : synthRef.current?.getVoices() || [];

    const langTag = getLangTag(langCode);
    const langPrefix = langCode.split('-')[0];

    // 1) Prefer by name
    const preferredVoices = getPreferredVoices(langCode);
    for (const preferred of preferredVoices) {
      const voice = voices.find(v =>
        v.name.includes(preferred) ||
        v.name.toLowerCase().includes(preferred.toLowerCase())
      );
      if (voice && (voice.lang.startsWith(langPrefix) || voice.lang === langTag)) {
        console.log(`Found preferred voice for ${langCode}:`, voice.name, voice.lang);
        return voice;
      }
    }

    // 2) Any voice that supports this language (voice.lang matches)
    const matchingLang = voices.filter(v =>
      v.lang === langTag || v.lang.startsWith(langPrefix + '-') || v.lang.startsWith(langPrefix)
    );

    if (matchingLang.length > 0) {
      const chosen = matchingLang.find(v => !v.localService) || matchingLang[0];
      console.log(`Using language voice for ${langCode}:`, chosen.name, chosen.lang);
      return chosen;
    }

    // 3) For Indian languages: do NOT fall back to English voice.
    // Returning null means we won't set utterance.voice; the browser will use
    // utterance.lang only, which can give better pronunciation for the script.
    if (INDIAN_LANGS.includes(langCode)) {
      console.warn(`No voice found for ${langCode}. Speaking with lang=${langTag} only (no voice set).`);
      return null;
    }

    // 4) English: use any English voice
    const englishVoice = voices.find(v => v.lang.startsWith('en'));
    return englishVoice || voices[0] || null;
  }, []);

  const speak = useCallback((text, options = {}) => {
    if (!synthRef.current) {
      console.error('Speech synthesis not available');
      return;
    }

    if (!text || text.trim() === '') {
      console.warn('Empty text provided to speak');
      return;
    }

    stopSpeaking();

    const detectedLang = detectLanguage(text);
    setCurrentLanguage(detectedLang);

    const langCode = options.lang || detectedLang;
    const langTag = getLangTag(langCode);

    console.log(`Detected language: ${detectedLang}, langCode: ${langCode}, langTag: ${langTag}`);

    const attemptSpeak = () => {
      const utterance = new SpeechSynthesisUtterance(text.trim());

      utterance.rate = options.rate || 0.9;
      utterance.pitch = options.pitch || 1.0;
      utterance.volume = options.volume !== undefined ? options.volume : 1.0;

      // Always set lang so the engine knows how to pronounce (critical for Indian languages)
      utterance.lang = langTag;

      const bestVoice = getBestVoice(langCode);
      if (bestVoice) {
        utterance.voice = bestVoice;
        console.log('Using voice:', bestVoice.name, bestVoice.lang);
      } else {
        // Do not set utterance.voice — let the browser choose by utterance.lang
        // This helps when no Indian-language voice is installed; some engines
        // still use the lang hint for pronunciation.
        console.log('No matching voice; using default with lang=', utterance.lang);
      }

      utterance.onstart = () => {
        setIsSpeaking(true);
        console.log('Started speaking:', langCode);
      };

      utterance.onend = () => {
        setIsSpeaking(false);
        console.log('Finished speaking:', langCode);
      };

      utterance.onerror = (event) => {
        console.error('Speech synthesis error:', event);
        setIsSpeaking(false);
      };

      try {
        synthRef.current.speak(utterance);
        console.log('Speech queued:', langCode, text.substring(0, 60) + '...');
      } catch (err) {
        console.error('Error speaking:', err);
        setIsSpeaking(false);
      }
    };

    if (!voicesLoaded && voicesRef.current.length === 0) {
      setTimeout(() => {
        if (synthRef.current) {
          voicesRef.current = synthRef.current.getVoices();
          setVoicesLoaded(true);
        }
        attemptSpeak();
      }, 500);
    } else {
      attemptSpeak();
    }
  }, [voicesLoaded, getBestVoice]);

  const stopSpeaking = useCallback(() => {
    if (synthRef.current) {
      if (synthRef.current.speaking || synthRef.current.pending) {
        synthRef.current.cancel();
        setIsSpeaking(false);
        console.log('Speech stopped');
      }
    }
  }, []);

  const pauseSpeaking = useCallback(() => {
    if (synthRef.current && synthRef.current.speaking) {
      synthRef.current.pause();
      setIsSpeaking(false);
    }
  }, []);

  const resumeSpeaking = useCallback(() => {
    if (synthRef.current && synthRef.current.paused) {
      synthRef.current.resume();
      setIsSpeaking(true);
    }
  }, []);

  return {
    isSpeaking,
    speak,
    stopSpeaking,
    pauseSpeaking,
    resumeSpeaking,
    voicesLoaded,
    currentLanguage,
  };
};

export default useVoiceOutput;
