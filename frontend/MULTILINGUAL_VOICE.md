# Multilingual Voice Support

## 🌍 Supported Languages

Agentic Kitchen Copilot now supports voice output in multiple languages:

- ✅ **English** (en) - Default
- ✅ **Hindi** (hi) - हिन्दी
- ✅ **Telugu** (te) - తెలుగు
- ✅ **Tamil** (ta) - தமிழ்
- ✅ **Kannada** (kn) - ಕನ್ನಡ
- ✅ **Malayalam** (ml) - മലയാളം

## 🔍 How It Works

### Automatic Language Detection

The system automatically detects the language of the response text:

1. **Unicode Detection**: Checks for language-specific Unicode ranges
   - Tamil: `0B80-0BFF`
   - Hindi/Devanagari: `0900-097F`
   - Malayalam: `0D00-0D7F`
   - Kannada: `0C80-0CFF`
   - Telugu: `0C00-0C7F`
   - English: Default fallback

2. **Voice Selection**: For Indian languages, only a voice that supports that language is used. We never use an English voice for Tamil/Hindi/Telugu/Kannada/Malayalam text — so the engine speaks in the correct language.

3. **Speech Synthesis**: `utterance.lang` is always set to the correct BCP-47 tag (e.g. `ta-IN`, `hi-IN`). If no matching voice is installed, the browser still uses this lang hint for pronunciation.

### Language Detection Priority

1. Tamil → Tamil voice / ta-IN
2. Hindi → Hindi voice / hi-IN
3. Malayalam → Malayalam voice / ml-IN
4. Kannada → Kannada voice / kn-IN
5. Telugu → Telugu voice / te-IN
6. No Indian script → English voice / en-IN

## 🎤 Voice Selection

### Preferred Voices by Language

**English:**
- Google US English
- Microsoft Zira
- Microsoft David
- Samantha
- Alex

**Hindi:**
- Microsoft Hemant
- Google हिन्दी
- Hindi

**Telugu:**
- Microsoft Gopal
- Telugu
- Google తెలుగు

**Tamil:**
- Microsoft Valluvar
- Tamil
- Google தமிழ்

### Fallback Strategy

1. Try preferred voice names
2. Try any voice matching language code
3. Prefer non-local service voices (better quality)
4. Fall back to English if no language-specific voice found

## 💻 Browser Support

### Voice Availability by Browser

**Chrome/Edge:**
- ✅ English (excellent)
- ✅ Hindi (good)
- ✅ Telugu (good)
- ✅ Tamil (good)

**Safari:**
- ✅ English (excellent)
- ⚠️ Hindi (limited)
- ⚠️ Telugu (limited)
- ⚠️ Tamil (limited)

**Firefox:**
- ✅ English (good)
- ⚠️ Hindi (limited)
- ⚠️ Telugu (limited)
- ⚠️ Tamil (limited)

## 🎯 Usage Examples

### Example 1: English Response
```
User: "Give me a recipe for pasta"
Response: "Here's a recipe for pasta..."
Voice: English voice (e.g., Google US English)
```

### Example 2: Hindi Response
```
User: "मुझे बिरयानी की रेसिपी दो"
Response: "यहाँ बिरयानी की रेसिपी है..."
Voice: Hindi voice (e.g., Microsoft Hemant)
```

### Example 3: Telugu Response
```
User: "నాకు బిర్యానీ రెసిపీ ఇవ్వండి"
Response: "ఇక్కడ బిర్యానీ రెసిపీ ఉంది..."
Voice: Telugu voice (e.g., Microsoft Gopal)
```

### Example 4: Tamil Response
```
User: "எனக்கு பிரியாணி செய்முறை கொடுங்கள்"
Response: "இங்கே பிரியாணி செய்முறை உள்ளது..."
Voice: Tamil voice (e.g., Microsoft Valluvar)
```

## 🔧 Technical Implementation

### Language Detection Function

```javascript
detectLanguage(text) {
  // Checks Unicode ranges
  // Returns: 'en', 'hi', 'te', or 'ta'
}
```

### Voice Selection Function

```javascript
getBestVoice(langCode) {
  // Finds best available voice for language
  // Falls back gracefully if not available
}
```

### Speech Synthesis

```javascript
speak(text, options) {
  // Auto-detects language
  // Selects appropriate voice
  // Speaks with correct language settings
}
```

## 📝 Code Changes

### New Files
- `utils/languageDetector.js` - Language detection utilities

### Updated Files
- `hooks/useVoiceOutput.js` - Enhanced with multilingual support
- `components/ChatInterface.jsx` - Preserves Unicode characters for Indian languages

## 🐛 Troubleshooting

### Voice Not Speaking in Indian Language?

1. **Check Browser**: Use Chrome/Edge for best support
2. **Check Voices**: Open browser console, check available voices
3. **Check Text**: Ensure response contains language characters
4. **Check Console**: Look for voice selection logs

### Wrong Language Voice?

1. **Check Detection**: Console shows detected language
2. **Check Voices**: Verify language-specific voices are available
3. **Manual Override**: Can specify language in speak() options

### No Voice for Language? / Only Speaks English or Numbers?

1. **Install language voices (Windows)**  
   - Open **Settings** → **Time & language** → **Language & region**  
   - Click **Add a language** and add **Tamil**, **Hindi**, **Telugu**, **Kannada**, or **Malayalam**  
   - After adding, open the language → **Options** → install **Speech** if available  
   - Restart the browser and reload the app  

2. **Chrome**  
   - Go to **chrome://settings/languages**  
   - Add the language (e.g. Tamil, Hindi)  
   - Chrome may download a voice for that language  

3. **Code behavior**  
   - For Indian languages we **do not** use an English voice; we only use a voice that matches the language (or no voice so the browser uses `utterance.lang`).  
   - This avoids the issue where only numbers and English words were spoken.

## ✅ Testing Checklist

- [ ] English text speaks in English voice
- [ ] Hindi text speaks in Hindi voice
- [ ] Telugu text speaks in Telugu voice
- [ ] Tamil text speaks in Tamil voice
- [ ] Mixed language text uses appropriate voice
- [ ] Fallback to English works if language voice unavailable
- [ ] Language indicator shows correct language when speaking

## 🚀 Future Enhancements

1. **More Languages**: Add support for more Indian languages
2. **Language Preference**: Allow user to set preferred language
3. **Mixed Language**: Handle code-switching better
4. **Voice Quality**: Improve voice selection algorithm
5. **Custom Voices**: Allow uploading custom voices

---

**Agentic Kitchen Copilot now speaks in your language!** 🎉
