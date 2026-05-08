import re
from typing import Optional

# Hinglish keywords
_HINGLISH_WORDS = {
    "hai", "hain", "kya", "kaise", "kitna", "kitni", "kaun",
    "mein", "ka", "ki", "ke", "aur", "nahi", "kahan", "batao", 
    "chahiye", "kab", "kon", "kiska", "kisne"
}


def is_hinglish(text: str) -> bool:
    words = re.findall(r"\b\w+\b", text.lower())
    return sum(1 for w in words if w in _HINGLISH_WORDS) >= 2


def detect_language(text: str) -> str:
    # Hinglish → Hindi
    if is_hinglish(text):
        return "hin_Deva"

    try:
        from langdetect import detect
        code = detect(text)

        if code == "hi":
            return "hin_Deva"
        elif code == "en":
            return "eng_Latn"
        else:
            return "eng_Latn"

    except:
        return "eng_Latn"


class LanguageContext:
    def __init__(self, query: str, forced_lang: Optional[str] = None):
        self.raw_query = query
        self.detected_lang = forced_lang or detect_language(query)