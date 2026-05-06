/**
 * Detects the language of a given text
 * Supports: English, Hindi, Telugu, Tamil, Kannada, Malayalam
 */
export const detectLanguage = (text) => {
  if (!text || typeof text !== 'string') {
    return 'en';
  }

  const cleanText = text.trim();

  // Telugu Unicode range: 0C00-0C7F
  const teluguRegex = /[\u0C00-\u0C7F]/;
  // Tamil Unicode range: 0B80-0BFF
  const tamilRegex = /[\u0B80-\u0BFF]/;
  // Hindi/Devanagari Unicode range: 0900-097F
  const hindiRegex = /[\u0900-\u097F]/;
  // Kannada Unicode range: 0C80-0CFF
  const kannadaRegex = /[\u0C80-\u0CFF]/;
  // Malayalam Unicode range: 0D00-0D7F
  const malayalamRegex = /[\u0D00-\u0D7F]/;

  // Order matters: check more specific scripts first
  // (Kannada and Telugu share some range - Kannada 0C80-0CFF, Telugu 0C00-0C7F)
  if (tamilRegex.test(cleanText)) return 'ta';
  if (hindiRegex.test(cleanText)) return 'hi';
  if (malayalamRegex.test(cleanText)) return 'ml';
  if (kannadaRegex.test(cleanText)) return 'kn';
  if (teluguRegex.test(cleanText)) return 'te';

  return 'en';
};

export const getLanguageName = (code) => {
  const languages = {
    'en': 'English',
    'hi': 'Hindi',
    'te': 'Telugu',
    'ta': 'Tamil',
    'kn': 'Kannada',
    'ml': 'Malayalam',
  };
  return languages[code] || 'English';
};

/**
 * BCP-47 language tags for speech synthesis
 */
export const getLangTag = (langCode) => {
  const langMap = {
    'en': 'en-IN',  // en-US also works; en-IN for Indian English
    'hi': 'hi-IN',
    'te': 'te-IN',
    'ta': 'ta-IN',
    'kn': 'kn-IN',
    'ml': 'ml-IN',
  };
  return langMap[langCode] || 'en-IN';
};

/**
 * Preferred voice names for each language (for browsers that have them)
 */
export const getPreferredVoices = (langCode) => {
  const voiceMap = {
    'en': ['Google US English', 'Microsoft Zira', 'Microsoft David', 'Samantha', 'Alex'],
    'hi': ['Microsoft Hemant', 'Google हिन्दी', 'Hindi', 'hi-IN'],
    'te': ['Microsoft Gopal', 'Telugu', 'Google తెలుగు', 'te-IN'],
    'ta': ['Microsoft Valluvar', 'Tamil', 'Google தமிழ்', 'ta-IN'],
    'kn': ['Kannada', 'kn-IN', 'Google ಕನ್ನಡ'],
    'ml': ['Malayalam', 'ml-IN', 'Google മലയാളം'],
  };
  return voiceMap[langCode] || voiceMap['en'];
};
