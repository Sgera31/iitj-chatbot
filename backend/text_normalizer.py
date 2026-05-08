import re

# 🔥 Phrase-level normalization (important first)
PHRASE_MAP = {
    "kha h": "kahan hai",
    "kha hai": "kahan hai",
    "kha": "kahan",
    "kithe aa": "kahan hai",
    "kithe": "kahan",
    "kidhar": "kahan",
}

# 🔥 Word-level normalization
WORD_MAP = {
    "h": "hai",
    "haii": "hai",
    "haa": "hai",
    "aa": "hai",
    "hn": "hai",
    "ho": "hai",

    "kya": "kya",
    "ka": "ka",
    "ke": "ke",
    "ki": "ki",

    "naam": "naam",
    "kaun": "kaun",

    # spelling fixes
    "proffesor": "professor",
    "profesor": "professor",
    "clg": "college",
    "collage": "college",

    # common words
    "uni": "university",
    "inst": "institute"
}


def normalize_hinglish(text: str) -> str:
    text = text.lower().strip()

    # -------------------------------
    # Step 1: Fix repeated letters
    # -------------------------------
    text = re.sub(r'(.)\1{2,}', r'\1', text)  
    # e.g., "haaaiiii" → "hai"

    # -------------------------------
    # Step 2: Phrase replacements
    # -------------------------------
    for phrase, replacement in PHRASE_MAP.items():
        pattern = r'\b' + re.escape(phrase) + r'\b'
        text = re.sub(pattern, replacement, text)

    # -------------------------------
    # Step 3: Word-level replacements
    # -------------------------------
    words = text.split()
    normalized_words = []

    for word in words:
        # fix "proffffessor" type errors
        word = re.sub(r'pro+f+e*s+o*r', 'professor', word)

        if word in WORD_MAP:
            normalized_words.append(WORD_MAP[word])
        else:
            normalized_words.append(word)

    text = " ".join(normalized_words)

    # -------------------------------
    # Step 4: Clean extra spaces
    # -------------------------------
    text = re.sub(r'\s+', ' ', text).strip()

    return text