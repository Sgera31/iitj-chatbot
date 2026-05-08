import logging
from deep_translator import GoogleTranslator
from langdetect import detect, DetectorFactory
import re

# Ensures consistent results for short text
DetectorFactory.seed = 0
logger = logging.getLogger(__name__)

class LocalTranslator:
    def __init__(self):
        self.to_en = GoogleTranslator(source='auto', target='en')
        # Common codes for Indian languages
        self.supported_langs = [
            'en', 'hi', 'pa', 'ur', 'bn', 'gu', 'kn', 'ml', 'mr', 'ta', 'te', 'or'
        ]

    def _is_hinglish(self, text: str):
        """
        Checks if the text contains Romanized Hindi keywords.
        Requires at least 2 matches to avoid false positives on English text.
        """
        hinglish_patterns = [
            r'\bkya\b', r'\bhai\b', r'\bhoon\b', r'\bkaro\b',
            r'\bmein\b', r'\bkaise\b', r'\bkitna\b', r'\bkab\b',
            r'\bkahan\b', r'\bbatao\b', r'\bchahiye\b', r'\bnahi\b',
            r'\baur\b', r'\btha\b',
        ]
        text_lower = text.lower()
        match_count = sum(1 for p in hinglish_patterns if re.search(p, text_lower))
        return match_count >= 2

    def translate_to_english(self, text: str):
        try:
            # 1. Check for Hinglish FIRST before anything else
            is_hing = self._is_hinglish(text)
            if is_hing:
                logger.info("📱 Hinglish style detected.")
                translated_text = self.to_en.translate(text)
                return translated_text, "hinglish"

            # 2. Detect the script/language code
            try:
                lang_code = detect(text)
            except:
                lang_code = "en"

            # 3. If English or unsupported language, treat as English (do NOT default to 'hi')
            if lang_code == "en" or lang_code not in self.supported_langs:
                if lang_code not in self.supported_langs:
                    logger.info(f"⚠️ Unsupported language ({lang_code}). Defaulting to 'en'.")
                return text, "en"

            # 4. Translate non-English supported languages to English for RAG
            translated_text = self.to_en.translate(text)
            logger.info(f"📥 Detected: {lang_code} | Translated: {translated_text}")
            return translated_text, lang_code

        except Exception as e:
            logger.error(f"Local Trans Error: {e}")
            return text, "en"

    def translate_back(self, text: str, target_lang: str):
        try:
            # If language is English or Hinglish, DO NOT translate.
            if target_lang.lower() in ["en", "english", "hinglish"]:
                logger.info(f"⏩ Skipping back-translation for {target_lang}")
                return text
            
            # For pure scripts (Hindi, Punjabi, etc.), use the translator
            logger.info(f"🔄 Translating back to: {target_lang}")
            return GoogleTranslator(source='auto', target=target_lang).translate(text)
        except Exception as e:
            logger.error(f"Local Back-Trans Error: {e}")
            return text

def get_translator():
    return LocalTranslator()
