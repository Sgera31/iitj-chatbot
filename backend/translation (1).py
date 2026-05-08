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
        These patterns are strong Hinglish indicators unlikely to appear in pure English.
        """
        hinglish_patterns = [
            r'\bkya\b',      # kya (what)
            r'\bhai\b',      # hai (is/are)
            r'\bhoon\b',     # hoon (I am)
            r'\bkaro\b',     # karo (do it)
            r'\bmein\b',     # mein (in/I)
            r'\bkaise\b',    # kaise (how)
            r'\bkitna\b',    # kitna (how much)
            r'\bkitni\b',    # kitni (how many)
            r'\bkab\b',      # kab (when)
            r'\bkahan\b',    # kahan (where)
            r'\bbatao\b',    # batao (tell me)
            r'\bchahiye\b',  # chahiye (needed/want)
            r'\bnahi\b',     # nahi (no/not)
            r'\baur\b',      # aur (and)
            r'\btha\b',      # tha (was)
            r'\breh\b',      # reh (stay/live)
            r'\bskta\b',     # skta (can)
            r'\bskti\b',     # skti (can - feminine)
            r'\bhu\b',       # hu (am)
            r'\bhoga\b',     # hoga (will be)
            r'\bwala\b',     # wala (one who)
            r'\bkaun\b',     # kaun (who)
        ]
        text_lower = text.lower()
        match_count = sum(1 for p in hinglish_patterns if re.search(p, text_lower))
        return match_count >= 2

    def translate_to_english(self, text: str):
        try:
            # 1. Check for Hinglish FIRST — before running langdetect
            is_hing = self._is_hinglish(text)
            if is_hing:
                logger.info("📱 Hinglish detected.")
                translated_text = self.to_en.translate(text)
                return translated_text, "hinglish"

            # 2. Detect the script/language code
            try:
                lang_code = detect(text)
            except Exception:
                lang_code = "en"

            # 3. If English or unrecognised language → treat as English (NEVER default to 'hi')
            if lang_code == "en" or lang_code not in self.supported_langs:
                if lang_code not in self.supported_langs:
                    logger.info(f"⚠️ Unsupported lang code '{lang_code}'. Defaulting to 'en'.")
                return text, "en"

            # 4. Translate non-English supported language to English for RAG
            translated_text = self.to_en.translate(text)
            logger.info(f"📥 Detected: {lang_code} | Translated: {translated_text}")
            return translated_text, lang_code

        except Exception as e:
            logger.error(f"Local Trans Error: {e}")
            return text, "en"

    def translate_back(self, text: str, target_lang: str):
        try:
            # English and Hinglish: Gemini already responded in the right style, skip translation
            if target_lang.lower() in ["en", "english", "hinglish"]:
                logger.info(f"⏩ Skipping back-translation for '{target_lang}'")
                return text

            # For Devanagari/Gurmukhi/other scripts, translate
            logger.info(f"🔄 Translating back to: {target_lang}")
            return GoogleTranslator(source='auto', target=target_lang).translate(text)
        except Exception as e:
            logger.error(f"Local Back-Trans Error: {e}")
            return text


def get_translator():
    return LocalTranslator()
